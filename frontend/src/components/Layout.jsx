import { NavLink, useLocation } from "react-router-dom";
import {
  CartIcon,
  ChatIcon,
  HomeIcon,
  InfoIcon,
  SearchIcon,
} from "./Icons";

function getPageHeader(pathname) {
  if (pathname === "/assistant") {
    return { title: "Product Assistant", icon: <ChatIcon size={20} /> };
  }
  if (pathname === "/search") {
    return { title: "Search Products", icon: <SearchIcon size={20} /> };
  }
  if (pathname.startsWith("/products/")) {
    return { title: "Product Details", icon: <CartIcon size={20} /> };
  }
  if (pathname === "/about") {
    return { title: "About ShopAssist", icon: <InfoIcon size={20} /> };
  }
  return null;
}

export default function Layout({ children }) {
  const location = useLocation();
  const headerInfo = getPageHeader(location.pathname);

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="sidebar-brand">
          <span className="brand-icon-box">
            <CartIcon size={20} />
          </span>
          <span className="brand-name">ShopAssist</span>
        </div>

        <nav className="sidebar-nav">
          <NavLink
            to="/"
            end
            className={({ isActive }) => `nav-item ${isActive ? "active" : ""}`}
          >
            <HomeIcon size={18} />
            <span>Home</span>
          </NavLink>
          <NavLink
            to="/assistant"
            className={({ isActive }) => `nav-item ${isActive ? "active" : ""}`}
          >
            <ChatIcon size={18} />
            <span>Product Assistant</span>
          </NavLink>
          <NavLink
            to="/search"
            className={({ isActive }) => `nav-item ${isActive ? "active" : ""}`}
          >
            <SearchIcon size={18} />
            <span>Product Search</span>
          </NavLink>
          <NavLink
            to="/about"
            className={({ isActive }) => `nav-item ${isActive ? "active" : ""}`}
          >
            <InfoIcon size={18} />
            <span>About</span>
          </NavLink>
        </nav>
      </aside>

      <div className="main-panel">
        <header className={`topbar ${headerInfo ? "topbar-bordered" : "topbar-minimal"}`}>
          <div className="topbar-left">
            {headerInfo && (
              <div className="topbar-title-group">
                <span className="topbar-icon">{headerInfo.icon}</span>
                <h1 className="topbar-title">{headerInfo.title}</h1>
              </div>
            )}
          </div>
        </header>

        <main className="page-content">{children}</main>
      </div>
    </div>
  );
}
