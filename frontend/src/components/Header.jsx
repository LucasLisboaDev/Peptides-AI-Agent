import { PEPTIDES } from "../config";

export default function Header({ slug, onSlugChange }) {
  return (
    <header className="masthead">
      <div className="masthead__brand">
        <h1 className="wordmark">Peptide Research</h1>
        <p className="tagline">
          Evidence-graded answers, pulled from the research and cited. Not medical advice.
        </p>
      </div>

      <label className="picker">
        <span className="picker__label">Peptide</span>
        <select
          className="picker__select"
          value={slug}
          onChange={(e) => onSlugChange(e.target.value)}
        >
          {PEPTIDES.map((p) => (
            <option key={p.slug} value={p.slug}>
              {p.name}
            </option>
          ))}
        </select>
      </label>
    </header>
  );
}
