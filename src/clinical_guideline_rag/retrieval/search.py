import itertools
import math
from rank_bm25 import BM25Okapi
from ..ingestion.embedder import embed_query
from ..ingestion.store import get_client, get_collection, list_indexed_sources


def retrieve(
    query: str,
    top_k: int = 5,
    persist_dir: str = "data/chromadb",
    rerank_fn=None,
) -> list[dict]:
    client = get_client(persist_dir)
    sources = list_indexed_sources(client)
    if not sources:
        return []

    query_embedding = embed_query(query)
    query_tokens = query.lower().split()

    all_results = []
    for source in sources:
        collection = get_collection(source, client)
        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k * 2,  # fetch more for hybrid merge
        )
        for i in range(len(results["ids"][0])):
            all_results.append({
                "id": results["ids"][0][i],
                "source": source,
                "text": results["documents"][0][i],
                "metadata": results["metadatas"][0][i],
                "dense_score": 1.0 - results["distances"][0][i] if results["distances"] else 0.0,
            })

    if not all_results:
        return []

    # BM25 scoring
    corpus = [r["text"] for r in all_results]
    tokenized_corpus = [doc.lower().split() for doc in corpus]
    bm25 = BM25Okapi(tokenized_corpus)
    bm25_scores = bm25.get_scores(query_tokens)

    for i, r in enumerate(all_results):
        r["bm25_score"] = bm25_scores[i]

    # hybrid score (0.7 dense + 0.3 sparse)
    for r in all_results:
        r["hybrid_score"] = 0.7 * r["dense_score"] + 0.3 * r["bm25_score"]

    all_results.sort(key=lambda r: r["hybrid_score"], reverse=True)
    top = all_results[:top_k * 3]  # keep more for reranker

    if rerank_fn:
        top = rerank_fn(query, top, top_k)

    return top[:top_k]
