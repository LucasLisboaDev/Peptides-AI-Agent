# Peptide Research Assistant — frontend

React + Vite single-page app for the peptide research assistant. It talks to the
FastAPI backend in the repo root.

## Run it locally

Start the backend first (from the repo root), then:

```bash
cd frontend
npm install
cp .env.example .env        # points at http://localhost:8000 by default
npm run dev
```

Open the URL Vite prints (usually http://localhost:5173).

## What it does

- Asks the backend's `/ask` endpoint a grounded question about a peptide and
  renders the answer with inline citations.
- Shows the regulatory status and an evidence-strength meter from the peptide's
  catalog record (`/peptides/{slug}`).

## Configuration

`VITE_API_BASE_URL` sets the backend URL. In production (Vercel), set it to the
deployed Railway API URL.

## Build

```bash
npm run build      # outputs to dist/
npm run preview    # serve the production build locally
```
