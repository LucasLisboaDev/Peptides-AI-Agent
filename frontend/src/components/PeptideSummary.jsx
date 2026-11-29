import StatusPill from "./StatusPill";
import EvidenceMeter from "./EvidenceMeter";
import { evidenceMeta } from "../lib/labels";

const SAMPLE_QUESTIONS = [
  "What does the research actually show about tendon and ligament healing?",
  "What is its regulatory status, and is it approved for people?",
  "What are the main safety concerns?",
];

export default function PeptideSummary({ peptide, onAsk }) {
  if (!peptide) return null;
  const claims = (peptide.claims_vs_evidence || []).slice(0, 3);

  return (
    <section className="summary" aria-label={`About ${peptide.primary_name}`}>
      <div className="summary__head">
        <div>
          <h2 className="summary__name">{peptide.primary_name}</h2>
          {peptide.pharmacological_class ? (
            <p className="summary__class">{peptide.pharmacological_class}</p>
          ) : null}
        </div>
        <StatusPill value={peptide.regulatory_status} />
      </div>

      <div className="summary__grade">
        <EvidenceMeter value={peptide.evidence_tier} />
      </div>

      {peptide.regulatory_note ? (
        <p className="summary__note">{peptide.regulatory_note}</p>
      ) : null}

      {claims.length ? (
        <div className="claims">
          <h3 className="claims__title">What people claim, and what is shown</h3>
          <ul className="claims__list">
            {claims.map((c, i) => {
              const tier = evidenceMeta(c.evidence_tier);
              return (
                <li key={i} className="claim">
                  <span className={`chip chip--step-${tier.step}`}>{tier.label}</span>
                  <div className="claim__body">
                    <p className="claim__text">{c.claim}</p>
                    {c.demonstrated ? (
                      <p className="claim__shown">{c.demonstrated}</p>
                    ) : null}
                  </div>
                </li>
              );
            })}
          </ul>
        </div>
      ) : null}

      <div className="starters">
        <h3 className="starters__title">Ask about {peptide.primary_name}</h3>
        <div className="starters__row">
          {SAMPLE_QUESTIONS.map((q) => (
            <button
              key={q}
              type="button"
              className="starter"
              onClick={() => onAsk(q)}
            >
              {q}
            </button>
          ))}
        </div>
      </div>
    </section>
  );
}
