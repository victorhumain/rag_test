import pytest
from pathlib import Path
from tests.conftest import DATA_DIR, OUTPUT_DIR, PDF_FILES, load_json

CHUNKS_PATH = OUTPUT_DIR / "chunks.json"


@pytest.fixture
def chunks():
    return load_json(CHUNKS_PATH)


def test_chunks_file_exists():
    assert CHUNKS_PATH.exists(), f"{CHUNKS_PATH} introuvable — exécutez chunking.py"


def test_minimum_chunks(chunks):
    assert len(chunks) >= 15, f"Trop peu de chunks : {len(chunks)} (minimum 15)"


def test_chunk_required_keys(chunks):
    required = {"chunk_id", "source", "page", "section", "content_type", "text"}
    for i, chunk in enumerate(chunks):
        missing = required - chunk.keys()
        assert not missing, f"Chunk {i} : clés manquantes {missing}"


def test_chunk_ids_unique(chunks):
    ids = [c["chunk_id"] for c in chunks]
    assert len(ids) == len(set(ids)), "Des chunk_id sont en doublon"


def test_chunks_not_empty(chunks):
    for chunk in chunks:
        assert len(chunk["text"]) > 50, (
            f"Chunk {chunk['chunk_id']} trop court (<50 chars)"
        )


def test_chunks_not_too_large(chunks):
    for chunk in chunks:
        assert len(chunk["text"]) <= 2000, (
            f"Chunk {chunk['chunk_id']} trop grand (>{2000} chars) : {len(chunk['text'])} chars"
        )


def test_content_type_values(chunks):
    valid = {"texte", "tableau"}
    for chunk in chunks:
        assert chunk["content_type"] in valid, (
            f"Chunk {chunk['chunk_id']} : content_type invalide '{chunk['content_type']}'"
        )


def test_has_tableau_chunks(chunks):
    tableau_chunks = [c for c in chunks if c["content_type"] == "tableau"]
    assert len(tableau_chunks) >= 2, (
        f"Trop peu de chunks de type 'tableau' : {len(tableau_chunks)} (minimum 2)"
    )


def test_chunks_cover_both_documents(chunks):
    sources = {c["source"] for c in chunks}
    for pdf in PDF_FILES:
        assert pdf in sources, f"Document non couvert dans les chunks : {pdf}"
