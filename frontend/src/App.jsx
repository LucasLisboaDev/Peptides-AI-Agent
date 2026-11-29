import { useEffect, useState } from "react";
import Nav from "./components/Nav";
import Landing from "./views/Landing";
import Explore from "./views/Explore";
import PeptideDetail from "./views/PeptideDetail";
import LearnChat from "./views/LearnChat";
import Finder from "./components/Finder";
import { PEPTIDES } from "./config";

// Lightweight hash router: no extra dependency. Routes look like
// #/, #/explore, #/peptide/bpc-157, #/learn/bpc-157, #/finder.
function parseHash() {
  const raw = window.location.hash.replace(/^#\/?/, "");
  const [view, arg] = raw.split("/");
  if (!view) return { view: "home" };
  if (view === "peptide") return { view: "detail", slug: arg };
  if (view === "learn") return { view: "learn", slug: arg || PEPTIDES[0].slug };
  if (["explore", "finder"].includes(view)) return { view };
  return { view: "home" };
}

export default function App() {
  const [route, setRoute] = useState(parseHash());

  useEffect(() => {
    const onHash = () => {
      setRoute(parseHash());
      window.scrollTo({ top: 0, behavior: "instant" });
    };
    window.addEventListener("hashchange", onHash);
    return () => window.removeEventListener("hashchange", onHash);
  }, []);

  function go(view, arg) {
    const path =
      view === "home" ? "#/" :
      view === "detail" ? `#/peptide/${arg}` :
      view === "learn" ? `#/learn/${arg || PEPTIDES[0].slug}` :
      `#/${view}`;
    window.location.hash = path;
  }

  const { view, slug } = route;

  return (
    <div className="app">
      <div className="shell">
        <Nav view={view} onNavigate={(v) => go(v)} />

        {view === "home" ? (
          <Landing onExplore={() => go("explore")} onFinder={() => go("finder")} />
        ) : null}

        {view === "explore" ? (
          <Explore onOpen={(s) => go("detail", s)} />
        ) : null}

        {view === "detail" ? (
          <PeptideDetail
            slug={slug}
            onBack={() => go("explore")}
            onAsk={(s) => go("learn", s)}
            onFinder={() => go("finder")}
          />
        ) : null}

        {view === "learn" ? (
          <LearnChat slug={slug} onSlug={(s) => go("learn", s)} />
        ) : null}

        {view === "finder" ? (
          <main className="main"><Finder /></main>
        ) : null}

        <footer className="footer">
          <p>
            Educational information, not medical advice. For anything about your own
            health, talk to a licensed clinician who can evaluate you. Photography
            via Unsplash.
          </p>
        </footer>
      </div>
    </div>
  );
}
