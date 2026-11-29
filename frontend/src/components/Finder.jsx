import { useState } from "react";
import { searchProviders } from "../api";
import { SPECIALTIES, US_STATES } from "../lib/specialties";
import ProviderMap from "./ProviderMap";
import ProviderCard from "./ProviderCard";

export default function Finder() {
  const [specialty, setSpecialty] = useState(SPECIALTIES[0].value);
  const [state, setState] = useState("FL");
  const [city, setCity] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [activeNpi, setActiveNpi] = useState(null);

  async function submit(e) {
    e.preventDefault();
    setLoading(true);
    setError("");
    setActiveNpi(null);
    try {
      const data = await searchProviders({ specialty, state, city });
      setResult(data);
    } catch (err) {
      setError(err.message);
      setResult(null);
    } finally {
      setLoading(false);
    }
  }

  const providers = result?.providers || [];

  return (
    <section className="finder">
      <div className="finder__intro">
        <h2 className="finder__title">Find a licensed clinician</h2>
        <p className="finder__lede">
          A directory of licensed clinicians by specialty, not a list of peptide
          prescribers. A qualified clinician evaluates you first and decides what
          is appropriate, which may or may not involve a peptide.
        </p>
      </div>

      <form className="finder__form" onSubmit={submit}>
        <label className="field">
          <span className="field__label">Specialty</span>
          <select value={specialty} onChange={(e) => setSpecialty(e.target.value)}>
            {SPECIALTIES.map((s) => (
              <option key={s.value} value={s.value}>{s.label}</option>
            ))}
          </select>
        </label>
        <label className="field field--sm">
          <span className="field__label">State</span>
          <select value={state} onChange={(e) => setState(e.target.value)}>
            {US_STATES.map((s) => (
              <option key={s} value={s}>{s}</option>
            ))}
          </select>
        </label>
        <label className="field">
          <span className="field__label">City (optional)</span>
          <input
            type="text"
            value={city}
            onChange={(e) => setCity(e.target.value)}
            placeholder="e.g. Miami"
          />
        </label>
        <button className="field__submit" type="submit" disabled={loading}>
          {loading ? "Searching" : "Search"}
        </button>
      </form>

      {error ? (
        <div className="alert" role="alert">
          <p className="alert__text">{error}</p>
        </div>
      ) : null}

      {result ? (
        <div className="finder__results">
          <div className="finder__list">
            <p className="finder__count">
              {result.count} clinician{result.count === 1 ? "" : "s"} found
            </p>
            <ul className="provlist">
              {providers.map((p) => (
                <ProviderCard
                  key={p.npi}
                  provider={p}
                  active={p.npi === activeNpi}
                  onSelect={setActiveNpi}
                />
              ))}
            </ul>
            <p className="finder__disclaimer">{result.disclaimer}</p>
          </div>
          <div className="finder__map">
            <ProviderMap
              providers={providers}
              activeNpi={activeNpi}
              onSelect={setActiveNpi}
            />
          </div>
        </div>
      ) : (
        <p className="finder__empty">
          Choose a specialty and location to see licensed clinicians near you.
        </p>
      )}
    </section>
  );
}
