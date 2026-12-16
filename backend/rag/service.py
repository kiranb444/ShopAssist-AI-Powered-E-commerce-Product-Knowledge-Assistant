import logging
import re
from django.conf import settings
from google import genai
from google.genai.errors import APIError

from products.models import Product
from rag.chroma_client import get_chroma_collection

logger = logging.getLogger("rag")

NOT_FOUND_MESSAGE = "I couldn't find that in the product documents"

CATALOG_ATTR_PATTERN = re.compile(
    r"\b(price|cost|rating|ratings|reviews?|warranty|warranties)\b|\bhow\s+much\b",
    re.IGNORECASE,
)

FOLLOWUP_PATTERN = re.compile(
    r"\b("
    r"it|its|it's|that|this|they|them|their|these|those|"
    r"the product|this product|that product|the item|this item|that item|"
    r"tell me more|more details|more info|elaborate|explain more|"
    r"first point|second point|third point|point \d+|what else|anything else"
    r")\b",
    re.IGNORECASE,
)

UNKNOWN_BRANDS = {
    "samsung", "sony", "lg", "panasonic", "philips", "toshiba",
    "hisense", "tcl", "vizio", "bose", "jbl", "sennheiser", "beats",
    "skullcandy", "sonos", "garmin", "fitbit", "xiaomi", "huawei",
    "oneplus", "oppo", "vivo", "motorola", "nokia", "pixel", "iphone",
    "ipad", "macbook", "imac", "airpods", "hp", "dell", "lenovo", "asus",
    "acer", "msi", "razer", "logitech", "corsair", "anker", "belkin",
    "dyson", "shark", "keurig", "nespresso", "kitchenaid", "ninja",
    "playstation", "ps5", "ps4", "xbox", "nintendo", "kindle", "roku",
    "gopro", "canon", "nikon", "fujifilm", "apple",
}

UNKNOWN_PRODUCT_NOUNS = {
    "tv", "tvs", "television", "televisions", "refrigerator", "fridge",
    "microwave", "dishwasher", "vacuum", "washer", "dryer", "toaster",
    "blender", "oven", "projector", "printer",
    "router", "modem", "soundbar", "earbuds",
    "tablet", "console", "drone", "coffee maker", "air conditioner",
}

COMPATIBILITY_CONTEXT_PATTERN = re.compile(
    r"\b(work|works|working|connect|connects|connected|pair|pairs|paired|"
    r"compatible|support|supports|supporting|charge|charges|charging|"
    r"use|used|stream|play)\b"
    r"(?:\s+\w+){0,3}\s*$",
    re.IGNORECASE,
)

EXPLICIT_PRODUCT_SUBJECT_PATTERN = re.compile(
    r"\b(?:tell me about|do you (?:sell|have|carry)|price of|cost of|"
    r"warranty (?:of|on|for)|rating of|reviews? (?:of|for)|features of|specs of)\s+"
    r"(?:the\s+|a\s+|an\s+)?([a-z0-9][a-z0-9\s-]{1,40})",
    re.IGNORECASE,
)

GENERIC_SUBJECT_WORDS = {
    "it", "its", "this", "that", "them", "these", "those", "product",
    "item", "one", "features", "specs", "specifications", "warranty",
    "price", "rating", "reviews", "point", "first", "second", "third",
    "fourth", "fifth",
}

ORDINAL_MAP = {
    "first": 0, "1st": 0,
    "second": 1, "2nd": 1,
    "third": 2, "3rd": 2,
    "fourth": 3, "4th": 3,
    "fifth": 4, "5th": 4,
}

ORDINAL_FEATURE_PATTERN = re.compile(
    r"\b(first|1st|second|2nd|third|3rd|fourth|4th|fifth|5th)\s+"
    r"(?:feature|point|bullet|item|one)\b",
    re.IGNORECASE,
)

VAGUE_FOLLOWUP_PATTERN = re.compile(
    r"\b(tell me more|elaborate|what else|anything else|more details|more info|explain more|go on|continue)\b",
    re.IGNORECASE,
)

