import pytest
from tests.conftest import DATA_DIR, OUTPUT_DIR, NB_QUESTIONS, load_json

SEARCH_PATH = OUTPUT_DIR / "search_results.json"


@pytest.fixture
def search_results():
    return load_json(SEARCH_PATH)


def test_search_results_exists():
    assert SEARCH_PATH.exists(), f"{SEARCH_PATH} introuvable — exécutez search.py"


def test_search_results_count(search_results):
    assert len(search_results) == NB_QUESTIONS, (
        f"Nombre de résultats incorrect : {len(search_results)} (attendu {NB_QUESTIONS})"
    )


def test_search_result_structure(search_results):
    required = {"id", "question", "results"}
    for i, result in enumerate(search_results):
        missing = required - result.keys()
        assert not missing, f"Résultat {i} : clés manquantes {missing}"


def test_search_result_items_structure(search_results):
    required = {"chunk_id", "score", "text"}
    for result in search_results:
        for i, item in enumerate(result["results"]):
            missing = required - item.keys()
            assert not missing, (
                f"Question {result['id']}, item {i} : clés manquantes {missing}"
            )


def test_search_scores_range(search_results):
    for result in search_results:
        for item in result["results"]:
            assert 0.0 <= item["score"] <= 1.0, (
                f"Question {result['id']} : score hors plage [0,1] : {item['score']}"
            )


def test_search_results_sorted(search_results):
    for result in search_results:
        scores = [item["score"] for item in result["results"]]
        assert scores == sorted(scores, reverse=True), (
            f"Question {result['id']} : résultats non triés par score décroissant"
        )


def test_search_results_not_empty(search_results):
    for result in search_results:
        assert len(result["results"]) >= 1, (
            f"Question {result['id']} : aucun résultat retourné"
        )
