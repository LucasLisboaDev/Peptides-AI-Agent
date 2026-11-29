import { useEffect, useMemo, useState } from "react";
import { listPeptides } from "../api";
import PeptideTile from "../components/PeptideTile";
import { statusMeta, evidenceMeta } from "../lib/labels";

const STATUS_FILTERS = [
  { value: "all", label: "All statuses" },
  { value: "fda_approved", label: "FDA approved" },
  { value: "compoundable_503a", label: "Compoundable" },
  { value: "gray_zone", label: "Gray zone" },
  { value: "unapproved_prohibited", label: "Unapproved" },
];

const SORTS = [
  { value: "name", label: "Name" },
  { value: "evidence", label: "Strongest evidence" },
];

export default function Explore({ onOpen }) {
  const [all, setAll] = useState(null);
  const [error, setError] = useState("");
  const [query, setQuery] = useState("");
  const [status, setStatus] = useState("all");
  const [sort, setSort] = useState("name");

  useEffect(() => {
    let active = true;
    listPeptides()
      .then((d) => active && setAll(d))
      .catch((e) => active && setError(e.message));
    return () => {
      active = false;
    };
  }, []);

  const shown = useMemo(() => {
    if (!all) return [];
    let out = all.filter((p) => {
      const matchesQuery =
        !query ||
        p.primary_name.toLowerCase().includes(query.toLowerCase()) ||
        (p.aliases || []).some((a) => a.toLowerCase().includes(query.toLowerCase()));
      const matchesStatus = status === "all" || p.regulatory_status === status;
      return matchesQuery && matchesStatus;
    });
    out = [...out].sort((a, b) => {
      if (sort === "evidence") {
        return evidenceMeta(b.evidence_tier).step - evidenceMeta(a.evidence_tier).step;
      }
      return a.primary_name.localeCompare(b.primary_name);
    });
    return out;
  }, [all, query, status, sort]);

  return (
    <section className="explore">
      <div className="explore__head">
        <h1 className="explore__title">Explore peptides</h1>
        <p className="explore__lede">
          Browse every peptide with its regulatory status and how strong the
          evidence really is. Open any one to see the research and the honest
          picture behind the claims.
        </p>
      </div>

      <div className="explore__controls">
        <input
          className="explore__search"
          type="text"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Search by name"
          aria-label="Search peptides"
        />
        <select value={status} onChange={(e) => setStatus(e.target.value)} aria-label="Filter by status">
          {STATUS_FILTERS.map((s) => (
            <option key={s.value} value={s.value}>{s.label}</option>
          ))}
        </select>
        <select value={sort} onChange={(e) => setSort(e.target.value)} aria-label="Sort">
          {SORTS.map((s) => (
            <option key={s.value} value={s.value}>Sort: {s.label}</option>
          ))}
        </select>
      </div>

      {error ? (
        <div className="alert" role="alert"><p className="alert__text">{error}</p></div>
      ) : null}

      {!all && !error ? <p className="explore__loading">Loading peptides…</p> : null}

      {all ? (
        <>
          <p className="explore__count">{shown.length} of {all.length}</p>
          <div className="grid">
            {shown.map((p) => (
              <PeptideTile key={p.slug} peptide={p} onOpen={onOpen} />
            ))}
          </div>
          {shown.length === 0 ? (
            <p className="explore__empty">No peptides match that filter.</p>
          ) : null}
        </>
      ) : null}
    </section>
  );
}
