export default function AboutPage() {
  return (
    <div className="about-page">
      <div className="about-card">
        <h2>About ShopAssist</h2>
        <p className="about-lead">
          ShopAssist is an E-commerce Product Knowledge Assistant built using{" "}
          <strong>Retrieval-Augmented Generation (RAG)</strong> so every customer answer is
          grounded in verified product manuals and catalog data.
        </p>

        <div className="about-section">
          <h3>How the RAG Pipeline Works</h3>
          <ol className="about-steps">
            <li>
              <strong>PDF Ingestion:</strong> Each product&rsquo;s multi-page PDF guide is parsed
              page-by-page with <code>pypdf</code>, split by section, and chunked into ~100–150 word
              overlapping passages stored in persistent <strong>ChromaDB</strong> with cosine
              distance and local embeddings.
            </li>
            <li>
              <strong>Product Context Resolution:</strong> Questions identify the target product by
              name, brand, or keyword, and remember the last product in your conversation so
              follow-ups like <em>&ldquo;Is it water resistant?&rdquo;</em> work naturally.
            </li>
            <li>
              <strong>Threshold Filtering:</strong> Only the top 4 chunks that pass the cosine
              distance threshold are accepted. Unrelated questions with no passing chunks never call
              the LLM and immediately return <em>&ldquo;I couldn&rsquo;t find that in the product documents&rdquo;</em>.
            </li>
            <li>
              <strong>Grounded Answer Generation:</strong> Gemini receives only the user&rsquo;s
              question, the passing excerpts, and that product&rsquo;s SQLite fields (price,
              rating, warranty), along with strict instructions to answer solely from those sources.
            </li>
          </ol>
        </div>

        <div className="about-stack-grid">
          <div className="stack-item">
            <h4>Backend</h4>
            <p>Python, Django, Django REST Framework, SQLite, ReportLab, pypdf</p>
          </div>
          <div className="stack-item">
            <h4>Vector Store &amp; Embeddings</h4>
            <p>ChromaDB (persistent cosine index, local default ONNX embedding model)</p>
          </div>
          <div className="stack-item">
            <h4>LLM Generation</h4>
            <p>Google Gemini via official <code>google-genai</code> SDK</p>
          </div>
          <div className="stack-item">
            <h4>Frontend</h4>
            <p>React (Vite), React Router, plain CSS with Vite proxy to Django</p>
          </div>
        </div>
      </div>
    </div>
  );
}
