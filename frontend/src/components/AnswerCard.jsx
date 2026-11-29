import StatusPill from "./StatusPill";
import EvidenceMeter from "./EvidenceMeter";

// Turn "[1]" markers in the answer text into small superscript links that jump
// to the matching source. Everything else renders as plain paragraphs.
function renderAnswer(text, citations) {
  const byNumber = new Map((citations || []).map((c) => [c.number, c]));
  const paragraphs = String(text || "")
    .split(/\n{2,}/)
    .map((p) => p.trim())
    .filter(Boolean);

  return paragraphs.map((para, pi) => {
    const parts = para.split(/(\[\d+\])/g);
    return (
      <p key={pi} className="answer__para">
        {parts.map((part, i) => {
          const m = part.match(/^\[(\d+)\]$/);
          if (m) {
            const n = Number(m[1]);
            const cite = byNumber.get(n);
            if (cite?.url) {
              return (
                <sup key={i} className="cite-ref">
                  <a href={cite.url} target="_blank" rel="noreferrer">
                    {n}
                  </a>
                </sup>
              );
            }
            return (
              <sup key={i} className="cite-ref">
                {n}
              </sup>
            );
          }
          return <span key={i}>{part}</span>;
        })}
      </p>
    );
  });
}

export default function AnswerCard({ entry }) {
  const { answer, citations = [], regulatory_status, evidence_tier, disclaimer } =
    entry;

  return (
    <article className="answer">
      <div className="answer__badges">
        {regulatory_status ? <StatusPill value={regulatory_status} /> : null}
        {evidence_tier ? <EvidenceMeter value={evidence_tier} caption={false} /> : null}
      </div>

      <div className="answer__body">{renderAnswer(answer, citations)}</div>

      {citations.length ? (
        <div className="sources">
          <h4 className="sources__title">Sources</h4>
          <ol className="sources__list">
            {citations.map((c) => (
              <li key={c.number} className="source">
                <a href={c.url} target="_blank" rel="noreferrer" className="source__link">
                  {c.title}
                </a>
                <span className="source__kind">{c.source_type}</span>
              </li>
            ))}
          </ol>
        </div>
      ) : null}

      {disclaimer ? <p className="answer__disclaimer">{disclaimer}</p> : null}
    </article>
  );
}
