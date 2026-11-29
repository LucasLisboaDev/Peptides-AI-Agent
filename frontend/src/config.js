// Where the FastAPI backend lives. Defaults to local dev; set VITE_API_BASE_URL
// in a .env file (or on Vercel) to point at the deployed API on Railway.
export const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL || "http://localhost:8000"
).replace(/\/$/, "");

// The peptides the catalog currently serves. Each needs a catalog record in
// data/peptides/<slug>.json and ingested research in Qdrant.
export const PEPTIDES = [
  { slug: "bpc-157", name: "BPC-157" },
  { slug: "tb-500", name: "TB-500" },
  { slug: "cjc-1295", name: "CJC-1295" },
  { slug: "ipamorelin", name: "Ipamorelin" },
];
