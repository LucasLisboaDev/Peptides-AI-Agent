import { useEffect, useState } from "react";
import PeptideSummary from "../components/PeptideSummary";
import Chat from "../components/Chat";
import Composer from "../components/Composer";
import { listPeptides, getPeptide, ask } from "../api";

export default function LearnChat({ slug, onSlug }) {
  const [options, setOptions] = useState([]);
  const [peptide, setPeptide] = useState(null);
  const [peptideError, setPeptideError] = useState("");
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    listPeptides().then(setOptions).catch(() => setOptions([]));
  }, []);

  useEffect(() => {
    let active = true;
    setPeptide(null);
    setPeptideError("");
    setMessages([]);
    setError("");
    getPeptide(slug)
      .then((d) => active && setPeptide(d))
      .catch((e) => active && setPeptideError(e.message));
    return () => { active = false; };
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

  return (
    <div className="learn">
      <div className="learn__bar">
        <label className="picker">
          <span className="picker__label">Peptide</span>
          <select value={slug} onChange={(e) => onSlug(e.target.value)} className="picker__select">
            {options.map((p) => (
              <option key={p.slug} value={p.slug}>{p.primary_name}</option>
            ))}
          </select>
        </label>
      </div>

      <main className="main">
        {peptideError ? (
          <div className="alert" role="alert"><p className="alert__text">{peptideError}</p></div>
        ) : null}
        {started ? (
          <Chat messages={messages} loading={loading} error={error} />
        ) : (
          <>
            <PeptideSummary peptide={peptide} onAsk={handleAsk} />
            {error ? <div className="alert" role="alert"><p className="alert__text">{error}</p></div> : null}
          </>
        )}
      </main>

      <Composer onAsk={handleAsk} loading={loading} peptideName={peptide?.primary_name} />
    </div>
  );
}
