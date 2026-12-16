import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { ChatIcon, DocIcon, ExternalLinkIcon, ShieldIcon, StarIcon } from "../components/Icons";

export default function ProductDetailPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [product, setProduct] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let ignore = false;
    async function loadProduct() {
      setLoading(true);
      setError("");
      try {
        const res = await fetch(`/api/products/${id}/`);
        if (!res.ok) {
          throw new Error("Product not found");
        }
        const data = await res.json();
        if (!ignore) setProduct(data);
      } catch (err) {
        if (!ignore) setError(err.message || "Unable to load product");
      } finally {
        if (!ignore) setLoading(false);
      }
    }
    loadProduct();
    return () => {
      ignore = true;
    };
  }, [id]);

  if (loading) {
    return <div className="state-message">Loading product details...</div>;
  }

  if (error || !product) {
    return (
      <div className="detail-page">
        <div className="state-message">
          {error || "Product not found."} <Link to="/search">Back to Product Search</Link>
        </div>
      </div>
    );
  }

  const rounded = Math.round(Number(product.rating) || 0);

  return (
    <div className="detail-page">
      <div className="detail-breadcrumb">
        <Link to="/search" className="back-link">
          &larr; Back to Product Search
        </Link>
      </div>

      <div className="detail-card">
        <div className="detail-image-box">
          <img src={product.image_url} alt={product.name} className="detail-image" />
        </div>

        <div className="detail-info">
          <div className="detail-badges">
            <span className="badge badge-category">{product.category}</span>
            <span className="badge badge-brand">{product.brand}</span>
          </div>

          <h2 className="detail-title">{product.name}</h2>

          <div className="detail-rating-row">
            <div className="stars-group">
              {[1, 2, 3, 4, 5].map((n) => (
                <StarIcon key={n} size={16} filled={n <= rounded} />
              ))}
            </div>
            <span className="rating-value">{product.rating}</span>
            <span className="review-count">({product.review_count} reviews)</span>
          </div>

          <div className="detail-price">${product.price}</div>

          <p className="detail-description">{product.short_description}</p>

          <div className="detail-warranty-box">
            <ShieldIcon size={18} />
            <div>
              <strong>Warranty Coverage:</strong> {product.warranty}
            </div>
          </div>

          <div className="detail-actions">
            <button
              type="button"
              className="btn-primary detail-ask-btn"
              onClick={() =>
                navigate("/assistant", {
                  state: {
                    initialQuestion: `What are the key features and specifications of ${product.name}?`,
                    productId: product.id,
                  },
                })
              }
            >
              <ChatIcon size={17} />
              <span>Ask Assistant About This Product</span>
            </button>

            <a
              href={`${product.pdf_url}#page=1`}
              target="_blank"
              rel="noopener noreferrer"
              className="btn-outline detail-pdf-btn"
            >
              <DocIcon size={17} />
              <span>Open Product Guide (PDF)</span>
              <ExternalLinkIcon size={14} />
            </a>
          </div>
        </div>
      </div>
    </div>
  );
}
