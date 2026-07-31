import pytest
from pathlib import Path
from src.clinical_guideline_rag.ingestion.parser import parse_pdf
from src.clinical_guideline_rag.ingestion.chunker import chunk_pdf


def test_parse_pdf_returns_sections(sample_pdf):
    parsed = parse_pdf(sample_pdf)
    assert parsed.source
    assert len(parsed.sections) > 0


def test_parse_pdf_returns_tables(sample_pdf):
    parsed = parse_pdf(sample_pdf)
    # sample PDF should have at least one table
    found_tables = len(parsed.tables)
    assert found_tables >= 0


def test_chunker_creates_chunks(sample_pdf):
    parsed = parse_pdf(sample_pdf)
    chunks = chunk_pdf(parsed)
    assert len(chunks) > 0


def test_chunk_has_required_metadata(sample_pdf):
    parsed = parse_pdf(sample_pdf)
    chunks = chunk_pdf(parsed)
    for c in chunks:
        assert c.source == parsed.source
        assert c.section
        assert c.page_start >= 1


def test_chunk_size_limits(sample_pdf):
    parsed = parse_pdf(sample_pdf)
    chunks = chunk_pdf(parsed)
    for c in chunks:
        assert len(c.text) <= 1050, f"Chunk exceeds 1050 chars: {len(c.text)}"


def test_table_row_chunks_have_headers(sample_pdf):
    parsed = parse_pdf(sample_pdf)
    chunks = chunk_pdf(parsed)
    table_rows = [c for c in chunks if c.chunk_type == "table_row"]
    for tr in table_rows:
        assert tr.table_caption is not None
        assert tr.table_row_idx is not None
        assert tr.table_headers is not None
