import { useState } from "react";

const links = ["Dashboard", "Documents", "Reports", "Analytics"];

function Navbar() {
  const [active, setActive] = useState("Dashboard");

  return (
    <nav className="navbar">
      <div className="navbar-brand">
        <div className="brand-icon">⚡</div>
        <span>ResearchAI</span>
      </div>

      <div className="nav-links">
        {links.map(l => (
          <button
            key={l}
            className={`nav-link${active === l ? " active" : ""}`}
            onClick={() => setActive(l)}
          >
            {l}
          </button>
        ))}
      </div>

      <div className="nav-badge">Gemini Live</div>
    </nav>
  );
}

export default Navbar;