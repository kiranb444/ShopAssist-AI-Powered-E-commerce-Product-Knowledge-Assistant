import re
from pathlib import Path
from django.conf import settings
from django.core.management.base import BaseCommand
from pypdf import PdfReader

from products.models import Product
from rag.chroma_client import get_chroma_collection


SECTION_PATTERN = re.compile(r"SECTION:\s*(.+)")


def split_page_into_sections(page_text: str) -> list[tuple[str, str]]:
    """Split extracted PDF page text into (section_title, section_body) pairs."""
    lines = [line.strip() for line in page_text.splitlines() if line.strip()]
    sections = []
    current_title = None
    current_lines = []

    for line in lines:
        match = SECTION_PATTERN.match(line)
        if match:
            if current_title and current_lines:
                sections.append((current_title, " ".join(current_lines)))
            current_title = match.group(1).strip()
            current_lines = []
        else:
            if current_title is not None:
                current_lines.append(line)

    if current_title and current_lines:
        sections.append((current_title, " ".join(current_lines)))

    return sections


def chunk_text_words(text: str, max_words: int = 135, overlap: int = 20) -> list[str]:
    """Split text into chunks of roughly 100-150 words with small overlap."""
    words = text.split()
    if not words:
        return []
    if len(words) <= max_words:
        return [" ".join(words)]

    chunks = []
    step = max(1, max_words - overlap)
    start = 0
    while start < len(words):
        end = min(len(words), start + max_words)
        chunks.append(" ".join(words[start:end]))
        if end == len(words):
            break
        start += step
        # Avoid a tiny trailing chunk by extending the previous split naturally
        if len(words) - start < 60 and len(words) - (start - step) <= 155:
            chunks[-1] = " ".join(words[start - step:])
            break
    return chunks


class Command(BaseCommand):
    help = "Extract PDF pages, split by section and 100-150 word chunks, and upsert into ChromaDB."

    def handle(self, *args, **options):
        collection = get_chroma_collection()
        products = Product.objects.all()

        if not products.exists():
            self.stdout.write(self.style.WARNING("No products found. Run seed_products first."))
            return

        total_chunks = 0
        for product in products:
            ids = []
            documents = []
            metadatas = []

            # 1. One catalog chunk per product (SQLite remains source of truth for current values)
            catalog_text = (
                f"Product Catalog: {product.name}. "
                f"Brand: {product.brand}. "
                f"Category: {product.category}. "
                f"Price: ${product.price}. "
                f"Rating: {product.rating} out of 5 ({product.review_count} reviews). "
                f"Warranty: {product.warranty}. "
                f"Description: {product.short_description}"
            )
            ids.append(f"product_{product.id}_catalog")
            documents.append(catalog_text)
            metadatas.append(
                {
                    "product_id": product.id,
                    "source_type": "catalog",
                    "section": "Product Catalog",
                }
            )

            # 2. PDF guide chunks
            pdf_path = Path(settings.MEDIA_ROOT) / product.pdf_file
            file_name = pdf_path.name
            if not pdf_path.exists():
                self.stdout.write(self.style.WARNING(f"Missing PDF for {product.name}: {pdf_path}"))
            else:
                reader = PdfReader(str(pdf_path))
                for page_num, page in enumerate(reader.pages, start=1):
                    raw_text = page.extract_text() or ""
                    sections = split_page_into_sections(raw_text)
                    if not sections and raw_text.strip():
                        sections = [("General", " ".join(raw_text.split()))]

                    for sec_idx, (section_name, body_text) in enumerate(sections):
                        word_chunks = chunk_text_words(body_text, max_words=135, overlap=20)
                        for chunk_idx, chunk in enumerate(word_chunks):
                            chunk_id = f"product_{product.id}_p{page_num}_s{sec_idx}_c{chunk_idx}"
                            ids.append(chunk_id)
                            documents.append(f"{section_name}: {chunk}")
                            metadatas.append(
                                {
                                    "product_id": product.id,
                                    "source_type": "pdf",
                                    "file_name": file_name,
                                    "page": page_num,
                                    "section": section_name,
                                }
                            )

            # Remove any stale chunks for this product before upserting so re-running is idempotent
            collection.delete(where={"product_id": product.id})
            if ids:
                collection.upsert(ids=ids, documents=documents, metadatas=metadatas)
                total_chunks += len(ids)

            self.stdout.write(f"Ingested {len(ids)} chunks for {product.name} ({file_name})")

        self.stdout.write(
            self.style.SUCCESS(
                f"Ingestion complete. Upserted {total_chunks} chunks. "
                f"Collection total count: {collection.count()}."
            )
        )
