import { useEffect, useState } from "react";
import { getPeptide } from "../api";
import SmartImage from "../components/SmartImage";
import StatusPill from "../components/StatusPill";
import EvidenceMeter from "../components/EvidenceMeter";
import { imageForPeptide, IMAGES } from "../lib/images";
import { evidenceMeta } from "../lib/labels";

export default function PeptideDetail({ slug, onBack, onAsk, onFinder }) {
  const [peptide, setPeptide] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    setPeptide(null);
    setError("");
    getPeptide(slug)
      .then((d) => active && setPeptide(d))
      .catch((e) => active && setError(e.message));
    return () => {
      active = false;
    };
  }, [slug]);

  if (error) {
    return (
      <div className="detail">
        <button className="backlink" onClick={onBack}>← All peptides</button>
        <div className="alert" role="alert"><p className="alert__text">{error}</p></div>
      </div>
    );
  }
  if (!peptide) return <div className="detail"><p className="explore__loading">Loading…</p></div>;

  const img = imageForPeptide(slug);
  const claims = peptide.claims_vs_evidence || [];

  return (
    <div className="detail">
      <button className="backlink" onClick={onBack}>← All peptides</button>

      <header className="dhero">
        <div className="dhero__media">
          <SmartImage image={img} alt="" />
        </div>
        <div className="dhero__text">
          <h1 className="dhero__name">{peptide.primary_name}</h1>
          <p className="dhero__class">{peptide.pharmacological_class}</p>
          <div className="dhero__badges">
            <StatusPill value={peptide.regulatory_status} />
            <EvidenceMeter value={peptide.evidence_tier} />
          </div>
          {peptide.aliases?.length ? (
            <p className="dhero__aliases">Also known as {peptide.aliases.join(", ")}</p>
          ) : null}
        </div>
      </header>

      {peptide.regulatory_note ? (
        <section className="dsec">
          <h2 className="dsec__title">Regulatory status</h2>
          <p className="dsec__body">{peptide.regulatory_note}</p>
          {peptide.wada_status ? <p className="dsec__sub">{peptide.wada_status}</p> : null}
        </section>
      ) : null}

      {claims.length ? (
        <section className="dsec">
          <h2 className="dsec__title">Claims and what the evidence shows</h2>
          <ul className="dclaims">
            {claims.map((c, i) => {
              const t = evidenceMeta(c.evidence_tier);
              return (
                <li key={i} className="dclaim">
                  <span className={`chip chip--step-${t.step}`}>{t.label}</span>
                  <div>
                    <p className="dclaim__text">{c.claim}</p>
                    {c.demonstrated ? <p className="dclaim__shown">{c.demonstrated}</p> : null}
                  </div>
                </li>
              );
            })}
          </ul>
        </section>
      ) : null}

      {peptide.safety_flags?.length ? (
        <section className="dsec">
          <h2 className="dsec__title">Safety notes</h2>
          <ul className="dsafety">
            {peptide.safety_flags.map((s, i) => <li key={i}>{s}</li>)}
          </ul>
        </section>
      ) : null}

      {peptide.sources?.length ? (
        <section className="dsec">
          <h2 className="dsec__title">Sources</h2>
          <ul className="dsources">
            {peptide.sources.map((s, i) => (
              <li key={i}>
                <a href={String(s.url)} target="_blank" rel="noreferrer">{s.title}</a>
              </li>
            ))}
          </ul>
        </section>
      ) : null}

      <section className="dcta" style={{ "--cta-bg": "var(--surface)" }}>
        <div className="dcta__media">
          <SmartImage image={IMAGES.calm} alt="" />
        </div>
        <div className="dcta__text">
          <h2 className="dcta__title">Want to go deeper or get real guidance?</h2>
          <p className="dcta__body">
            Ask the research assistant about {peptide.primary_name}, or find a
            licensed clinician who can evaluate whether anything here fits you.
          </p>
          <div className="dcta__row">
            <button className="btn btn--primary" onClick={() => onAsk(slug)}>
              Ask about {peptide.primary_name}
            </button>
            <button className="btn btn--ghost" onClick={onFinder}>Find a clinician</button>
          </div>
        </div>
      </section>
    </div>
  );
}
