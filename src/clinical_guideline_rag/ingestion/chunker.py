from dataclasses import dataclass, field
from .parser import ParsedPDF, ParsedSection, ParsedTable


@dataclass
class Chunk:
    text: str
    source: str
    section: str
    page_start: int
    page_end: int
    chunk_type: str = "text"  # "text" or "table_row"
    table_caption: str | None = None
    table_row_idx: int | None = None
    table_headers: list[str] | None = None


CHUNK_SIZE = 1000
CHUNK_OVERLAP = 150


def chunk_pdf(pdf: ParsedPDF) -> list[Chunk]:
    chunks: list[Chunk] = []
    section_path: list[ParsedSection] = []

    for section in pdf.sections:
        _update_section_path(section_path, section)
        full_path = " | ".join(s.heading for s in section_path)

        # split section text into chunks
        # a heading with nothing under it may be a one-line warning, so keep it as text
        text_chunks = _split_text(section.text if section.text.strip() else section.heading)
        for i, t in enumerate(text_chunks):
            if not t.strip():
                continue
            chunks.append(
                Chunk(
                    text=t.strip(),
                    source=pdf.source,
                    section=full_path,
                    page_start=section.page_start,
                    page_end=section.page_end,
                )
            )

    # table row chunks
    for table in pdf.tables:
        for i, row in enumerate(table.rows):
            row_text = _format_row(row, table.headers)
            chunks.append(
                Chunk(
                    text=row_text,
                    source=pdf.source,
                    section=table.caption,
                    page_start=table.page,
                    page_end=table.page,
                    chunk_type="table_row",
                    table_caption=table.caption,
                    table_row_idx=i,
                    table_headers=table.headers,
                )
            )

    return chunks


def _update_section_path(section_path: list[ParsedSection], section: ParsedSection) -> None:
    while section_path and section_path[-1].level >= section.level:
        section_path.pop()
    if section.heading:  # text before the first heading has none
        section_path.append(section)


def _split_text(text: str) -> list[str]:
    if len(text) <= CHUNK_SIZE:
        return [text]
    chunks = []
    start = 0
    while start < len(text):
        end = start + CHUNK_SIZE
        if end >= len(text):
            chunks.append(text[start:])
            break
        # try to break at a sentence boundary
        break_at = text.rfind(". ", start, end)
        if break_at == -1 or break_at < start + CHUNK_SIZE // 2:
            break_at = text.rfind(" ", start, end)
        if break_at == -1 or break_at < start + CHUNK_SIZE // 2:
            break_at = end
        else:
            break_at += 1
        chunks.append(text[start:break_at])
        start = max(break_at - CHUNK_OVERLAP, start + 1)
    return chunks


def _format_row(row: list[str], headers: list[str] | None) -> str:
    if headers and len(headers) == len(row):
        parts = []
        for h, v in zip(headers, row):
            if v and v.strip():
                parts.append(f"{h}: {v.strip()}")
        return " | ".join(parts)
    return " | ".join(v.strip() for v in row if v and v.strip())
