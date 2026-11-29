import { useState } from "react";

export default function Composer({ onAsk, loading, peptideName }) {
  const [value, setValue] = useState("");

  function submit(e) {
    e.preventDefault();
    const q = value.trim();
    if (!q || loading) return;
    onAsk(q);
    setValue("");
  }

  return (
    <form className="composer" onSubmit={submit}>
      <input
        className="composer__input"
        type="text"
        value={value}
        onChange={(e) => setValue(e.target.value)}
        placeholder={`Ask about ${peptideName || "this peptide"}`}
        aria-label="Your question"
      />
      <button className="composer__send" type="submit" disabled={loading}>
        Ask
      </button>
    </form>
  );
}
