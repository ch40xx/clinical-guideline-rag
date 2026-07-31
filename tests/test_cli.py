import pytest
from click.testing import CliRunner
from src.clinical_guideline_rag.cli.app import main


@pytest.fixture
def runner():
    return CliRunner()


def test_ask_help(runner):
    result = runner.invoke(main, ["ask", "--help"])
    assert result.exit_code == 0
    assert "question" in result.output


def test_ingest_help(runner):
    result = runner.invoke(main, ["ingest", "--help"])
    assert result.exit_code == 0


def test_ingest_nonexistent_file(runner):
    result = runner.invoke(main, ["ingest", "nonexistent.pdf"])
    assert result.exit_code != 0


def test_list_empty(runner):
    result = runner.invoke(main, ["list", "--persist-dir", "/tmp/nonexistent_cli_test"])
    assert result.exit_code == 0


def test_list_no_indexed(runner):
    result = runner.invoke(main, ["list", "--persist-dir", "/tmp/nonexistent_cli_test"])
    assert "No guidelines indexed yet" in result.output or result.exit_code == 0


def test_stats_empty(runner):
    result = runner.invoke(main, ["stats", "--persist-dir", "/tmp/nonexistent_cli_test"])
    assert result.exit_code == 0
