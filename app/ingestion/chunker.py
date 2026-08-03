import uuid

from app.models.domain import Chunk, SourceDocument


def chunk_text(text: str, max_chars: int = 1800, overlap_chars: int = 250) -> list[str]:
    """Simple character chunker with overlap; intentionally readable for beginners."""
    cleaned = " ".join(text.split())
    if not cleaned:
        return []
    chunks: list[str] = []
    start = 0
    while start < len(cleaned):
        end = min(start + max_chars, len(cleaned))
        if end < len(cleaned):
            sentence_end = cleaned.rfind(". ", start, end)
            if sentence_end > start + max_chars // 2:
                end = sentence_end + 1
        chunks.append(cleaned[start:end].strip())
        if end >= len(cleaned):
            break
        start = max(end - overlap_chars, start + 1)
    return chunks


def chunk_documents(documents: list[SourceDocument]) -> list[Chunk]:
    chunks: list[Chunk] = []
    for document in documents:
        for index, text in enumerate(chunk_text(document.text)):
            digest = str(uuid.uuid5(uuid.NAMESPACE_URL, f"{document.id}:{index}:{text}"))
            chunks.append(
                Chunk(
                    id=digest,
                    document_id=document.id,
                    peptide_slug=document.peptide_slug,
                    source_type=document.source_type,
                    title=document.title,
                    text=text,
                    url=document.url,
                    external_id=document.external_id,
                    chunk_index=index,
                    metadata=document.metadata,
                )
            )
    return chunks