CURRENT_PRODUCT_CUE_PATTERN = re.compile(
    r"\b(it|its|it's)\b|"
    r"^\s*(?:is|are)\s+there\b|"
    r"\b(?:first|1st|second|2nd|third|3rd|fourth|4th|fifth|5th)\s+(?:feature|point|bullet|item|one)\b|"
    r"^\s*(?:tell me more|elaborate|what else|anything else|more details|more info|explain more)\b",
    re.IGNORECASE,
)


def _phrase_in_text(phrase: str, text: str) -> bool:
    pattern = r"\b" + re.escape(phrase.lower().strip()) + r"\b"
    return bool(re.search(pattern, text))


def is_catalog_attribute_question(message: str) -> bool:
    """Return True if the question asks about price, cost, rating, reviews, or warranty."""
    return bool(CATALOG_ATTR_PATTERN.search(message or ""))


def is_followup_message(message: str) -> bool:
    """Return True if the message contains conversational follow-up cues."""
    return bool(FOLLOWUP_PATTERN.search(message or ""))


def _term_in_compatibility_context(term: str, msg_lower: str) -> bool:
    for match in re.finditer(r"\b" + re.escape(term) + r"\b", msg_lower):
        prefix = msg_lower[: match.start()]
        if COMPATIBILITY_CONTEXT_PATTERN.search(prefix):
            return True
    return False


def _mentions_unknown_brand(message: str, had_known_brand_or_name: bool) -> bool:
    """
    Detect if an unknown competitor brand is mentioned as the subject
    (e.g., 'Sony headphones'), ignoring compatibility targets like 'work with Samsung TV'.
    """
    msg_lower = message.lower().strip()
    has_followup = is_followup_message(message)

    for brand in UNKNOWN_BRANDS:
        if _phrase_in_text(brand, msg_lower):
            if (had_known_brand_or_name or has_followup) and _term_in_compatibility_context(brand, msg_lower):
                continue
            return True
    return False


def _extract_top_level_bullets(answer_text: str) -> list[str]:
    """Extract unindented top-level bullet or numbered list items from an assistant answer."""
    bullets = []
    for raw_line in (answer_text or "").splitlines():
        if raw_line.startswith(("  ", "\t")):
            continue
        stripped = raw_line.strip()
        match = re.match(r"^(?:[-*+]|\d+[.)])\s+(.+)$", stripped)
        if match:
            item = re.sub(r"\*\*([^*]+)\*\*", r"\1", match.group(1).strip())
            if item:
                bullets.append(item)
    return bullets


def _resolve_ordinal_bullet_query(message: str, history: list[dict] | None) -> str | None:
    """
    If message asks about the first..fifth feature/point, return that top-level
    bullet from the latest previous answer that contains a list.
    """
    if not history:
        return None
    match = ORDINAL_FEATURE_PATTERN.search(message or "")
    if not match:
        return None
    idx = ORDINAL_MAP.get(match.group(1).lower())
    if idx is None:
        return None
    for ex in reversed(history):
        bullets = _extract_top_level_bullets(ex.get("answer") or "")
        if bullets:
            if idx < len(bullets):
                return bullets[idx]
            return None
    return None


def _mentions_unknown_product(
    message: str, had_known_brand_or_name: bool, has_last_product: bool = False
) -> bool:
    """
    Detect whether the user is asking about a product or brand we don't sell
    when no known product matched by name or keyword.
    """
    if _mentions_unknown_brand(message, had_known_brand_or_name=had_known_brand_or_name):
        return True

    if had_known_brand_or_name:
        return False

    msg_lower = message.lower().strip()
    has_followup = is_followup_message(message)

    for noun in UNKNOWN_PRODUCT_NOUNS:
        if _phrase_in_text(noun, msg_lower):
            if has_followup and _term_in_compatibility_context(noun, msg_lower):
                continue
            return True

    # Apply the "tell me about X" unknown check only when there is no previous product
    if not has_last_product:
        subj_match = EXPLICIT_PRODUCT_SUBJECT_PATTERN.search(msg_lower)
        if subj_match:
            subject_words = re.findall(r"[a-z0-9]+", subj_match.group(1))
            if subject_words and all(w not in GENERIC_SUBJECT_WORDS for w in subject_words[:2]):
                return True

    return False


