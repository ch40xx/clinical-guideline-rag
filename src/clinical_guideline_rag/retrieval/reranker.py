from functools import lru_cache


@lru_cache(maxsize=1)
def _get_reranker():
    from sentence_transformers import CrossEncoder
    return CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2", device="cuda")


def rerank(query: str, results: list[dict], top_k: int = 5) -> list[dict]:
    if not results:
        return results
    model = _get_reranker()
    pairs = [(query, r["text"]) for r in results]
    scores = model.predict(pairs)
    for i, r in enumerate(results):
        r["rerank_score"] = float(scores[i])
    results.sort(key=lambda r: r["rerank_score"], reverse=True)
    return results[:top_k]
