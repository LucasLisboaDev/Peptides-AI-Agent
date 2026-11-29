import { API_BASE_URL } from "./config";

async function request(path, options) {
  let res;
  try {
    res = await fetch(`${API_BASE_URL}${path}`, options);
  } catch {
    // Network-level failure: the API is not reachable at all.
    throw new Error(
      `Can't reach the research API at ${API_BASE_URL}. Make sure it's running.`
    );
  }
  if (!res.ok) {
    let detail = `Request failed (${res.status}).`;
    try {
      const body = await res.json();
      if (body?.detail) detail = body.detail;
    } catch {
      // response had no JSON body; keep the status-based message
    }
    throw new Error(detail);
  }
  return res.json();
}

export function getPeptide(slug) {
  return request(`/peptides/${encodeURIComponent(slug)}`, { method: "GET" });
}

export function ask(question, peptideSlug) {
  return request(`/ask`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question, peptide_slug: peptideSlug }),
  });
}

export function searchProviders({ specialty, state, city, postalCode, limit = 20 }) {
  return request(`/providers/search`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      specialty,
      state,
      city: city || null,
      postal_code: postalCode || null,
      limit,
    }),
  });
}

export function listPeptides() {
  return request(`/peptides`, { method: "GET" });
}
