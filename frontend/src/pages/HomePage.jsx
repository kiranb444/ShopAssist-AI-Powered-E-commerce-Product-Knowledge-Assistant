import { useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  CartIcon,
  ChatIcon,
  SendIcon,
  ShieldIcon,
  TagIcon,
} from "../components/Icons";

export default function HomePage() {
  const [question, setQuestion] = useState("");
  const navigate = useNavigate();

  function handleSubmit(e) {
    e.preventDefault();
    const trimmed = question.trim();
    if (!trimmed) {
      navigate("/assistant");
      return;
    }
    navigate("/assistant", { state: { initialQuestion: trimmed } });
  }

  return (
    <div className="home-page">
      <div className="home-hero">
        <div className="hero-cart-icon">
          <CartIcon size={54} />
        </div>
        <h2 className="hero-title">
          E-commerce Product
          <br />
          Knowledge Assistant
        </h2>
        <p className="hero-subtitle">
          Ask anything about our products – features, specifications, compatibility, and more!
        </p>

        <form className="hero-search-form" onSubmit={handleSubmit}>
          <span className="hero-input-icon">
            <ChatIcon size={18} />
          </span>
          <input
            type="text"
            className="hero-input"
            placeholder='Try asking: "What are the features of the laptop?"'
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
          />
          <button type="submit" className="hero-send-btn" aria-label="Ask assistant">
            <SendIcon size={16} />
          </button>
        </form>

        <div className="feature-cards-grid">
          <button
            type="button"
            className="feature-card"
            onClick={() => navigate("/assistant")}
          >
            <span className="feature-icon">
              <ChatIcon size={20} />
            </span>
            <span className="feature-label">Ask the Assistant</span>
          </button>

          <button
            type="button"
            className="feature-card"
            onClick={() => navigate("/about")}
          >
            <span className="feature-icon">
              <ShieldIcon size={20} />
            </span>
            <span className="feature-label">Trusted Information</span>
          </button>

          <button
            type="button"
            className="feature-card"
            onClick={() => navigate("/search")}
          >
            <span className="feature-icon">
              <TagIcon size={20} />
            </span>
            <span className="feature-label">Explore Products</span>
          </button>
        </div>

        <div className="promo-banner">
          <div className="promo-text">
            <h3>
              Smarter Support.
              <br />
              Better Shopping.
            </h3>
          </div>
          <div className="promo-visuals" aria-hidden="true">
            <img src="/media/images/aerobook-ultra-15-laptop.svg" alt="" className="promo-img" />
            <img src="/media/images/soundwave-pro-anc-headphones.svg" alt="" className="promo-img" />
            <img src="/media/images/novaphone-x5-smartphone.svg" alt="" className="promo-img" />
          </div>
        </div>
      </div>
    </div>
  );
}
