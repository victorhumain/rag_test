"""
IA-01 — Découpage du texte en chunks pour le RAG

Stratégie de chunking à définir et justifier par le candidat.
Chaque chunk doit avoir des métadonnées (source, page, section, type).
"""

from pathlib import Path
import json

DATA_DIR = Path(__file__).parent.parent / "data"
OUTPUT_DIR = DATA_DIR / "output"


def load_extracted_text() -> list[dict]:
    """Charge le texte extrait depuis extracted_text.json."""
    path = OUTPUT_DIR / "extracted_text.json"
    if not path.exists():
        raise FileNotFoundError(f"{path} introuvable. Exécutez d'abord extraction.py")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def chunk_documents(pages: list[dict]) -> list[dict]:
    """Découpe les pages en chunks avec métadonnées.

    Chaque chunk doit contenir :
    - chunk_id: identifiant unique (ex: "NC-001", "RA-001")
    - source: nom du document
    - page: numéro(s) de page
    - section: titre de la section si identifiable
    - content_type: "texte" ou "tableau"
    - text: contenu du chunk

    Le candidat choisit et justifie :
    - La taille des chunks
    - Le chevauchement (overlap) entre chunks
    - Le traitement des tableaux
    - Le découpage par structure (articles, sections) vs par taille
    """
    raise NotImplementedError("À implémenter")


def run() -> list[dict]:
    """Point d'entrée : charge le texte, chunke, exporte."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    pages = load_extracted_text()
    chunks = chunk_documents(pages)

    output_path = OUTPUT_DIR / "chunks.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(chunks, f, ensure_ascii=False, indent=2)

    print(f"Chunks produits : {len(chunks)} → {output_path}")
    return chunks


if __name__ == "__main__":
    chunks = run()
    for c in chunks[:3]:
        print(f"  [{c['chunk_id']}] {c['source']} p.{c['page']} ({c['content_type']}) : {c['text'][:80]}...")
