# Retrieval

## Acceptance Criteria

1. `retrieve(query, top_k=5)` returns a ranked list of chunks sorted by relevance.
2. Search is hybrid: 0.7 dense (cosine) + 0.3 BM25.
3. Chunks from all indexed guidelines are searched.
4. Retrieved chunks include full metadata: source, section, page range.
5. A cross-encoder reranker re-ranks the top-20 results down to top-5.
6. Query preprocessing: lowercase, strip punctuation.

## Example Test Cases

- Query "metoprolol" returns the table-row chunk containing metoprolol somewhere in top-3.
- Query "first-line anticoagulation" returns the relevant section chunk in top-5.
- Query "" (empty) returns empty list.
- Hybrid score is never negative.
- Reranking does not change the set of returned chunks, only their order.
