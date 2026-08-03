from openai import OpenAI

from app.core.config import Settings
from app.models.domain import Citation, PeptideRecord


SYSTEM_PROMPT = """You are an educational peptide research assistant.
Use only the supplied context. Do not provide dosing, cycles, administration instructions,
personal diagnosis, personalized treatment recommendations, or supplier guidance.
Every factual paragraph must include bracket citations such as [1] or [2].
Clearly distinguish human evidence from animal or in-vitro evidence.
If the context is insufficient, say that directly. Keep the language understandable.
"""


class GroundedGenerator:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.client = OpenAI(api_key=settings.openai_api_key) if settings.openai_api_key else None

    def generate(self, question: str, peptide: PeptideRecord, chunks: list[dict]) -> tuple[str, list[Citation]]:
        citations = [
            Citation(
                number=index,
                title=chunk["title"],
                url=chunk["url"],
                source_type=chunk["source_type"],
                external_id=chunk.get("external_id"),
            )
            for index, chunk in enumerate(chunks, start=1)
        ]
        context = "\n\n".join(
            f"[{index}] {chunk['title']}\n{chunk['text']}\nURL: {chunk['url']}"
            for index, chunk in enumerate(chunks, start=1)
        )

        if not self.client:
            return self._extractive_fallback(question, peptide, chunks), citations

        prompt = f"""Peptide metadata:
Name: {peptide.primary_name}
Regulatory status: {peptide.regulatory_status}
Evidence tier: {peptide.evidence_tier}
Regulatory note: {peptide.regulatory_note}

Question: {question}

Retrieved context:
{context}
"""
        response = self.client.responses.create(
            model=self.settings.openai_model,
            instructions=SYSTEM_PROMPT,
            input=prompt,
            temperature=0,
        )
        return response.output_text, citations

    def _extractive_fallback(self, question: str, peptide: PeptideRecord, chunks: list[dict]) -> str:
        if not chunks:
            return "I could not find enough indexed evidence to answer this question."
        excerpts = []
        for index, chunk in enumerate(chunks[:3], start=1):
            excerpt = chunk["text"][:450].rsplit(" ", 1)[0]
            excerpts.append(f"{excerpt}... [{index}]")
        return (
            f"{peptide.primary_name} is currently labeled `{peptide.regulatory_status}` in the local "
            f"catalog, with strongest evidence tier `{peptide.evidence_tier}`. "
            "The most relevant retrieved evidence says:\n\n" + "\n\n".join(excerpts)
        )
