import pytest
import tempfile
import shutil
from pathlib import Path

FIXTURE_DIR = Path(__file__).parent / "fixtures"


@pytest.fixture
def sample_pdf() -> str:
    return str(FIXTURE_DIR / "sample.pdf")


@pytest.fixture
def temp_db(tmp_path) -> str:
    return str(tmp_path / "chromadb")
