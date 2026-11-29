// Plain-language labels for the enum values the API returns, plus the evidence
// step used by the meter. Keeping this in one place means the chat answer, the
// peptide summary, and any future page all speak the same vocabulary.

export const EVIDENCE_MAX = 5;

const STATUS = {
  fda_approved: { label: "FDA approved", tone: "approved" },
  compoundable_503a: { label: "Compoundable (503A)", tone: "compound" },
  gray_zone: { label: "Regulatory gray zone", tone: "caution" },
  unapproved_prohibited: { label: "Unapproved or prohibited", tone: "prohibited" },
};

const EVIDENCE = {
  human_rct: { label: "Human trials", note: "randomized controlled", step: 5 },
  human_observational: { label: "Human studies", note: "observational", step: 4 },
  preclinical_animal: { label: "Animal studies", note: "preclinical", step: 3 },
  in_vitro: { label: "Lab only", note: "in vitro", step: 2 },
  anecdotal_only: { label: "Anecdotal", note: "reports only", step: 1 },
};

export function statusMeta(value) {
  return STATUS[value] || { label: value || "Status unknown", tone: "unknown" };
}

export function evidenceMeta(value) {
  return EVIDENCE[value] || { label: value || "Not graded", note: "", step: 0 };
}
