export default function ProviderCard({ provider, active, onSelect }) {
  const { name, credential, primary_specialty, address_line, city, state,
    postal_code, phone, profile_url, distance_miles } = provider;
  const located = provider.latitude != null && provider.longitude != null;

  return (
    <li
      className={`provcard${active ? " is-active" : ""}`}
      onClick={() => onSelect?.(provider.npi)}
    >
      <div className="provcard__head">
        <h3 className="provcard__name">
          {name}
          {credential ? <span className="provcard__cred">{credential}</span> : null}
        </h3>
        {distance_miles != null ? (
          <span className="provcard__dist">~{distance_miles} mi</span>
        ) : !located ? (
          <span className="provcard__nomap">Not on map</span>
        ) : null}
      </div>
      {primary_specialty ? <p className="provcard__spec">{primary_specialty}</p> : null}
      <p className="provcard__addr">
        {[address_line, city, state, postal_code].filter(Boolean).join(", ")}
      </p>
      <div className="provcard__foot">
        {phone ? <a href={`tel:${phone}`} className="provcard__phone">{phone}</a> : null}
        <a href={profile_url} target="_blank" rel="noreferrer" className="provcard__npi">
          NPI registry
        </a>
      </div>
    </li>
  );
}
