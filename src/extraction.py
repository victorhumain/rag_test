"""
IA-01 — Extraction et nettoyage de texte depuis les PDF

Extraire le texte de chaque PDF, nettoyer les artefacts
(en-têtes, pieds de page, bandeaux), et exporter un JSON structuré.
"""

from pathlib import Path
import json

DATA_DIR = Path(__file__).parent.parent / "data"
DOCS_DIR = DATA_DIR / "documents"
OUTPUT_DIR = DATA_DIR / "output"

PDF_FILES = [
    "note_cadrage_services_numeriques.pdf",
    "rapport_activite_2023.pdf",
]


def extract_text_from_pdf(pdf_path: Path) -> list[dict]:
    """Extrait le texte page par page depuis un PDF.

    Returns:
        Liste de dicts avec clés: source, page, text
    """
    raise NotImplementedError("À implémenter")


def clean_text(pages: list[dict]) -> list[dict]:
    """Nettoie le texte extrait.

    - Supprime les en-têtes/pieds de page répétés
    - Supprime le bandeau "DOCUMENT FICTIF"
    - Conserve les tableaux dans un format exploitable
    """
    raise NotImplementedError("À implémenter")


def run() -> list[dict]:
    """Point d'entrée : extrait et nettoie tous les PDF."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    all_pages = []
    for pdf_name in PDF_FILES:
        pdf_path = DOCS_DIR / pdf_name
        pages = extract_text_from_pdf(pdf_path)
        pages = clean_text(pages)
        all_pages.extend(pages)

    output_path = OUTPUT_DIR / "extracted_text.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(all_pages, f, ensure_ascii=False, indent=2)

    print(f"Texte extrait : {len(all_pages)} pages → {output_path}")
    return all_pages


if __name__ == "__main__":
    run()
