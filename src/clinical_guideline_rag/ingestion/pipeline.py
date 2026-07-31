from pathlib import Path
from .parser import parse_pdf
from .chunker import chunk_pdf
from .store import get_client, index_chunks, list_indexed_sources, delete_source


def ingest(path: str, persist_dir: str = "data/chromadb") -> dict:
    pdf_path = Path(path)
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {path}")

    sources = []
    if pdf_path.is_file() and pdf_path.suffix.lower() == ".pdf":
        sources.append(pdf_path)
    elif pdf_path.is_dir():
        sources.extend(sorted(pdf_path.glob("*.pdf")))

    if not sources:
        raise ValueError(f"No PDFs found at: {path}")

    client = get_client(persist_dir)
    results = []
    for src in sources:
        parsed = parse_pdf(str(src))
        chunks = chunk_pdf(parsed)
        index_chunks(chunks, client)
        results.append({
            "source": parsed.source,
            "chunks": len(chunks),
            "sections": len(parsed.sections),
            "tables": len(parsed.tables),
        })
    return {"ingested": results, "persist_dir": persist_dir}


def rebuild(persist_dir: str = "data/chromadb") -> None:
    import shutil
    db_path = Path(persist_dir)
    if db_path.exists():
        shutil.rmtree(db_path)


def stats(persist_dir: str = "data/chromadb") -> dict:
    client = get_client(persist_dir)
    sources = list_indexed_sources(client)
    total_chunks = 0
    for s in sources:
        coll = client.get_collection(f"guideline_{s}")
        total_chunks += coll.count()
    return {
        "sources": sources,
        "total_chunks": total_chunks,
    }
