from dataclasses import dataclass, field


@dataclass
class Citation:
    source: str
    section: str
    page: int
    snippet: str


def extract_citations(chunks: list[dict]) -> list[Citation]:
    citations = []
    for i, chunk in enumerate(chunks, start=1):
        meta = chunk.get("metadata", chunk)
        citations.append(
            Citation(
                source=meta.get("source", "unknown"),
                section=meta.get("section", ""),
                page=meta.get("page_start", 0),
                snippet=chunk.get("text", "")[:120] + "...",
            )
        )
    return citations


def format_citations_block(citations: list[Citation]) -> str:
    lines = ["\nReferences:"]
    for i, c in enumerate(citations, start=1):
        section_str = f" | Section: {c.section}" if c.section else ""
        page_str = f" | Page: {c.page}" if c.page else ""
        lines.append(f"  [{i}] {c.source}{section_str}{page_str}")
    return "\n".join(lines)
