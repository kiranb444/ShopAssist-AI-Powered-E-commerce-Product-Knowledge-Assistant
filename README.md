# ShopAssist — E-commerce Product Knowledge Assistant

ShopAssist is a full-stack Retrieval-Augmented Generation (RAG) web application built with **Django**, **Django REST Framework**, **SQLite**, **ChromaDB**, **Google Gemini**, and **React (Vite)**. It answers customer questions about products strictly from multi-page product PDF guides and database catalog fields, citing clickable PDF page sources and matching products.

---

## Project Structure

```text
ecom_proj_ai/
├── backend/
│   ├── shopassist/         # Django settings, URLs, WSGI
│   ├── products/           # Product model, seed_products command, search/detail APIs
│   ├── rag/                # ChromaDB client, ingest_docs command, RAG chat service & API
│   ├── media/              # Generated SVG product images & 4-page PDF guides
│   ├── chroma_db/          # Persistent ChromaDB vector store
│   ├── .env.example        # Environment variable template
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/     # Sidebar Layout and SVG Icons
│   │   └── pages/          # Home, Product Assistant, Product Search, Product Details, About
│   ├── vite.config.js      # Proxies /api and /media to Django (127.0.0.1:8000)
│   └── package.json
├── README.md
└── EXPLANATION.md
```

---

## Prerequisites

- Python 3.11+ (tested with `.venv` in `backend/`)
- Node.js 18+ and npm
- A Google Gemini API key (free tier supported)

---

## Backend Setup (`backend/`)

1. Create and activate a virtual environment:

   **Windows (PowerShell):**
   ```powershell
   cd backend
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   **macOS / Linux:**
   ```bash
   cd backend
   python3 -m venv .venv
   source .venv/bin/activate
   ```

2. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Configure environment variables:
   Copy `.env.example` to `.env` (if not already present) and add your Gemini API key:
   ```env
   GEMINI_API_KEY=your_gemini_api_key_here
   GEMINI_MODEL=gemini-3.5-flash-lite
   CHROMA_DISTANCE_THRESHOLD=0.72
   DEBUG=True
   ```
   > **Note:** Never commit `backend/.env` or hardcode your API key.

4. Run database migrations, seed the 10 fictional products & PDF guides, and ingest PDFs + catalog chunks into ChromaDB:
   ```bash
   python manage.py migrate
   python manage.py seed_products
   python manage.py ingest_docs
   ```
   *(Re-running `seed_products` or `ingest_docs` is idempotent and will not create duplicate records or duplicate chunks. `ingest_docs` embeds PDF guide chunks plus one `source_type="catalog"` chunk per product while keeping SQLite as the source of truth for current values.)*

5. Start the Django backend server:
   ```bash
   python manage.py runserver
   ```
   The API will be available at `http://127.0.0.1:8000/api/`.

---

## Frontend Setup (`frontend/`)

1. Open a second terminal and install npm dependencies:
   ```bash
   cd frontend
   npm install
   ```

2. Start the Vite development server:
   ```bash
   npm run dev
   ```
   Open **http://localhost:5173** in your browser. Vite automatically proxies `/api/*` and `/media/*` requests to `http://127.0.0.1:8000`.

---

## API Endpoints

- `GET /api/products/` — List and search products with query parameters:
  - `search`: word-start search across name, brand, category, description, and keywords (supports both `"smartwatch"` and `"smart watch"`, without matching substrings like `"phone"` inside `"headphones"`)
  - `category`: filter by category (`Electronics`, `Accessories`, `Home & Living`)
  - `brand`: filter by brand (`SoundWave`, `TechPro`, `NovaTech`, `BrandX`, `PureHome`)
  - `price_range`: filter by bucket (`0-50`, `50-100`, `100-200`, `200+`) or finite `min_price` / `max_price` (`NaN`/`Infinity` are safely ignored)
- `GET /api/products/<id>/` — Retrieve details for a single product
- `POST /api/chat/` — Send `{ "message": "...", "product_id": <optional> }`, returns `{ "answer", "product", "sources", "used_gemini" }` (tracks the last 3 exchanges and last product in the Django session; catalog sources link to `/products/<id>`, PDF sources include file name and page)
- `DELETE /api/chat/` — Clear the current session's conversation history and last product

---

## Running Automated Tests

From `backend/` (with the virtual environment activated):
```bash
python manage.py test
```
*(Tests use temporary ChromaDB and media directories and mock Gemini API calls.)*
