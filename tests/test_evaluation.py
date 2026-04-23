import pytest
from tests.conftest import DATA_DIR, OUTPUT_DIR, NB_QUESTIONS, load_json

EVAL_PATH = OUTPUT_DIR / "evaluation.json"


@pytest.fixture
def evaluation():
    return load_json(EVAL_PATH)


def test_evaluation_exists():
    assert EVAL_PATH.exists(), f"{EVAL_PATH} introuvable — exécutez evaluation.py"


def test_evaluation_has_recall(evaluation):
    assert "recall_at_5" in evaluation, "Clé 'recall_at_5' manquante dans evaluation.json"
    recall = evaluation["recall_at_5"]
    assert isinstance(recall, float), f"recall_at_5 doit être un float, pas {type(recall)}"
    assert 0.0 <= recall <= 1.0, f"recall_at_5 hors plage [0,1] : {recall}"


def test_evaluation_has_per_question(evaluation):
    assert "per_question" in evaluation, "Clé 'per_question' manquante dans evaluation.json"
    assert isinstance(evaluation["per_question"], list), "'per_question' doit être une liste"


def test_evaluation_per_question_count(evaluation):
    assert len(evaluation["per_question"]) == NB_QUESTIONS, (
        f"Nombre d'entrées per_question incorrect : {len(evaluation['per_question'])} (attendu {NB_QUESTIONS})"
    )


def test_evaluation_per_question_structure(evaluation):
    for entry in evaluation["per_question"]:
        assert "id" in entry, f"Clé 'id' manquante dans une entrée per_question : {entry}"
        assert "recall" in entry, f"Clé 'recall' manquante dans une entrée per_question : {entry}"
        recall = entry["recall"]
        assert isinstance(recall, float), f"recall doit être un float, pas {type(recall)}"
        assert 0.0 <= recall <= 1.0, f"recall hors plage [0,1] : {recall}"
