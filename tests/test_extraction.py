import re
import pytest
from pathlib import Path
from tests.conftest import DATA_DIR, OUTPUT_DIR, PDF_FILES, load_json

EXTRACTED_PATH = OUTPUT_DIR / "extracted_text.json"


@pytest.fixture
def extracted_text():
    return load_json(EXTRACTED_PATH)


def test_extracted_text_exists():
    assert EXTRACTED_PATH.exists(), f"{EXTRACTED_PATH} introuvable — exécutez extraction.py"


def test_extracted_text_has_both_documents(extracted_text):
    sources = {entry["source"] for entry in extracted_text}
    for pdf in PDF_FILES:
        assert pdf in sources, f"Source manquante dans extracted_text.json : {pdf}"


def test_extracted_text_has_required_keys(extracted_text):
    required = {"source", "page", "text"}
    for i, entry in enumerate(extracted_text):
        missing = required - entry.keys()
        assert not missing, f"Entrée {i} : clés manquantes {missing}"


def test_no_fictif_banner(extracted_text):
    for entry in extracted_text:
        assert "DOCUMENT FICTIF" not in entry["text"], (
            f"Bandeau 'DOCUMENT FICTIF' non supprimé dans {entry['source']} p.{entry['page']}"
        )


def test_no_page_footer(extracted_text):
    pattern = re.compile(r"Page\s+\d+\s*/\s*\d+")
    for entry in extracted_text:
        assert not pattern.search(entry["text"]), (
            f"Pied de page 'Page X / Y' non supprimé dans {entry['source']} p.{entry['page']}"
        )


def test_text_not_empty(extracted_text):
    for entry in extracted_text:
        assert len(entry["text"]) > 20, (
            f"Texte trop court (<20 chars) dans {entry['source']} p.{entry['page']}"
        )
