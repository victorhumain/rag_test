"""
IA-01 — Embeddings et recherche sémantique

Génère les embeddings des chunks, construit un index de recherche,
et implémente une recherche top-k par similarité.
"""

from pathlib import Path
import json
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer

DATA_DIR = Path(__file__).parent.parent / "data"
OUTPUT_DIR = DATA_DIR / "output"

INDEX_FILE = OUTPUT_DIR / "faiss.index"
CHUNK_FILE = OUTPUT_DIR / "chunk_file"
# Modèle d'embedding par défaut (le candidat peut en choisir un autre)
#DEFAULT_MODEL = "all-MiniLM-L6-v2"
DEFAULT_MODEL = "paraphrase-multilingual-mpnet-base-v2"

def load_chunks() -> list[dict]:
    """Charge les chunks depuis chunks.json."""
    path = OUTPUT_DIR / "chunks.json"
    if not path.exists():
        raise FileNotFoundError(f"{path} introuvable. Exécutez d'abord chunking.py")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def generate_embeddings(chunks: list[dict], model:SentenceTransformer) -> np.ndarray:
    """Génère les embeddings pour tous les chunks.

    Args:
        chunks: liste de dicts avec clé 'text'
        model_name: nom du modèle sentence-transformers

    Returns:
        array (N, dim) d'embeddings normalisés
    """
    chunks_texts = [c["text"] for c in chunks]
    vectors = model.encode(chunks_texts,show_progress_bar=True)
    vectors = np.array(vectors,dtype="float32")
    faiss.normalize_L2(vectors)
    return vectors


def build_index(embeddings: np.ndarray):
    """Construit un index de recherche à partir des embeddings.

    Le candidat choisit l'implémentation :
    - FAISS (IndexFlatIP, IndexFlatL2, ...)
    - Simple calcul numpy de similarité cosinus
    - Autre
    """
    index = faiss.IndexFlatIP(embeddings.shape[1])
    index.add(embeddings)
    return index

def save_index(index:faiss.Index,chunks :list[dict]):
    faiss.write_index(index,str(INDEX_FILE))
    with open(CHUNK_FILE,"w",encoding="utf-8")as f:
        json.dump(chunks,f,ensure_ascii=False)

def load_index():
    index = faiss.read_index(str(INDEX_FILE))
    with open(CHUNK_FILE,encoding="utf-8")as f:
        chunks = json.load(f)
        return index, chunks
def search(query: str, index,chunks,model, top_k: int = 5) -> list[dict]:
    """Recherche les chunks les plus pertinents pour une question.

    Args:
        query: question en texte libre
        top_k: nombre de résultats à retourner

    Returns:
        Liste de dicts avec clés: chunk_id, score, text
        Triée par score décroissant.
    """
    embed_query = model.encode([query]).astype("float32")
    faiss.normalize_L2(embed_query)

    scores, indices = index.search(embed_query,top_k)

    results = []
    for score, idx in zip(scores[0],indices[0]):
        if idx == -1:
            continue
        chunk = chunks[idx].copy()
        chunk["score"] = float(score)
        results.append(chunk)
    return results
    


def run() -> list[dict]:
    """Exécute la recherche sur les 10 questions de test."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    model = SentenceTransformer(DEFAULT_MODEL)
    
    if INDEX_FILE.exists() and CHUNK_FILE.exists():
        index,chunks = load_index()
    else:
        chunks = load_chunks()
        embeddings = generate_embeddings(chunks,model)
        index = build_index(embeddings)
        save_index(index,chunks)
    
    questions_path = DATA_DIR / "questions_test.json"
    with open(questions_path, "r", encoding="utf-8") as f:
        questions = json.load(f)

    results = []
    for q in questions:
        search_results = search(q["question"],index,chunks,model,top_k=5)
        results.append({
            "id": q["id"],
            "question": q["question"],
            "results": search_results,
        })

    output_path = OUTPUT_DIR / "search_results.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print(f"Résultats de recherche : {len(results)} questions → {output_path}")
    return results


if __name__ == "__main__":
    run()
