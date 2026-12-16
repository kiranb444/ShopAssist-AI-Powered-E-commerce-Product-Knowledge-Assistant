import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { SearchIcon, StarIcon } from "../components/Icons";

export default function SearchPage() {
  const [searchInput, setSearchInput] = useState("");
  const [submittedSearch, setSubmittedSearch] = useState("");
  const [selectedCategories, setSelectedCategories] = useState([]);
  const [selectedBrands, setSelectedBrands] = useState([]);
  const [selectedPriceRanges, setSelectedPriceRanges] = useState([]);

  const [products, setProducts] = useState([]);
  const [facets, setFacets] = useState({
    categories: [],
    brands: [],
    price_ranges: [],
  });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let ignore = false;

    async function fetchProducts() {
      setLoading(true);
      const params = new URLSearchParams();
      if (submittedSearch) params.set("search", submittedSearch);
      if (selectedCategories.length > 0) params.set("category", selectedCategories.join(","));
      if (selectedBrands.length > 0) params.set("brand", selectedBrands.join(","));
      if (selectedPriceRanges.length > 0) {
        params.set("price_range", selectedPriceRanges.join(","));
      }

      try {
        const res = await fetch(`/api/products/?${params.toString()}`);
        const data = await res.json();
        if (!ignore && res.ok) {
          setProducts(data.results || []);
          setFacets(
            data.facets || { categories: [], brands: [], price_ranges: [] }
          );
        }
      } catch {
        if (!ignore) setProducts([]);
      } finally {
        if (!ignore) setLoading(false);
      }
    }

    fetchProducts();
    return () => {
      ignore = true;
    };
  }, [submittedSearch, selectedCategories, selectedBrands, selectedPriceRanges]);

  function toggleValue(value, setter) {
    setter((prev) =>
      prev.includes(value) ? prev.filter((item) => item !== value) : [...prev, value]
    );
  }

  function handleSearchSubmit(e) {
    e.preventDefault();
    setSubmittedSearch(searchInput.trim());
  }

  function clearFilters() {
    setSearchInput("");
    setSubmittedSearch("");
    setSelectedCategories([]);
    setSelectedBrands([]);
    setSelectedPriceRanges([]);
  }

  const hasFilters =
    submittedSearch ||
    selectedCategories.length > 0 ||
    selectedBrands.length > 0 ||
    selectedPriceRanges.length > 0;

  return (
    <div className="search-page">
      <form className="search-bar-row" onSubmit={handleSearchSubmit}>
        <div className="search-input-wrap">
          <span className="search-input-icon">
            <SearchIcon size={17} />
          </span>
          <input
            type="text"
            className="search-box-input"
            placeholder="Search products (e.g. smart watch, headphones, laptop)..."
            value={searchInput}
            onChange={(e) => setSearchInput(e.target.value)}
          />
        </div>
        <button type="submit" className="btn-primary search-submit-btn">
          Search
        </button>
      </form>

      <div className="search-layout">
        <aside className="filters-panel">
          <div className="filters-header">
            <h2>Filters</h2>
            {hasFilters && (
              <button type="button" className="reset-filters-btn" onClick={clearFilters}>
                Reset
              </button>
            )}
          </div>

          <div className="filter-group">
            <h3>Category</h3>
            {facets.categories.map((item) => (
              <label key={item.value} className="filter-checkbox">
                <input
                  type="checkbox"
                  checked={selectedCategories.includes(item.value)}
                  onChange={() => toggleValue(item.value, setSelectedCategories)}
                />
                <span>
                  {item.value} ({item.count})
                </span>
              </label>
            ))}
          </div>

          <div className="filter-group">
            <h3>Brand</h3>
            {facets.brands.map((item) => (
              <label key={item.value} className="filter-checkbox">
                <input
                  type="checkbox"
                  checked={selectedBrands.includes(item.value)}
                  onChange={() => toggleValue(item.value, setSelectedBrands)}
                />
                <span>
                  {item.value} ({item.count})
                </span>
              </label>
            ))}
          </div>

          <div className="filter-group">
            <h3>Price Range</h3>
            {facets.price_ranges.map((item) => (
              <label key={item.value} className="filter-checkbox">
                <input
                  type="checkbox"
                  checked={selectedPriceRanges.includes(item.value)}
                  onChange={() => toggleValue(item.value, setSelectedPriceRanges)}
                />
                <span>
                  {item.label} ({item.count})
                </span>
              </label>
            ))}
          </div>
        </aside>

        <section className="results-section">
          <div className="results-header">
            <h2>
              {hasFilters ? "Search Results" : "All Products"}
              {!loading &&
                ` (${products.length} ${products.length === 1 ? "product" : "products"})`}
            </h2>
          </div>

          {loading ? (
            <div className="state-message">Loading products...</div>
          ) : products.length === 0 ? (
            <div className="state-message">
              No products match your search or filters.{" "}
              <button type="button" className="link-btn" onClick={clearFilters}>
                Clear all filters
              </button>
            </div>
          ) : (
            <div className="product-grid">
              {products.map((product) => (
                <article key={product.id} className="product-card">
                  <div className="product-card-img-wrap">
                    <img
                      src={product.image_url}
                      alt={product.name}
                      className="product-card-img"
                    />
                  </div>
                  <div className="product-card-body">
                    <h3 className="product-card-title">{product.name}</h3>
                    <div className="product-card-price">${product.price}</div>
                    <div className="product-card-rating">
                      <StarIcon size={14} filled />
                      <span>
                        {product.rating} ({product.review_count} reviews)
                      </span>
                    </div>
                  </div>
                  <Link to={`/products/${product.id}`} className="btn-primary card-details-btn">
                    View Details
                  </Link>
                </article>
              ))}
            </div>
          )}
        </section>
      </div>
    </div>
  );
}
