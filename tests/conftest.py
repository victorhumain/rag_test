import pytest
from pathlib import Path
import json

ROOT_DIR = Path(__file__).parent.parent
DATA_DIR = ROOT_DIR / "data"
OUTPUT_DIR = DATA_DIR / "output"

NB_QUESTIONS = 10
PDF_FILES = [
    "note_cadrage_services_numeriques.pdf",
    "rapport_activite_2023.pdf",
]

@pytest.fixture
def output_dir():
    return OUTPUT_DIR

def load_json(path: Path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)
