import { useEffect, useState } from "react";
import Header from "./components/Header";
import PeptideSummary from "./components/PeptideSummary";
import Chat from "./components/Chat";
import Composer from "./components/Composer";
import Finder from "./components/Finder";
import { PEPTIDES } from "./config";
import { getPeptide, ask } from "./api";

export default function App() {
  const [tab, setTab] = useState("learn"); // "learn" | "finder"
  const [slug, setSlug] = useState(PEPTIDES[0].slug);
  const [peptide, setPeptide] = useState(null);
  const [peptideError, setPeptideError] = useState("");
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    setPeptide(null);
    setPeptideError("");
    setMessages([]);
    setError("");
    getPeptide(slug)
      .then((data) => active && setPeptide(data))
      .catch((e) => active && setPeptideError(e.message));
    return () => {
      active = false;
    };
  }, [slug]);

  async function handleAsk(question) {
    setError("");
    setMessages((prev) => [...prev, { role: "user", content: question }]);
    setLoading(true);
    try {
      const answer = await ask(question, slug);
      setMessages((prev) => [...prev, { role: "assistant", ...answer }]);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }

  const started = messages.length > 0;
  const peptideName = peptide?.primary_name;

  return (
    <div className="app">
      <div className="column">
        <Header slug={slug} onSlugChange={setSlug} />

        <nav className="tabs" aria-label="Sections">
          <button
            className={`tab${tab === "learn" ? " is-active" : ""}`}
            onClick={() => setTab("learn")}
          >
            Learn
          </button>
          <button
            className={`tab${tab === "finder" ? " is-active" : ""}`}
            onClick={() => setTab("finder")}
          >
            Find a clinician
          </button>
        </nav>

        {tab === "learn" ? (
          <>
            <main className="main">
              {peptideError ? (
                <div className="alert" role="alert">
                  <p className="alert__text">{peptideError}</p>
                </div>
              ) : null}

              {started ? (
                <Chat messages={messages} loading={loading} error={error} />
              ) : (
                <>
                  <PeptideSummary peptide={peptide} onAsk={handleAsk} />
                  {error ? (
                    <div className="alert" role="alert">
                      <p className="alert__text">{error}</p>
                    </div>
                  ) : null}
                </>
              )}
            </main>

            <Composer onAsk={handleAsk} loading={loading} peptideName={peptideName} />
          </>
        ) : (
          <main className="main">
            <Finder />
          </main>
        )}

        <footer className="footer">
          <p>
            Educational information, not medical advice. For anything about your own
            health, talk to a licensed clinician who can evaluate you.
          </p>
        </footer>
      </div>
    </div>
  );
}