def _identify_product_with_context(
    message: str, explicit_product_id=None, last_product_id=None
) -> tuple[Product | None, str | None, dict]:
    """
    Identify the target product from explicit_product_id, message text, or last_product_id.
    Returns (product_or_none, clarification_or_none, context_meta).
    """
    meta = {"used_last_product": False, "unknown_product": False}

    if explicit_product_id is not None:
        try:
            return Product.objects.get(id=int(explicit_product_id)), None, meta
        except (Product.DoesNotExist, ValueError, TypeError):
            return None, "I couldn't find the selected product. Please choose a valid product.", meta

    products = list(Product.objects.all())
    msg_lower = message.lower().strip()

    # 1. Exact product name match
    for product in products:
        if product.name.lower() in msg_lower:
            return product, None, meta

    # 1b. Follow-up cues ("Does it...", "Is there...", "Can it charge my phone?", "its ...")
    # stay on the current product even if they mention another product's keyword,
    # while unknown brands (e.g. Samsung outside compatibility context) still return not found.
    if last_product_id is not None and CURRENT_PRODUCT_CUE_PATTERN.search(message):
        if _mentions_unknown_brand(message, had_known_brand_or_name=True):
            meta["unknown_product"] = True
            return None, None, meta
        try:
            meta["used_last_product"] = True
            return Product.objects.get(id=int(last_product_id)), None, meta
        except (Product.DoesNotExist, ValueError, TypeError):
            meta["used_last_product"] = False

    # 2. Keyword + brand scoring
    scored = []
    brand_matched_ids = set()
    for product in products:
        score = 0
        if product.brand and _phrase_in_text(product.brand, msg_lower):
            score += 3
            brand_matched_ids.add(product.id)

        keywords = [kw.strip() for kw in (product.keywords or "").split(",") if kw.strip()]
        for kw in keywords:
            if _phrase_in_text(kw, msg_lower):
                word_count = len(kw.split())
                score += 4 * word_count if word_count > 1 else 3

        if score > 0:
            scored.append((score, product))

    if scored:
        scored.sort(key=lambda item: item[0], reverse=True)
        top_score = scored[0][0]
        top_matches = [prod for s, prod in scored if s == top_score]

        # If a generic keyword matched (e.g. "headphones") but an unknown brand was asked
        # (e.g. "Sony headphones"), treat it as an unknown product we don't sell.
        if _mentions_unknown_brand(message, had_known_brand_or_name=True):
            meta["unknown_product"] = True
            return None, None, meta

        if len(top_matches) == 1:
            return top_matches[0], None, meta

        # Multiple products tied (e.g. "this smartwatch"): check if last_product_id is among them
        if last_product_id is not None:
            for prod in top_matches:
                if prod.id == last_product_id:
                    meta["used_last_product"] = True
                    return prod, None, meta

        names = ", ".join(p.name for p in top_matches)
        return None, f"Which product are you asking about? Please specify one of: {names}.", meta

    # Check if user asked about a product we don't sell before falling back to last_product_id
    if _mentions_unknown_product(
        message,
        had_known_brand_or_name=False,
        has_last_product=(last_product_id is not None),
    ):
        meta["unknown_product"] = True
        return None, None, meta

    # 3. No product mentioned in message -> fall back to last product in conversation
    if last_product_id is not None:
        try:
            meta["used_last_product"] = True
            return Product.objects.get(id=int(last_product_id)), None, meta
        except (Product.DoesNotExist, ValueError, TypeError):
            meta["used_last_product"] = False

    return None, None, meta


def identify_product(message: str, explicit_product_id=None, last_product_id=None):
    """
    Identify the target product from explicit_product_id, the message text,
    or the conversation's last_product_id.
    Returns (product_or_none, clarification_message_or_none).
    """
    product, clarification, _ = _identify_product_with_context(
        message=message,
        explicit_product_id=explicit_product_id,
        last_product_id=last_product_id,
    )
    return product, clarification


