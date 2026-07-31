# CLI

## Acceptance Criteria

1. `clinical-rag ask "question"` prints the answer with inline citations and a references block.
2. `clinical-rag ingest <path>` ingests PDFs from file or directory.
3. `clinical-rag list` shows indexed sources and chunk counts.
4. `clinical-rag stats` shows source count and total chunks.
5. `clinical-rag eval` runs evaluation (70/30 auto/manual split).
6. Exit codes: 0 success, 1 error, 2 no results.
7. Config via env vars: `CLINICAL_RAG_MODEL` (default: `phi4:14b-q4_K_M`), `OLLAMA_HOST` (default: `http://localhost:11434`).

## Example Test Cases

- `clinical-rag ask --help` prints usage.
- `clinical-rag ingest nonexistent.pdf` exits with code 1 and an error message.
- `clinical-rag ask "test"` with no indexed PDFs exits with code 2.
- `clinical-rag list` on empty DB prints "No guidelines indexed yet."
