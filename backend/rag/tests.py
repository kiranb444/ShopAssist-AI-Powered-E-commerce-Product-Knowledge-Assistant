import gc
import shutil
import tempfile
from decimal import Decimal
from unittest.mock import patch

import chromadb
from django.core.management import call_command
from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from products.models import Product
from rag.chroma_client import get_chroma_collection
from rag.service import NOT_FOUND_MESSAGE, _identify_product_with_context, retrieve_chunks


class ShopAssistTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmp_dir = tempfile.mkdtemp(prefix="shopassist_test_")
        cls._chroma_dir = f"{cls._tmp_dir}/chroma_db"
        cls._media_dir = f"{cls._tmp_dir}/media"
        cls._override = override_settings(
            CHROMA_PERSIST_DIR=cls._chroma_dir,
            MEDIA_ROOT=cls._media_dir,
            CHROMA_COLLECTION_NAME="test_product_guides",
        )
        cls._override.enable()
        super().setUpClass()

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        cls._override.disable()
        try:
            chromadb.api.client.SharedSystemClient.clear_system_cache()
        except Exception:
            pass
        gc.collect()
        shutil.rmtree(cls._tmp_dir, ignore_errors=True)

    @classmethod
    def setUpTestData(cls):
        call_command("seed_products")
        call_command("ingest_docs")

    def test_catalog_chunks_ingested_and_idempotent(self):
        """Change 1: ingest_docs embeds one catalog chunk per product and is idempotent."""
        collection = get_chroma_collection()
        products_count = Product.objects.count()
        self.assertEqual(products_count, 10)

        catalog_entries = collection.get(
            where={"source_type": "catalog"},
            include=["documents", "metadatas"],
        )
        self.assertEqual(len(catalog_entries["ids"]), products_count)

        sample_meta = catalog_entries["metadatas"][0]
        self.assertEqual(sample_meta["source_type"], "catalog")
        self.assertIn("product_id", sample_meta)

        sample_doc = catalog_entries["documents"][0]
        self.assertIn("Price:", sample_doc)
        self.assertIn("Rating:", sample_doc)
        self.assertIn("Warranty:", sample_doc)

        before = collection.count()
        call_command("ingest_docs")
        after = collection.count()
        self.assertEqual(before, after)

    def test_sqlite_is_source_of_truth_for_catalog_fields(self):
        """Change 1 & 2: SQLite updates reflect in answers without re-ingesting ChromaDB."""
        prod = Product.objects.get(slug="soundwave-pro-anc-headphones")
        original_price = prod.price
        prod.price = Decimal("179.00")
        prod.save()

        client = APIClient()
        try:
            with patch("rag.service.call_gemini", return_value=("Price is $179.00", None)) as mock_gemini:
                res = client.post(
                    "/api/chat/",
                    {"message": "What is the price of SoundWave Pro ANC Headphones?"},
                    format="json",
                )
                self.assertEqual(res.status_code, 200)
                prompt_sent = mock_gemini.call_args[0][0]
                self.assertIn("Price: $179.00", prompt_sent)
                self.assertEqual(res.data["product"]["price"], "179.00")
        finally:
            prod.price = original_price
            prod.save()

    def test_price_rating_warranty_answer_from_sqlite_even_with_no_passing_chunks(self):
        """Change 2: Price/rating/reviews/warranty answered from SQLite even if 0 chunks pass."""
        client = APIClient()
        for q in [
            "What is the price of AeroBook Ultra 15 Laptop?",
            "How much does AeroBook Ultra 15 Laptop cost?",
            "What is the rating and reviews of AeroBook Ultra 15 Laptop?",
            "What is the warranty of AeroBook Ultra 15 Laptop?",
        ]:
            with self.subTest(question=q):
                with patch("rag.service.retrieve_chunks", return_value=([], [])):
                    with patch("rag.service.call_gemini", return_value=("Mocked SQLite answer", None)) as mock_gemini:
                        res = client.post("/api/chat/", {"message": q}, format="json")
                        self.assertEqual(res.status_code, 200)
                        self.assertTrue(res.data["used_gemini"])
                        self.assertIsNotNone(res.data["product"])
                        self.assertEqual(res.data["product"]["slug"], "aerobook-ultra-15-laptop")
                        prompt_sent = mock_gemini.call_args[0][0]
                        self.assertIn("Price: $999.99", prompt_sent)
                        self.assertIn("Rating: 4.8 / 5", prompt_sent)
                        self.assertIn("2 Years Manufacturer Warranty", prompt_sent)
                        # Catalog source should be included with link to /products/<id>
                        catalog_sources = [s for s in res.data["sources"] if s.get("source_type") == "catalog"]
                        self.assertEqual(len(catalog_sources), 1)
                        self.assertEqual(catalog_sources[0]["file"], "Product catalog")
                        self.assertIsNone(catalog_sources[0]["page"])
                        self.assertEqual(
                            catalog_sources[0]["link"],
                            f"/products/{res.data['product']['id']}",
                        )

    def test_source_references_catalog_and_pdf_formatting(self):
        """Change 3: Catalog sources show 'Product catalog' (no page) linking to /products/<id>; PDFs keep file and page."""
        prod = Product.objects.get(slug="soundwave-pro-anc-headphones")
        fake_chunks = [
            {
                "text": "Catalog info",
                "metadata": {"product_id": prod.id, "source_type": "catalog", "section": "Product Catalog"},
                "distance": 0.3,
                "passed": True,
            },
            {
                "text": "PDF info",
                "metadata": {
                    "product_id": prod.id,
                    "source_type": "pdf",
                    "file_name": "SoundWave_Headphones_Guide.pdf",
                    "page": 2,
                    "section": "Key Features",
                },
                "distance": 0.4,
                "passed": True,
            },
        ]
        client = APIClient()
        with patch("rag.service.retrieve_chunks", return_value=(fake_chunks, fake_chunks)):
            with patch("rag.service.call_gemini", return_value=("Grounded answer", None)):
                res = client.post(
                    "/api/chat/",
                    {"message": "Tell me about SoundWave Pro ANC Headphones"},
                    format="json",
                )
        self.assertEqual(res.status_code, 200)
        self.assertEqual(len(res.data["sources"]), 2)
        cat_src = res.data["sources"][0]
        pdf_src = res.data["sources"][1]
        self.assertEqual(cat_src["file"], "Product catalog")
        self.assertIsNone(cat_src["page"])
        self.assertEqual(cat_src["link"], f"/products/{prod.id}")
        self.assertEqual(pdf_src["file"], "SoundWave_Headphones_Guide.pdf")
        self.assertEqual(pdf_src["page"], 2)
        self.assertEqual(pdf_src["link"], "/media/guides/SoundWave_Headphones_Guide.pdf#page=2")

    def test_conversation_history_last_3_exchanges_and_followup_retrieval(self):
        """Change 4: Keep last 3 exchanges in session, label as context-only in prompt, and combine follow-up queries."""
        client = APIClient()
        with patch("rag.service.call_gemini", side_effect=[
            ("Ans 1: 1. Hybrid ANC 2. Transparency Mode", None),
            ("Ans 2: IPX4 splash resistant", None),
            ("Ans 3: Price is $199.99", None),
            ("Ans 4: 2 years warranty", None),
            ("Ans 5: Transparency mode lets outside voices pass through.", None),
            ("Ans 6: More details on Transparency mode.", None),
        ]) as mock_gemini:
            client.post("/api/chat/", {"message": "What are the features of the wireless headphones?"}, format="json")
            with patch("rag.service.retrieve_chunks", wraps=retrieve_chunks) as spy_retrieve:
                r2 = client.post("/api/chat/", {"message": "Is it water resistant?"}, format="json")
                self.assertEqual(r2.status_code, 200)
                self.assertEqual(r2.data["product"]["slug"], "soundwave-pro-anc-headphones")
                self.assertEqual(
                    spy_retrieve.call_args.kwargs["question"],
                    "What are the features of the wireless headphones? Is it water resistant?",
                )

            client.post("/api/chat/", {"message": "What is its price?"}, format="json")
            client.post("/api/chat/", {"message": "What is the warranty on that?"}, format="json")
            r5 = client.post("/api/chat/", {"message": "tell me more about the second point"}, format="json")
            self.assertEqual(r5.status_code, 200)
            self.assertEqual(r5.data["product"]["slug"], "soundwave-pro-anc-headphones")

            r6 = client.post("/api/chat/", {"message": "tell me more"}, format="json")
            self.assertEqual(r6.status_code, 200)
            self.assertEqual(r6.data["product"]["slug"], "soundwave-pro-anc-headphones")

            # Session stores at most last 3 exchanges
            session_history = client.session.get("chat_history", [])
            self.assertEqual(len(session_history), 3)
            self.assertEqual(session_history[0]["question"], "What is the warranty on that?")
            self.assertEqual(session_history[2]["question"], "tell me more")

            # Prompt on 5th call included last 3 exchanges (turns 2, 3, 4), labelled as context only
            prompt_5 = mock_gemini.call_args_list[4][0][0]
            self.assertIn("Context Only - NOT a source of facts", prompt_5)
            self.assertNotIn("What are the features of the wireless headphones?", prompt_5)
            self.assertIn("Is it water resistant?", prompt_5)
            self.assertIn("What is its price?", prompt_5)
            self.assertIn("What is the warranty on that?", prompt_5)

    def test_delete_chat_clears_session_history_and_last_product(self):
        """Change 5: DELETE /api/chat/ clears chat_history and last_product_id."""
        client = APIClient()
        with patch("rag.service.call_gemini", return_value=("Mocked answer", None)):
            r1 = client.post(
                "/api/chat/",
                {"message": "What are the features of the wireless headphones?"},
                format="json",
            )
            self.assertEqual(r1.status_code, 200)
            self.assertIsNotNone(client.session.get("last_product_id"))
            self.assertTrue(len(client.session.get("chat_history", [])) > 0)

        del_res = client.delete("/api/chat/")
        self.assertEqual(del_res.status_code, 200)
        self.assertIsNone(client.session.get("last_product_id"))
        self.assertIsNone(client.session.get("chat_history"))

        # Follow-up "Is it water resistant?" now has no session product context
        with patch("rag.service.call_gemini") as mock_gemini:
            r2 = client.post("/api/chat/", {"message": "Is it water resistant?"}, format="json")
            self.assertEqual(r2.status_code, 200)
            self.assertIsNone(r2.data["product"])
            self.assertIn("Which product are you asking about?", r2.data["answer"])
            mock_gemini.assert_not_called()

    def test_unknown_product_does_not_answer_about_previous_product(self):
        """Change 6: Asking about an unsold product like 'Samsung TV' returns exact not-found message."""
        client = APIClient()
        with patch("rag.service.call_gemini", return_value=("Headphones answer", None)):
            r1 = client.post(
                "/api/chat/",
                {"message": "What are the features of the wireless headphones?"},
                format="json",
            )
            self.assertEqual(r1.data["product"]["slug"], "soundwave-pro-anc-headphones")

        for unknown_q in [
            "Tell me about the Samsung TV",
            "What is the price of Samsung TV?",
            "Samsung TV",
            "Tell me about Sony headphones",
        ]:
            with self.subTest(question=unknown_q):
                with patch("rag.service.call_gemini") as mock_gemini:
                    res = client.post("/api/chat/", {"message": unknown_q}, format="json")
                    self.assertEqual(res.status_code, 200)
                    self.assertEqual(res.data["answer"], NOT_FOUND_MESSAGE)
                    self.assertIsNone(res.data["product"])
                    self.assertEqual(res.data["sources"], [])
                    self.assertFalse(res.data["used_gemini"])
                    mock_gemini.assert_not_called()

    def test_non_string_message_and_nan_infinity_prices_do_not_500(self):
        """Change 7: Non-string message and NaN/Infinity min_price/max_price must not cause 500."""
        client = APIClient()
        for bad_msg in [123, ["hello"], {"text": "hi"}, True]:
            res = client.post("/api/chat/", {"message": bad_msg}, format="json")
            self.assertEqual(res.status_code, 400)

        for param_qs in [
            "min_price=NaN",
            "max_price=Infinity",
            "min_price=-Infinity&max_price=nan",
            "min_price=inf",
        ]:
            res = client.get(f"/api/products/?{param_qs}")
            self.assertEqual(res.status_code, 200)

    def test_product_list_search_word_start_and_smartwatch_variants(self):
        """Change 8: 'phone' must not match 'headphones'; 'smartwatch' and 'smart watch' both match."""
        client = APIClient()

        res_phone = client.get("/api/products/?search=phone")
        self.assertEqual(res_phone.status_code, 200)
        phone_names = [p["name"] for p in res_phone.data["results"]]
        self.assertIn("NovaPhone X5 Smartphone", phone_names)
        self.assertNotIn("SoundWave Pro ANC Headphones", phone_names)

        res_sw1 = client.get("/api/products/?search=smart+watch")
        res_sw2 = client.get("/api/products/?search=smartwatch")
        self.assertEqual(res_sw1.status_code, 200)
        self.assertEqual(res_sw2.status_code, 200)
        self.assertEqual(res_sw1.data["count"], 3)
        self.assertEqual(res_sw2.data["count"], 3)

        res_filtered = client.get("/api/products/?category=Electronics&brand=BrandX&price_range=100-200")
        self.assertEqual(res_filtered.status_code, 200)
        names = [p["name"] for p in res_filtered.data["results"]]
        self.assertIn("BrandX Smart Watch Pro", names)
        self.assertIn("BrandX Outdoor Smart Watch", names)

    def test_gemini_error_and_not_found_return_no_sources_and_no_product(self):
        """Change 9: On Gemini error or 'not found' answer, return no sources and no product card."""
        client = APIClient()

        with patch("rag.service.call_gemini", return_value=(None, "Rate limit reached")):
            err_res = client.post(
                "/api/chat/",
                {"message": "What are the features of the wireless headphones?"},
                format="json",
            )
            self.assertEqual(err_res.status_code, 200)
            self.assertEqual(err_res.data["answer"], "Rate limit reached")
            self.assertIsNone(err_res.data["product"])
            self.assertEqual(err_res.data["sources"], [])

        with patch("rag.service.call_gemini", return_value=(NOT_FOUND_MESSAGE, None)):
            nf_res = client.post(
                "/api/chat/",
                {"message": "What are the features of the wireless headphones?"},
                format="json",
            )
            self.assertEqual(nf_res.status_code, 200)
            self.assertEqual(nf_res.data["answer"], NOT_FOUND_MESSAGE)
            self.assertIsNone(nf_res.data["product"])
            self.assertEqual(nf_res.data["sources"], [])

    def test_laptop_charger_resolves_to_chargemax(self):
        """Change 10: 'laptop charger' keyword resolves directly to ChargeMax 65W USB-C GaN Charger."""
        client = APIClient()
        with patch("rag.service.call_gemini", return_value=("ChargeMax supports 65W USB-C PD.", None)):
            res = client.post(
                "/api/chat/",
                {"message": "Tell me about the laptop charger"},
                format="json",
            )
            self.assertEqual(res.status_code, 200)
            self.assertIsNotNone(res.data["product"])
            self.assertEqual(res.data["product"]["slug"], "chargemax-65w-gan-charger")

    def test_product_detail(self):
        product = Product.objects.first()
        client = APIClient()
        res = client.get(f"/api/products/{product.id}/")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data["name"], product.name)

    def test_unrelated_question_does_not_call_gemini(self):
        client = APIClient()
        with patch("rag.service.call_gemini") as mock_gemini:
            res = client.post(
                "/api/chat/",
                {"message": "What is the capital of France?"},
                format="json",
            )
            self.assertEqual(res.status_code, 200)
            self.assertEqual(res.data["answer"], NOT_FOUND_MESSAGE)
            self.assertIsNone(res.data["product"])
            self.assertEqual(res.data["sources"], [])
            self.assertFalse(res.data["used_gemini"])
            mock_gemini.assert_not_called()

    def test_at_most_4_chunks_sent_to_gemini(self):
        """Rule check: Gemini receives at most 4 retrieved chunks."""
        client = APIClient()
        with patch("rag.service.call_gemini", return_value=("Answer", None)) as mock_gemini:
            res = client.post(
                "/api/chat/",
                {"message": "What are the features of AeroBook Ultra 15 Laptop?"},
                format="json",
            )
            self.assertEqual(res.status_code, 200)
            prompt_sent = mock_gemini.call_args[0][0]
            self.assertLessEqual(prompt_sent.count("[Source:"), 4)

    def test_ordinal_feature_followup_after_price_question(self):
        """Item 1: 'Tell me more about the second feature' after 'How much is it?' uses 2nd top-level bullet."""
        client = APIClient()
        features_answer = (
            "Here are the key features:\n"
            "* Hybrid Active Noise Cancellation\n"
            "  * Sub-bullet that must be ignored\n"
            "* Transparency Mode for outside voices\n"
            "* 30-hour wireless battery life"
        )
        with patch("rag.service.call_gemini", side_effect=[
            (features_answer, None),
            ("The SoundWave Pro ANC Headphones cost $199.99.", None),
            ("Transparency Mode lets outside voices pass through clearly.", None),
        ]):
            r1 = client.post(
                "/api/chat/",
                {"message": "What are the features of SoundWave Pro ANC Headphones?"},
                format="json",
            )
            self.assertEqual(r1.status_code, 200)

            r2 = client.post("/api/chat/", {"message": "How much is it?"}, format="json")
            self.assertEqual(r2.status_code, 200)
            self.assertEqual(r2.data["product"]["slug"], "soundwave-pro-anc-headphones")

            with patch("rag.service.retrieve_chunks", wraps=retrieve_chunks) as spy_retrieve:
                r3 = client.post(
                    "/api/chat/",
                    {"message": "Tell me more about the second feature"},
                    format="json",
                )
                self.assertEqual(r3.status_code, 200)
                self.assertEqual(r3.data["product"]["slug"], "soundwave-pro-anc-headphones")
                self.assertEqual(
                    spy_retrieve.call_args.kwargs["question"],
                    "Transparency Mode for outside voices",
                )

    def test_current_product_followups_with_other_product_keywords(self):
        """Item 3: 'Does it...', 'Is there...', 'Can it charge my phone?', 'its...' stay on current product."""
        client = APIClient()
        with patch("rag.service.call_gemini", return_value=("Grounded answer", None)):
            r1 = client.post(
                "/api/chat/",
                {"message": "Tell me about ChargeMax 65W USB-C GaN Charger"},
                format="json",
            )
            self.assertEqual(r1.data["product"]["slug"], "chargemax-65w-gan-charger")

            for followup in [
                "Can it charge my phone?",
                "Does it work with a laptop?",
                "Is there USB-C?",
                "What is its laptop output?",
            ]:
                with self.subTest(question=followup):
                    res = client.post("/api/chat/", {"message": followup}, format="json")
                    self.assertEqual(res.status_code, 200)
                    self.assertIsNotNone(res.data["product"])
                    self.assertEqual(res.data["product"]["slug"], "chargemax-65w-gan-charger")

        # Unknown brand such as Samsung must still return not found
        with patch("rag.service.call_gemini") as mock_gemini:
            res_unknown = client.post(
                "/api/chat/",
                {"message": "Tell me about Samsung TV"},
                format="json",
            )
            self.assertEqual(res_unknown.status_code, 200)
            self.assertEqual(res_unknown.data["answer"], NOT_FOUND_MESSAGE)
            self.assertIsNone(res_unknown.data["product"])
            mock_gemini.assert_not_called()

    def test_no_false_unknown_product_detection(self):
        """Item 4: sharp, camera, speaker/speakers, scanner, capitalized words, 'tell me about' with history, 'does it support iPhone'."""
        nova = Product.objects.get(slug="novaphone-x5-smartphone")
        for msg in [
            "Does it have a sharp screen?",
            "How is the camera?",
            "Does it have a speaker?",
            "Does it have stereo speakers?",
            "Does it have a fingerprint scanner?",
            "Does it support Travel Case?",
        ]:
            prod, _, meta = _identify_product_with_context(msg, last_product_id=nova.id)
            self.assertFalse(meta["unknown_product"], f"Falsely flagged unknown for: {msg}")
            self.assertEqual(prod.id, nova.id)

        client = APIClient()
        with patch("rag.service.call_gemini", return_value=("Grounded answer", None)):
            r1 = client.post(
                "/api/chat/",
                {"message": "Tell me about NovaPhone X5 Smartphone"},
                format="json",
            )
            self.assertEqual(r1.data["product"]["slug"], "novaphone-x5-smartphone")

            for valid_q in [
                "Does it have a sharp display?",
                "How is the camera?",
                "Tell me about the battery",
                "Does it work with Bluetooth Audio?",
            ]:
                with self.subTest(question=valid_q):
                    res = client.post("/api/chat/", {"message": valid_q}, format="json")
                    self.assertEqual(res.status_code, 200)
                    self.assertIsNotNone(res.data["product"])
                    self.assertEqual(res.data["product"]["slug"], "novaphone-x5-smartphone")

            # "stereo speakers" on AeroBook Ultra 15 Laptop (which has dual stereo speakers in its PDF)
            r_laptop = client.post(
                "/api/chat/",
                {"message": "Tell me about AeroBook Ultra 15 Laptop"},
                format="json",
            )
            self.assertEqual(r_laptop.data["product"]["slug"], "aerobook-ultra-15-laptop")
            r_speakers = client.post(
                "/api/chat/",
                {"message": "Does it have stereo speakers?"},
                format="json",
            )
            self.assertEqual(r_speakers.status_code, 200)
            self.assertIsNotNone(r_speakers.data["product"])
            self.assertEqual(r_speakers.data["product"]["slug"], "aerobook-ultra-15-laptop")

            # "Does it support iPhone?" treated as compatibility question on current product
            r_compat_base = client.post(
                "/api/chat/",
                {"message": "Tell me about ChargeMax 65W USB-C GaN Charger"},
                format="json",
            )
            self.assertEqual(r_compat_base.data["product"]["slug"], "chargemax-65w-gan-charger")
            r_compat = client.post(
                "/api/chat/",
                {"message": "Does it support iPhone?"},
                format="json",
            )
            self.assertEqual(r_compat.status_code, 200)
            self.assertIsNotNone(r_compat.data["product"])
            self.assertEqual(r_compat.data["product"]["slug"], "chargemax-65w-gan-charger")

        # When there is no previous product, "Tell me about <unknown>" still returns not found
        client.delete("/api/chat/")
        with patch("rag.service.call_gemini") as mock_gemini:
            r_no_prev = client.post(
                "/api/chat/",
                {"message": "Tell me about the Acme Widget"},
                format="json",
            )
            self.assertEqual(r_no_prev.status_code, 200)
            self.assertEqual(r_no_prev.data["answer"], NOT_FOUND_MESSAGE)
            self.assertIsNone(r_no_prev.data["product"])
            mock_gemini.assert_not_called()