def retrieve_chunks(question: str, product: Product | None) -> tuple[list[dict], list[dict]]:
    """
    Query ChromaDB for the top 4 chunks (filtered by product_id if known),
    log every retrieved chunk and its cosine distance, and filter by threshold.
    Returns (all_retrieved, passing_chunks).
    """
    collection = get_chroma_collection()
    total = collection.count()
    if total == 0:
        logger.warning("ChromaDB collection is empty. Run `python manage.py ingest_docs` first.")
        return [], []

    query_kwargs = {
        "query_texts": [question],
        "n_results": min(4, total),
        "include": ["documents", "metadatas", "distances"],
    }
    if product is not None:
        query_kwargs["where"] = {"product_id": product.id}

    results = collection.query(**query_kwargs)

    docs = (results.get("documents") or [[]])[0]
    metas = (results.get("metadatas") or [[]])[0]
    dists = (results.get("distances") or [[]])[0]

    threshold = settings.CHROMA_DISTANCE_THRESHOLD
    all_retrieved = []
    passing = []

    logger.info(
        "RAG retrieval | question=%r | product=%s | threshold=%.3f",
        question,
        product.name if product else "None (unfiltered)",
        threshold,
    )

    for idx, (doc, meta, dist) in enumerate(zip(docs, metas, dists), start=1):
        passed = dist <= threshold
        entry = {
            "text": doc,
            "metadata": meta or {},
            "distance": float(dist),
            "passed": passed,
        }
        all_retrieved.append(entry)
        if passed:
            passing.append(entry)

        logger.info(
            "  Chunk %d | distance=%.4f | passed=%s | source_type=%s | file=%s | page=%s | section=%s | preview=%r",
            idx,
            dist,
            passed,
            (meta or {}).get("source_type", "pdf"),
            (meta or {}).get("file_name"),
            (meta or {}).get("page"),
            (meta or {}).get("section"),
            doc[:110],
        )

    return all_retrieved, passing


def build_prompt(
    question: str,
    product: Product,
    passing_chunks: list[dict],
    history: list[dict] | None = None,
) -> str:
    """Build a strict grounding prompt with DB fields, passing chunks, and optional session history."""
    product_fields = (
        f"Name: {product.name}\n"
        f"Brand: {product.brand}\n"
        f"Category: {product.category}\n"
        f"Price: ${product.price}\n"
        f"Rating: {product.rating} / 5 ({product.review_count} reviews)\n"
        f"Warranty: {product.warranty}\n"
        f"Description: {product.short_description}"
    )

    formatted_chunks = []
    for c in passing_chunks[:4]:
        meta = c.get("metadata", {})
        if meta.get("source_type") == "catalog":
            header = f"[Source: Product Catalog | Section: {meta.get('section', 'Product Catalog')}]"
        else:
            header = f"[Source: {meta.get('file_name')} | Page {meta.get('page')} | Section: {meta.get('section')}]"
        formatted_chunks.append(f"{header}\n{c['text']}")

    chunks_text = (
        "\n\n".join(formatted_chunks)
        if formatted_chunks
        else "(No document chunks passed the similarity threshold; answer price, rating, reviews, or warranty from the Product Database Fields above.)"
    )

    history_section = ""
    recent_history = (history or [])[-3:]
    if recent_history:
        history_lines = []
        for ex in recent_history:
            q = (ex.get("question") or "").strip()
            a = (ex.get("answer") or "").strip()
            if q or a:
                history_lines.append(f"User: {q}\nAssistant: {a}")
        if history_lines:
            history_section = (
                "--- Recent Conversation History (Context Only - NOT a source of facts) ---\n"
                + "\n".join(history_lines)
                + "\n\n"
            )

    return (
        "You are ShopAssist, an e-commerce product knowledge assistant.\n"
        "Answer the user's question using ONLY the Product Database Fields and the Product Document Excerpts below.\n"
        "If Recent Conversation History is provided, use it ONLY as conversational context to understand follow-ups "
        '(such as "it", "that", "the second point", or "tell me more") — NEVER treat conversation history as a source of facts.\n'
        "Do NOT use outside knowledge or invent details. If the answer is not in the provided Product Database Fields or Product Document Excerpts, "
        f'reply exactly: "{NOT_FOUND_MESSAGE}".\n'
        "Keep the answer clear, helpful, and concise (use bullet points when listing features).\n\n"
        f"--- Product Database Fields ---\n{product_fields}\n\n"
        f"--- Product Document Excerpts ---\n{chunks_text}\n\n"
        f"{history_section}"
        f"--- User Question ---\n{question}"
    )


