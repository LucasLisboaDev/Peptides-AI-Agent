import { evidenceMeta, EVIDENCE_MAX } from "../lib/labels";

// The signature element. Evidence strength is the thing this product is really
// about, so it gets a graded instrument rather than a word: color encodes the
// kind of evidence, the number of filled segments encodes its strength.
export default function EvidenceMeter({ value, caption = true }) {
  const meta = evidenceMeta(value);
  const segments = Array.from({ length: EVIDENCE_MAX }, (_, i) => i < meta.step);
  const label = `Evidence strength ${meta.step} of ${EVIDENCE_MAX}: ${meta.label}`;

  return (
    <div className="meter" data-step={meta.step}>
      <div className="meter__bar" role="img" aria-label={label}>
        {segments.map((on, i) => (
          <span key={i} className={`meter__seg${on ? " is-on" : ""}`} />
        ))}
      </div>
      <div className="meter__text">
        <span className="meter__label">{meta.label}</span>
        {meta.note ? <span className="meter__note">{meta.note}</span> : null}
      </div>
      {caption ? <span className="meter__caption">Strength of evidence</span> : null}
    </div>
  );
}
