const LINKS = [
  { view: "home", label: "Home" },
  { view: "explore", label: "Explore" },
  { view: "learn", label: "Research chat" },
  { view: "finder", label: "Find a clinician" },
];

export default function Nav({ view, onNavigate }) {
  const active = view === "detail" ? "explore" : view;
  return (
    <header className="nav">
      <button className="nav__brand" onClick={() => onNavigate("home")}>
        <span className="nav__mark" aria-hidden="true" />
        Peptide Research
      </button>
      <nav className="nav__links" aria-label="Main">
        {LINKS.map((l) => (
          <button
            key={l.view}
            className={`nav__link${active === l.view ? " is-active" : ""}`}
            onClick={() => onNavigate(l.view)}
          >
            {l.label}
          </button>
        ))}
      </nav>
    </header>
  );
}