def call_gemini(prompt: str) -> tuple[str | None, str | None]:
    """
    Call Gemini API using google-genai.
    Returns (answer_text, error_message).
    """
    if not settings.GEMINI_API_KEY:
        return None, (
            "Gemini API key is not configured yet. Please add GEMINI_API_KEY to backend/.env "
            "and restart the backend server."
        )

    try:
        client = genai.Client(api_key=settings.GEMINI_API_KEY)
        response = client.models.generate_content(
            model=settings.GEMINI_MODEL,
            contents=prompt,
        )
        text = (response.text or "").strip()
        if not text:
            return None, "The AI model returned an empty response. Please try asking again."
        return text, None
    except APIError as exc:
        logger.error("Gemini APIError (code=%s): %s", getattr(exc, "code", None), exc)
        err_str = str(exc).lower()
        if getattr(exc, "code", None) == 429 or "429" in err_str or "quota" in err_str or "resource_exhausted" in err_str:
            return None, (
                "Rate limit reached on the Gemini free tier. Please wait a few seconds and try again."
            )
        if getattr(exc, "code", None) in (401, 403) or "api key" in err_str or "permission" in err_str:
            return None, (
                "The configured Gemini API key appears invalid or unauthorized. Please check GEMINI_API_KEY in backend/.env."
            )
        return None, "Unable to reach the Gemini AI service right now. Please try again shortly."
    except Exception as exc:
        logger.exception("Unexpected error calling Gemini: %s", exc)
        err_str = str(exc).lower()
        if "429" in err_str or "quota" in err_str or "resource_exhausted" in err_str:
            return None, "Rate limit reached on the Gemini free tier. Please wait a few seconds and try again."
        return None, "An unexpected error occurred while generating the answer. Please try again."


def format_sources(
    passing_chunks: list[dict],
    include_catalog_for_product: Product | None = None,
) -> list[dict]:
    """Deduplicate passing chunk metadata into source link objects."""
    seen = set()
    sources = []
    for chunk in passing_chunks:
        meta = chunk.get("metadata", {})
        if meta.get("source_type") == "catalog":
            product_id = meta.get("product_id")
            if product_id is None:
                continue
            key = ("catalog", product_id)
            if key in seen:
                continue
            seen.add(key)
            sources.append(
                {
                    "source_type": "catalog",
                    "file": "Product catalog",
                    "page": None,
                    "section": meta.get("section", "Product Catalog"),
                    "link": f"/products/{product_id}",
                }
            )
            continue

        file_name = meta.get("file_name")
        page = meta.get("page")
        if not file_name or not page:
            continue
        key = ("pdf", file_name, page)
        if key in seen:
            continue
        seen.add(key)
        sources.append(
            {
                "source_type": "pdf",
                "file": file_name,
                "page": page,
                "section": meta.get("section", ""),
                "link": f"/media/guides/{file_name}#page={page}",
            }
        )

    if include_catalog_for_product is not None:
        key = ("catalog", include_catalog_for_product.id)
        if key not in seen:
            seen.add(key)
            sources.append(
                {
                    "source_type": "catalog",
                    "file": "Product catalog",
                    "page": None,
                    "section": "Product Catalog",
                    "link": f"/products/{include_catalog_for_product.id}",
                }
            )

    return sources


