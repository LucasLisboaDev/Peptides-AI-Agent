import { statusMeta } from "../lib/labels";

export default function StatusPill({ value }) {
  const meta = statusMeta(value);
  return (
    <span className={`pill pill--${meta.tone}`}>
      <span className="pill__dot" aria-hidden="true" />
      {meta.label}
    </span>
  );
}
