import { useEffect, useRef, useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import {
  CartIcon,
  DocIcon,
  ExternalLinkIcon,
  SendIcon,
  StarIcon,
  UserIcon,
} from "../components/Icons";

const STORAGE_KEY = "shopassist_chat_messages";

function renderInlineBold(text) {
  const parts = text.split(/(\*\*[^*]+\*\*)/g);
  return parts.map((part, idx) => {
    if (part.startsWith("**") && part.endsWith("**")) {
      return <strong key={idx}>{part.slice(2, -2)}</strong>;
    }
    return <span key={idx}>{part}</span>;
  });
}

function FormattedAnswer({ text }) {
  const lines = (text || "").split("\n");
  const blocks = [];
  let bullets = [];

  lines.forEach((rawLine, index) => {
    const line = rawLine.trim();
    if (line.startsWith("* ") || line.startsWith("- ")) {
      bullets.push(line.slice(2).trim());
    } else {
      if (bullets.length > 0) {
        blocks.push({ type: "list", items: bullets, key: `list-${index}` });
        bullets = [];
      }
      if (line) {
        blocks.push({ type: "para", text: line, key: `para-${index}` });
      }
    }
  });
  if (bullets.length > 0) {
    blocks.push({ type: "list", items: bullets, key: "list-end" });
  }

  return (
    <div className="answer-body">
      {blocks.map((block) =>
        block.type === "list" ? (
          <ul key={block.key} className="answer-list">
            {block.items.map((item, i) => (
              <li key={i}>{renderInlineBold(item)}</li>
            ))}
          </ul>
        ) : (
          <p key={block.key}>{renderInlineBold(block.text)}</p>
        )
      )}
    </div>
  );
}

function StarRatingRow({ rating, reviewCount }) {
  const rounded = Math.round(Number(rating) || 0);
  return (
    <div className="inline-rating">
      <div className="stars-group">
        {[1, 2, 3, 4, 5].map((n) => (
          <StarIcon key={n} size={14} filled={n <= rounded} />
        ))}
      </div>
      <span className="rating-value">{rating}</span>
      <span className="review-count">({reviewCount} reviews)</span>
    </div>
  );
}

export default function AssistantPage() {
  const location = useLocation();
  const navigate = useNavigate();

  const [messages, setMessages] = useState(() => {
    try {
      const saved = sessionStorage.getItem(STORAGE_KEY);
      return saved ? JSON.parse(saved) : [];
    } catch {
      return [];
    }
  });
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);

  const bottomRef = useRef(null);
  const handledNavRef = useRef(false);

  useEffect(() => {
    try {
      sessionStorage.setItem(STORAGE_KEY, JSON.stringify(messages));
    } catch {
      // Ignore storage quota errors
    }
  }, [messages]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  async function sendQuestion(text, explicitProductId = null) {
    const trimmed = text.trim();
    if (!trimmed || loading) return;

    const userMsg = {
      id: `${Date.now()}-user`,
      role: "user",
      text: trimmed,
    };
    setMessages((prev) => [...prev, userMsg]);
    setLoading(true);

    try {
      const payload = { message: trimmed };
      if (explicitProductId !== null && explicitProductId !== undefined) {
        payload.product_id = explicitProductId;
      }

      const res = await fetch("/api/chat/", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });

      const data = await res.json();
      if (!res.ok) {
        setMessages((prev) => [
          ...prev,
          {
            id: `${Date.now()}-err`,
            role: "assistant",
            text: data.error || "Sorry, something went wrong. Please try again.",
            product: null,
            sources: [],
          },
        ]);
        return;
      }

      setMessages((prev) => [
        ...prev,
        {
          id: `${Date.now()}-bot`,
          role: "assistant",
          text: data.answer,
          product: data.product,
          sources: data.sources || [],
        },
      ]);
    } catch {
      setMessages((prev) => [
        ...prev,
        {
          id: `${Date.now()}-neterr`,
          role: "assistant",
          text: "Could not reach the ShopAssist server. Make sure the backend is running.",
          product: null,
          sources: [],
        },
      ]);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    const state = location.state;
    if (state?.initialQuestion && !handledNavRef.current) {
      handledNavRef.current = true;
      const q = state.initialQuestion;
      const pid = state.productId ?? null;
      navigate(location.pathname, { replace: true, state: null });
      sendQuestion(q, pid);
    }
  }, [location.state, location.pathname, navigate]);

  function handleSubmit(e) {
    e.preventDefault();
    if (!input.trim() || loading) return;
    const text = input;
    setInput("");
    sendQuestion(text);
  }

  async function handleClearChat() {
    setMessages([]);
    sessionStorage.removeItem(STORAGE_KEY);
    try {
      await fetch("/api/chat/", { method: "DELETE" });
    } catch {
      // Ignore network errors while clearing session
    }
  }

  const quickPrompts = [
    "What are the features of the wireless headphones?",
    "Is it water resistant?",
    "What is the warranty of BrandX Smart Watch Pro?",
    "Tell me about the AeroBook Ultra 15 Laptop",
  ];

  return (
    <div className="assistant-page">
      <div className="chat-toolbar">
        <span className="chat-hint">
          Ask about features, specs, compatibility, price, or warranty — answers are grounded in product PDFs.
        </span>
        {messages.length > 0 && (
          <button type="button" className="clear-chat-btn" onClick={handleClearChat}>
            Clear Chat
          </button>
        )}
      </div>

      <div className="chat-messages">
        {messages.length === 0 && (
          <div className="chat-empty-state">
            <div className="empty-bot-badge">
              <CartIcon size={28} />
            </div>
            <h3>How can I help you today?</h3>
            <p>
              Try asking about a product by name or ask follow-up questions using &ldquo;it&rdquo;.
            </p>
            <div className="quick-prompts">
              {quickPrompts.map((q) => (
                <button
                  key={q}
                  type="button"
                  className="quick-prompt-chip"
                  onClick={() => sendQuestion(q)}
                >
                  {q}
                </button>
              ))}
            </div>
          </div>
        )}

        {messages.map((msg) =>
          msg.role === "user" ? (
            <div key={msg.id} className="msg-row msg-row-user">
              <div className="bubble bubble-user">{msg.text}</div>
              <div className="avatar avatar-user" aria-hidden="true">
                <UserIcon size={16} />
              </div>
            </div>
          ) : (
            <div key={msg.id} className="msg-row msg-row-bot">
              <div className="avatar avatar-bot" aria-hidden="true">
                <CartIcon size={18} />
              </div>
              <div className="bubble bubble-bot">
                <FormattedAnswer text={msg.text} />

                {msg.sources && msg.sources.length > 0 && (
                  <div className="sources-box">
                    <div className="sources-header">
                      <DocIcon size={15} />
                      <span>Source Documents</span>
                    </div>
                    <div className="sources-list">
                      {msg.sources.map((src, idx) =>
                        src.source_type === "catalog" || !src.page ? (
                          <Link
                            key={`catalog-${src.link}-${idx}`}
                            to={src.link}
                            className="source-link"
                          >
                            <DocIcon size={13} />
                            <span>{src.file || "Product catalog"}</span>
                            <ExternalLinkIcon size={12} />
                          </Link>
                        ) : (
                          <a
                            key={`${src.file}-${src.page}-${idx}`}
                            href={src.link}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="source-link"
                          >
                            <DocIcon size={13} />
                            <span>
                              {src.file} (Page {src.page})
                            </span>
                            <ExternalLinkIcon size={12} />
                          </a>
                        )
                      )}
                    </div>
                  </div>
                )}

                {msg.product && (
                  <div className="inline-product-card">
                    <img
                      src={msg.product.image_url}
                      alt={msg.product.name}
                      className="inline-product-img"
                    />
                    <div className="inline-product-info">
                      <div className="inline-product-name">{msg.product.name}</div>
                      <div className="inline-product-price">${msg.product.price}</div>
                      <StarRatingRow
                        rating={msg.product.rating}
                        reviewCount={msg.product.review_count}
                      />
                    </div>
                    <Link
                      to={`/products/${msg.product.id}`}
                      className="btn-primary inline-view-btn"
                    >
                      View Product
                    </Link>
                  </div>
                )}
              </div>
            </div>
          )
        )}

        {loading && (
          <div className="msg-row msg-row-bot">
            <div className="avatar avatar-bot" aria-hidden="true">
              <CartIcon size={18} />
            </div>
            <div className="bubble bubble-bot typing-bubble">
              Searching product documents and generating answer...
            </div>
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      <form className="chat-input-bar" onSubmit={handleSubmit}>
        <input
          type="text"
          className="chat-input"
          placeholder="Ask a question about our products..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
          disabled={loading}
        />
        <button
          type="submit"
          className="chat-send-btn"
          disabled={loading || !input.trim()}
          aria-label="Send question"
        >
          <SendIcon size={17} />
        </button>
      </form>
    </div>
  );
}