def answer_question(
    message: str,
    explicit_product_id=None,
    last_product_id=None,
    history: list[dict] | None = None,
) -> dict:
    """
    End-to-end RAG pipeline for a single chat turn.
    Returns dict with keys:
      answer, product (Product|None), sources, used_gemini,
      new_last_product_id, clear_last_product, is_error.
    """
    product, clarification, ctx_meta = _identify_product_with_context(
        message=message,
        explicit_product_id=explicit_product_id,
        last_product_id=last_product_id,
    )

    if ctx_meta.get("unknown_product"):
        logger.info("RAG unknown product | question=%r", message)
        return {
            "answer": NOT_FOUND_MESSAGE,
            "product": None,
            "sources": [],
            "used_gemini": False,
            "new_last_product_id": None,
            "clear_last_product": True,
            "is_error": False,
        }

    if clarification:
        logger.info("RAG clarification requested | question=%r | reason=%s", message, clarification)
        return {
            "answer": clarification,
            "product": None,
            "sources": [],
            "used_gemini": False,
            "new_last_product_id": last_product_id,
            "clear_last_product": False,
            "is_error": False,
        }

    # For ordinal feature/point follow-ups, use the referenced top-level bullet
    # from the latest previous answer that contains a list.
    ordinal_query = _resolve_ordinal_bullet_query(message, history) if product is not None else None

    # For follow-ups ("it", "that", "the second point", "tell me more"), combine
    # the previous question with the new one while keeping the same product.
    retrieval_query = ordinal_query or message
    if (
        ordinal_query is None
        and product is not None
        and ctx_meta.get("used_last_product")
        and history
        and history[-1].get("question")
    ):
        prev_q = history[-1]["question"]
        prev_words = set(re.findall(r"[a-z0-9]+", prev_q.lower()))
        vague_words = {
            "it", "its", "that", "this", "they", "them", "their", "these", "those",
            "tell", "me", "more", "about", "the", "a", "an", "first", "second",
            "third", "fourth", "fifth", "point", "feature", "please", "explain",
            "elaborate", "details", "info", "what", "is", "are", "and",
        }
        if prev_words and prev_words.issubset(vague_words) and history[-1].get("retrieval_query"):
            prev_q = history[-1]["retrieval_query"]
        retrieval_query = f"{prev_q} {message}"

    _, passing_chunks = retrieve_chunks(question=retrieval_query, product=product)

    # For vague follow-ups ("tell me more", "elaborate", "what else"), if no chunk passes
    # the threshold, retry with earlier retrieval queries from the chat history, newest first.
    if (
        not passing_chunks
        and product is not None
        and history
        and VAGUE_FOLLOWUP_PATTERN.search(message)
    ):
        tried = {retrieval_query}
        for ex in reversed(history):
            candidate = (ex.get("retrieval_query") or ex.get("question") or "").strip()
            if not candidate or candidate in tried:
                continue
            tried.add(candidate)
            _, retry_passing = retrieve_chunks(question=candidate, product=product)
            if retry_passing:
                passing_chunks = retry_passing
                retrieval_query = candidate
                break

    catalog_question = is_catalog_attribute_question(message)

    # Strict rule: if no chunk passes the distance threshold and rule 2 doesn't apply, do NOT call Gemini.
    if not passing_chunks and not (product is not None and catalog_question):
        return {
            "answer": NOT_FOUND_MESSAGE,
            "product": None,
            "sources": [],
            "used_gemini": False,
            "new_last_product_id": last_product_id,
            "clear_last_product": False,
            "is_error": False,
        }

    # Chunks passed, but no product was identified (e.g. fresh chat asking "is it water resistant?")
    if product is None:
        return {
            "answer": (
                "Which product are you asking about? Please include a product name "
                "(for example: SoundWave Pro ANC Headphones, AeroBook Ultra 15 Laptop, "
                "NovaPhone X5 Smartphone, or BrandX Smart Watch Pro)."
            ),
            "product": None,
            "sources": [],
            "used_gemini": False,
            "new_last_product_id": last_product_id,
            "clear_last_product": False,
            "is_error": False,
        }

    prompt = build_prompt(
        question=message,
        product=product,
        passing_chunks=passing_chunks,
        history=history,
    )
    answer_text, error_msg = call_gemini(prompt)

    if error_msg:
        return {
            "answer": error_msg,
            "product": None,
            "sources": [],
            "used_gemini": True,
            "new_last_product_id": last_product_id,
            "clear_last_product": False,
            "is_error": True,
        }

    if answer_text.strip().rstrip(".") == NOT_FOUND_MESSAGE:
        return {
            "answer": NOT_FOUND_MESSAGE,
            "product": None,
            "sources": [],
            "used_gemini": True,
            "new_last_product_id": last_product_id,
            "clear_last_product": False,
            "is_error": False,
        }

    sources = format_sources(
        passing_chunks,
        include_catalog_for_product=product if catalog_question else None,
    )

    return {
        "answer": answer_text,
        "product": product,
        "sources": sources,
        "used_gemini": True,
        "new_last_product_id": product.id,
        "clear_last_product": False,
        "is_error": False,
        "retrieval_query": retrieval_query,
    }
