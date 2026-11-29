// Imagery manifest. Every image is a free-to-use Unsplash photo (Unsplash
// License: free for commercial and personal use, no permission needed).
//
// IMPORTANT: these URLs load in the browser but could not be previewed during
// the build. Open the Explore page and confirm each one looks right; to swap
// any photo, change its URL here in one place. Each entry has a `tone` that
// drives a gradient fallback, so a missing photo still looks intentional.
//
// Photo sizing params keep payloads light: w (width), q (quality), auto=format.
const U = (id, w = 1200) =>
  `https://images.unsplash.com/${id}?w=${w}&q=70&auto=format&fit=crop`;

export const IMAGES = {
  hero: { src: U("photo-1552674605-db6ffd4facb5", 1600), tone: "accent", credit: "Unsplash" },
  strength: { src: U("photo-1534438327276-14e5300c3a48", 1000), tone: "accent", credit: "Unsplash" },
  running: { src: U("photo-1486218119243-13883505764c", 1000), tone: "blue", credit: "Unsplash" },
  recovery: { src: U("photo-1544367567-0f2fcb009e0b", 1000), tone: "teal", credit: "Unsplash" },
  mobility: { src: U("photo-1518611012118-696072aa579a", 1000), tone: "amber", credit: "Unsplash" },
  calm: { src: U("photo-1506126613408-eca07ce68773", 1000), tone: "blue", credit: "Unsplash" },
  clinic: { src: U("photo-1576091160550-2173dba999ef", 1000), tone: "teal", credit: "Unsplash" },
};

// Which image themes a peptide, chosen by what it is researched for. This is
// mood only; it never implies the peptide produces a given body or outcome.
const PEPTIDE_IMAGE = {
  "bpc-157": "recovery",
  "tb-500": "mobility",
  "cjc-1295": "strength",
  "ipamorelin": "running",
};

export function imageForPeptide(slug) {
  return IMAGES[PEPTIDE_IMAGE[slug] || "calm"];
}
