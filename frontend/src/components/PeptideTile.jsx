import SmartImage from "./SmartImage";
import StatusPill from "./StatusPill";
import { imageForPeptide } from "../lib/images";
import { evidenceMeta } from "../lib/labels";

export default function PeptideTile({ peptide, onOpen }) {
  const img = imageForPeptide(peptide.slug);
  const ev = evidenceMeta(peptide.evidence_tier);
  return (
    <button className="tile" onClick={() => onOpen(peptide.slug)}>
      <div className="tile__media">
        <SmartImage image={img} alt="" rounded={false} />
        <span className="tile__status">
          <StatusPill value={peptide.regulatory_status} />
        </span>
      </div>
      <div className="tile__body">
        <h3 className="tile__name">{peptide.primary_name}</h3>
        <p className="tile__class">{peptide.pharmacological_class}</p>
        <div className="tile__ev">
          <span className={`dotrow dotrow--${ev.step}`} aria-hidden="true">
            {Array.from({ length: 5 }, (_, i) => (
              <span key={i} className={`dotrow__d${i < ev.step ? " on" : ""}`} />
            ))}
          </span>
          <span className="tile__evlabel">{ev.label}</span>
        </div>
      </div>
    </button>
  );
}
