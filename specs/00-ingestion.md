# Ingestion Pipeline

## Acceptance Criteria

1. `ingest(path)` accepts a single PDF file or a directory of PDFs.
2. Each PDF is parsed, section-aware chunked (1000 chars, 150 overlap), embedded with `bge-large-en-v1.5`, and stored in ChromaDB.
3. Chunk metadata includes: `source` (filename stem), `section` (hierarchy, e.g. `"4.2.1 | Management"`), `page_start`, `page_end`.
4. Tables are extracted with `get_table()` — each table row becomes a separate chunk with `chunk_type="table_row"`, `table_caption`, `table_row_idx`, and `table_headers` metadata.
5. Full table chunks (for summary questions) are also retained.
6. Running `ingest` with `--rebuild` drops and re-indexes all PDFs.
7. Re-running `ingest` on the same source overwrites (drops and rebuilds).

## Example Test Cases

- Given a 3-page PDF with 3 sections and 1 table, produce at least 6 text chunks and 3+ table row chunks.
- Chunk text does not exceed 1050 characters.
- Each chunk has non-empty `source`, `section`, `page_start`.
- Table row chunks reference the correct table caption and contain column headers.
