"""
IA-01 — Extraction et nettoyage de texte depuis les PDF

Extraire le texte de chaque PDF, nettoyer les artefacts
(en-têtes, pieds de page, bandeaux), et exporter un JSON structuré.
"""

from pathlib import Path
import json
import pdfplumber
import fitz
import re
from collections import Counter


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
    file = fitz.open(pdf_path)
    metadata = {
        "title":file.metadata.get("title",""),
        "author":file.metadata.get("author",""),
        "pages":len(file),
        "source":pdf_path.name
    }
    pages = []

    with pdfplumber.open(pdf_path) as file_plumber: # pour gerer les tableaux et fitz pour le texte
        for page_num, page in enumerate(file):
            plumber_page = file_plumber.pages[page_num]
            # on recupère les tableaux mais aussi les zones des tableaux pour éviter de recupérer les tests 
            # qui sont dans cette zone. 
            tables = plumber_page.extract_tables()
            tables_boxes = [t.bbox for t in plumber_page.find_tables()]

            # on recupère les textes 
            fitz_data = page.get_text("dict")

            page_texts = []
            for block in fitz_data["blocks"]:
                if block["type"]==0:
                    bx0,by0,bx1,by1 = block["bbox"]
                    if is_in_table(bx0,by0,bx1,by1,tables_boxes):
                        continue
                    text = " ".join(
                        span["text"]
                        for line in block["lines"]
                        for span in line["spans"]
                    ).strip()
                    if text:
                        page_texts.append(text)

            if page_texts:
                pages.append({
                    "page":page_num+1,
                    "type":"text",
                    "text": "\n".join(page_texts),
                    **metadata
                })

            # gestion des tableux 
            for table in tables : 
                if table : 
                    pages.append({
                        "page":page_num+1,
                        "type":"table",
                        "text": table_to_markdown(table),
                        **metadata
                    })
    file.close()
    return pages
            

def is_in_table(bx0,by0,bx1,by1, tables_boxes:list[list])->bool:
    for tx0,ty0,tx1,ty1 in tables_boxes:
        if bx0>=tx0 and by0>=ty0 and bx1<=tx1 and by1<=ty1:
            return True
    return False

def table_to_markdown(table: list[list]) -> str:
    rows = []
    for i, row in enumerate(table):
        cleaned = [str(cell).strip().replace("\n", " ") if cell else "" for cell in row]
        
        rows.append("| " + " | ".join(cleaned) + " |")
        if i == 0:
            separator = "| " + " | ".join(["---"] * len(cleaned)) + " |"
            rows.append(separator)
    return "\n".join(rows)

def clean_text(pages: list[dict]) -> list[dict]:
    all_lines = []
    text_pages = [p for p in pages if p.get("type") == "text"]
    
    for p in text_pages:
        all_lines.extend([line.strip() for line in p["text"].split("\n") if line.strip()])
    
    line_counts = Counter(all_lines)
    threshold = len(text_pages) * 0.8
    repeated_noise = {line for line, count in line_counts.items() if count > threshold and len(line) > 3}

    cleaned_pages = []
    for p in pages:
        if p["type"] == "text":
            content = p["text"]
            # Nettoyage du bandeau
            content = re.sub(r"(?i)DOCUMENT\s+FICTIF", "", content)
            content = re.sub(r"Page\s+\d+\s*/\s*\d+", "", content)

            lines = content.split('\n')
            filtered_lines = [line for line in lines if line.strip() not in repeated_noise]
            new_content = "\n".join(filtered_lines).strip()

            if new_content:
                p["text"] = new_content
                cleaned_pages.append(p)
        else:
            cleaned_pages.append(p)
    return cleaned_pages
def run() -> list[dict]:
    """Point d'entrée : extrait et nettoie tous les PDF."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    all_pages = [] # va contenir toutes les pages de tous les pdfs alors. 
    for pdf_name in PDF_FILES:
        pdf_path = DOCS_DIR / pdf_name
        pages = extract_text_from_pdf(pdf_path) # va servir donc à extraire les textes de toutes les pages du pdf
        pages = clean_text(pages) # nettoyer le code qui est extrait 
        all_pages.extend(pages) 

    output_path = OUTPUT_DIR / "extracted_text.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(all_pages, f, ensure_ascii=False, indent=2)

    print(f"Texte extrait : {len(all_pages)} pages → {output_path}")
    return all_pages


if __name__ == "__main__":
    run()
