import pytest
from src.clinical_guideline_rag.generation.prompts import build_prompt, build_context
from src.clinical_guideline_rag.generation.citations import extract_citations, format_citations_block


def test_build_context_from_chunks():
    chunks = [
        {"text": "DOACs are first-line.", "metadata": {"source": "AFib", "section": "4.2.1", "page_start": 5}},
        {"text": "Warfarin is second-line.", "metadata": {"source": "AFib", "section": "4.2.2", "page_start": 6}},
    ]
    context = build_context(chunks)
    assert "[1]" in context
    assert "[2]" in context
    assert "AFib" in context


def test_build_prompt_includes_system_and_user():
    chunks = [{"text": "Test context.", "metadata": {"source": "Test", "section": "1", "page_start": 1}}]
    messages = build_prompt("test query", chunks)
    assert len(messages) == 2
    assert messages[0]["role"] == "system"
    assert messages[1]["role"] == "user"
    assert "test query" in messages[1]["content"]
    assert "Test context" in messages[1]["content"]


def test_extract_citations_in_order():
    chunks = [
        {"text": "AAA", "metadata": {"source": "Src1", "section": "1.1", "page_start": 1}},
        {"text": "BBB", "metadata": {"source": "Src2", "section": "2.2", "page_start": 2}},
    ]
    citations = extract_citations(chunks)
    assert len(citations) == 2
    assert citations[0].source == "Src1"
    assert citations[1].source == "Src2"


def test_format_citations_block():
    from src.clinical_guideline_rag.generation.citations import Citation
    citations = [
        Citation(source="Src1", section="1.1", page=1, snippet="AAA..."),
        Citation(source="Src2", section="2.2", page=2, snippet="BBB..."),
    ]
    block = format_citations_block(citations)
    assert "[1]" in block
    assert "[2]" in block
    assert "Src1" in block
    assert "Src2" in block


def test_prompt_system_mentions_context_only():
    from src.clinical_guideline_rag.generation.prompts import SYSTEM_PROMPT
    assert "ONLY" in SYSTEM_PROMPT or "only" in SYSTEM_PROMPT
    assert "context" in SYSTEM_PROMPT.lower()
