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
    raise NotImplementedError("À implémenter")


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
    raise NotImplementedError("À implémenter")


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
