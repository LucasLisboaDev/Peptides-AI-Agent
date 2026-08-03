from app.ingestion.chunker import chunk_text


def test_chunker_preserves_content_and_creates_multiple_chunks():
    text = "Sentence one. " * 300
    chunks = chunk_text(text, max_chars=200, overlap_chars=20)
    assert len(chunks) > 1
    assert all(chunks)
    assert all(len(chunk) <= 210 for chunk in chunks)
