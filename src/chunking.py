"""
IA-01 — Découpage du texte en chunks pour le RAG

Stratégie de chunking à définir et justifier par le candidat.
Chaque chunk doit avoir des métadonnées (source, page, section, type).
"""

from pathlib import Path
import json
import uuid

DATA_DIR = Path(__file__).parent.parent / "data"
OUTPUT_DIR = DATA_DIR / "output"


def load_extracted_text() -> list[dict]:
    """Charge le texte extrait depuis extracted_text.json."""
    path = OUTPUT_DIR / "extracted_text.json"
    if not path.exists():
        raise FileNotFoundError(f"{path} introuvable. Exécutez d'abord extraction.py")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def chunk_documents(pages: list[dict],chunk_size:int=1000, overlap:int = 200) -> list[dict]:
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
    chunks = []
    for p in pages:
        source_name = p.get("source", "unknown")
        page_num = p.get("page", 0)
        text_content = p.get("text", p.get("content", ""))
        content_type = p.get("type", "text")
        section = p.get("section", "Non classé")

        text_content = text_content.strip()
        if not text_content:
            continue

        if content_type == "table":
            chunks.append({
                "chunk_id": f"{source_name[:3].upper()}-{uuid.uuid4().hex[:6]}",
                "source": source_name,
                "page": page_num,
                "section": section if section != "Non classé" else "Tableau",
                "content_type": "tableau",
                "text": text_content
            })
            continue 

        if len(text_content) <= chunk_size:
            chunks.append({
                "chunk_id": f"{source_name[:3].upper()}-{uuid.uuid4().hex[:6]}",
                "source": source_name,
                "page": page_num,
                "section": section,
                "content_type": "texte",
                "text": text_content
            })
        else:
            start = 0
            while start < len(text_content):
                end = start + chunk_size
                chunk_text = text_content[start:end]
                
                if len(chunk_text.strip()) > 50:
                    chunks.append({
                        "chunk_id": f"{source_name[:3].upper()}-{uuid.uuid4().hex[:6]}",
                        "source": source_name,
                        "page": page_num,
                        "section": section,
                        "content_type": "texte",
                        "text": chunk_text
                    })
                
                start += (chunk_size - overlap)
                
    return chunks          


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
