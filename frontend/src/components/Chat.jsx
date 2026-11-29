import AnswerCard from "./AnswerCard";

export default function Chat({ messages, loading, error }) {
  return (
    <div className="thread">
      {messages.map((m, i) =>
        m.role === "user" ? (
          <div key={i} className="ask">
            <p className="ask__text">{m.content}</p>
          </div>
        ) : (
          <AnswerCard key={i} entry={m} />
        )
      )}

      {loading ? (
        <div className="pending" role="status" aria-live="polite">
          <span className="pending__dot" />
          <span className="pending__dot" />
          <span className="pending__dot" />
          <span className="pending__label">Reading the sources</span>
        </div>
      ) : null}

      {error ? (
        <div className="alert" role="alert">
          <p className="alert__text">{error}</p>
        </div>
      ) : null}
    </div>
  );
}
