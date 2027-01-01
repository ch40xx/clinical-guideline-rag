import fitz
from pathlib import Path
from dataclasses import dataclass, field


@dataclass
class ParsedSection:
    heading: str
    level: int
    text: str
    page_start: int
    page_end: int


@dataclass
class ParsedTable:
    caption: str
    page: int
    headers: list[str]
    rows: list[list[str]]


@dataclass
class ParsedPDF:
    source: str
    sections: list[ParsedSection] = field(default_factory=list)
    tables: list[ParsedTable] = field(default_factory=list)


def parse_pdf(path: str | Path) -> ParsedPDF:
    doc = fitz.open(str(path))
    pdf = ParsedPDF(source=Path(path).stem)

    current_section = ParsedSection(heading="", level=0, text="", page_start=0, page_end=0)

    for page_num, page in enumerate(doc, start=1):
        blocks = page.get_text("dict")["blocks"]
        for block in blocks:
            if block["type"] == 0:  # text block
                for line in block["lines"]:
                    spans = [s for s in line["spans"] if s["text"].strip()]
                    if not spans:
                        continue
                    text = "".join(s["text"] for s in line["spans"]).strip()
                    font_size = max(s["size"] for s in spans)
                    is_bold = all(s["flags"] & fitz.TEXT_FONT_BOLD for s in spans)

                    if _is_heading(font_size, is_bold, text):
                        if current_section.heading or current_section.text.strip():
                            current_section.page_end = page_num
                            pdf.sections.append(current_section)
                        level = _heading_level(font_size)
                        current_section = ParsedSection(
                            heading=text, level=level, text="", page_start=page_num, page_end=page_num
                        )
                    else:
                        current_section.text += text + " "

        # extract tables
        tables = page.find_tables()
        for table in tables:
            data = table.extract()
            if not data or len(data) < 2:
                continue
            headers = data[0]
            rows = data[1:]
            pdf.tables.append(
                ParsedTable(
                    caption=f"Table on page {page_num}",
                    page=page_num,
                    headers=headers,
                    rows=rows,
                )
            )

    if current_section.heading or current_section.text.strip():
        current_section.page_end = doc.page_count
        pdf.sections.append(current_section)

    doc.close()
    return pdf


def _is_heading(font_size: float, is_bold: bool, text: str) -> bool:
    return (font_size > 14 or is_bold) and len(text) < 200 and text


def _heading_level(font_size: float) -> int:
    if font_size >= 20:
        return 1
    elif font_size >= 16:
        return 2
    return 3
