import SmartImage from "../components/SmartImage";
import { IMAGES } from "../lib/images";

const STEPS = [
  {
    k: "01",
    title: "See the evidence",
    body: "Every peptide shows its regulatory status and how strong the research really is, from human trials down to anecdote.",
  },
  {
    k: "02",
    title: "Ask and get cited answers",
    body: "A research assistant answers from the literature and cites its sources, and declines dosing or where to buy.",
  },
  {
    k: "03",
    title: "Talk to a licensed clinician",
    body: "When it is time for real guidance, find a licensed clinician near you who can evaluate you and decide what fits.",
  },
];

export default function Landing({ onExplore, onFinder }) {
  return (
    <div className="landing">
      <section className="hero">
        <div className="hero__text">
          <p className="hero__eyebrow">Peptides, honestly</p>
          <h1 className="hero__title">
            Understand peptides with the evidence, not the hype.
          </h1>
          <p className="hero__sub">
            A calm place to learn what the research actually shows about peptides,
            see their regulatory status at a glance, and reach a licensed clinician
            who can guide you. No selling, no sourcing, no shortcuts.
          </p>
          <div className="hero__cta">
            <button className="btn btn--primary" onClick={onExplore}>Explore peptides</button>
            <button className="btn btn--ghost" onClick={onFinder}>Find a clinician</button>
          </div>
          <p className="hero__note">Educational information, not medical advice.</p>
        </div>
        <div className="hero__media">
          <SmartImage image={IMAGES.hero} alt="A person moving through an active, healthy day" />
        </div>
      </section>

      <section className="how">
        <h2 className="how__title">How it works</h2>
        <div className="how__row">
          {STEPS.map((s) => (
            <article key={s.k} className="step">
              <span className="step__k">{s.k}</span>
              <h3 className="step__title">{s.title}</h3>
              <p className="step__body">{s.body}</p>
            </article>
          ))}
        </div>
      </section>

      <section className="pledge">
        <div className="pledge__media">
          <SmartImage image={IMAGES.clinic} alt="A clinician's calm, professional setting" />
        </div>
        <div className="pledge__text">
          <h2 className="pledge__title">Built to inform, not to sell</h2>
          <p className="pledge__body">
            Many of these peptides are not approved for human use and sit in a
            regulatory gray zone. This site never tells you to take one, never
            helps you buy one, and never grades a rumor as fact. It shows you what
            is known, how well it is known, and points you to a professional who
            can evaluate your situation.
          </p>
          <button className="btn btn--ghost" onClick={onFinder}>Find a clinician near you</button>
        </div>
      </section>
    </div>
  );
}
