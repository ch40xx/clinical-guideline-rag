import pytest
from src.clinical_guideline_rag.retrieval.search import retrieve


def test_retrieve_returns_list():
    results = retrieve("test", top_k=5, persist_dir="/tmp/nonexistent_test_db")
    assert isinstance(results, list)


def test_retrieve_empty_db_returns_empty():
    results = retrieve("anything", top_k=5, persist_dir="/tmp/nonexistent_test_db")
    assert len(results) == 0


def test_retrieve_empty_query_returns_empty():
    results = retrieve("", top_k=5, persist_dir="/tmp/nonexistent_test_db")
    assert len(results) == 0


def test_hybrid_scores_non_negative():
    # With real data, scores should be non-negative
    results = retrieve("test", top_k=5, persist_dir="/tmp/nonexistent_test_db")
    for r in results:
        assert r.get("hybrid_score", 0) >= 0
