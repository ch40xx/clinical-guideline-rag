from importlib.metadata import entry_points

import src.clinical_guideline_rag.ingestion.store as store
from src.clinical_guideline_rag.ingestion.pipeline import ingest, stats


def test_ingest_into_a_new_database_and_again(sample_pdf, temp_db, monkeypatch):
    monkeypatch.setattr(store, "embed_texts", lambda texts: [[1.0, float(i)] for i, _ in enumerate(texts)])
    first = ingest(sample_pdf, persist_dir=temp_db)["ingested"][0]["chunks"]
    assert first > 0
    ingest(sample_pdf, persist_dir=temp_db)
    assert stats(temp_db)["total_chunks"] == first  # replaced, not added twice


def test_installed_command_loads():
    (command,) = entry_points(group="console_scripts", name="clinical-rag")
    assert callable(command.load())
