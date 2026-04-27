"""
IA-01 — Évaluation de la qualité du retrieval

Calcule le Recall@5 en comparant les résultats de recherche
au ground truth fourni dans questions_reference.json.
"""

from pathlib import Path
import json

DATA_DIR = Path(__file__).parent.parent / "data"
OUTPUT_DIR = DATA_DIR / "output"


def load_search_results() -> list[dict]:
    """Charge les résultats de recherche."""
    path = OUTPUT_DIR / "search_results.json"
    if not path.exists():
        raise FileNotFoundError(f"{path} introuvable. Exécutez d'abord search.py")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_reference() -> list[dict]:
    """Charge le ground truth."""
    path = DATA_DIR / "questions_reference.json"
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_chunks() -> list[dict]:
    """Charge les chunks pour le mapping."""
    path = OUTPUT_DIR / "chunks.json"
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def is_chunk_relevant(chunk: dict, reference: dict) -> bool:
    """Détermine si un chunk correspond à une référence du ground truth.

    Le candidat implémente sa logique de matching :
    - Le chunk provient-il de la bonne source ?
    - Contient-il les keywords attendus ?

    Args:
        chunk: dict avec clés source, text, section, etc.
        reference: dict avec clés source, section, keywords
    """
    chunk_text = chunk.get("text", chunk.get("content", "")).lower()
    chunk_source = chunk.get("source", "")
    chunk_section = str(chunk.get("section", "")).lower()

    for ref_source in reference.get("relevant_sources", []):
        if chunk_source == ref_source.get("source"):
            
            keywords = ref_source.get("keywords", [])
            found_kws = [kw for kw in keywords if kw.lower() in chunk_text]
            
            ref_section = str(ref_source.get("section", "")).lower()
            
            if chunk_section == ref_section or len(found_kws) >= max(1, len(keywords) // 2):
                return True
                
    return False

def compute_recall_at_k(
    search_results: list[dict],
    references: list[dict],
    chunks: list[dict],
    k: int = 5,
) -> dict:
    """Calcule le Recall@k pour chaque question et globalement.

    Recall@k = nombre de chunks pertinents dans le top-k / nombre total de chunks pertinents

    Returns:
        Dict avec clés:
        - recall_at_5: float (moyenne sur toutes les questions)
        - per_question: list de dicts avec id, question, recall, relevant_found, relevant_total
    """
    per_question_metrics = []
    total_recall = 0

    ref_map = {ref["id"]: ref for ref in references}

    for res in search_results:
        q_id = res["id"]
        if q_id not in ref_map:
            continue
            
        ref = ref_map[q_id]
        top_k_chunks = res.get("results", [])[:k]
        
        is_found = any(is_chunk_relevant(c, ref) for c in top_k_chunks)
        recall = 1.0 if is_found else 0.0
        
        per_question_metrics.append({
            "id": q_id,
            "question": res["question"],
            "recall": recall,
            "status": "TROUVÉ" if is_found else "NON TROUVÉ"
        })
        total_recall += recall

    avg_recall = total_recall / len(per_question_metrics) if per_question_metrics else 0

    return {
        "recall_at_5": avg_recall,
        "per_question": per_question_metrics
    }

def run() -> dict:
    """Point d'entrée : calcule et exporte les métriques."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    search_results = load_search_results()
    references = load_reference()
    chunks = load_chunks()

    metrics = compute_recall_at_k(search_results, references, chunks)

    output_path = OUTPUT_DIR / "evaluation.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(metrics, f, ensure_ascii=False, indent=2)

    print(f"Recall@5 global : {metrics['recall_at_5']:.2%}")
    return metrics


if __name__ == "__main__":
    run()
