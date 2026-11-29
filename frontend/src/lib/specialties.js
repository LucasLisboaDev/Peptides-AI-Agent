// Mirrors the backend's closed ClinicianSpecialty set. The finder only searches
// legitimate medical specialties, never "peptide prescribers."
export const SPECIALTIES = [
  { value: "endocrinology", label: "Endocrinology" },
  { value: "sports_medicine", label: "Sports medicine" },
  { value: "physical_medicine_rehab", label: "Physical medicine & rehab" },
  { value: "family_medicine", label: "Family medicine" },
  { value: "internal_medicine", label: "Internal medicine" },
];

export const US_STATES = [
  "AL","AK","AZ","AR","CA","CO","CT","DE","FL","GA","HI","ID","IL","IN","IA",
  "KS","KY","LA","ME","MD","MA","MI","MN","MS","MO","MT","NE","NV","NH","NJ",
  "NM","NY","NC","ND","OH","OK","OR","PA","RI","SC","SD","TN","TX","UT","VT",
  "VA","WA","WV","WI","WY","DC",
];
