import random
import click
import json
import sys
from pathlib import Path
from rich.console import Console
from rich.table import Table

from ..ingestion.pipeline import ingest as ingest_pipeline, rebuild, stats
from ..retrieval.search import retrieve
from ..retrieval.reranker import rerank
from ..generation.prompts import build_prompt
from ..generation.llm_client import generate
from ..generation.citations import extract_citations, format_citations_block

console = Console()


@click.group()
def main():
    """Clinical Guideline RAG — answer physician queries with citations from PDF guidelines."""


@main.command()
@click.argument("query")
@click.option("--top-k", default=5, help="Number of chunks to retrieve")
@click.option("--persist-dir", default="data/chromadb", help="Vector DB path")
@click.option("--model", default=None, help="Model name (overrides CLINICAL_RAG_MODEL or OPENROUTER_MODEL)")
@click.option("--provider", default=None, help="LLM provider: ollama or openrouter (default: CLINICAL_RAG_PROVIDER env or ollama)")
def ask(query: str, top_k: int, persist_dir: str, model: str | None, provider: str | None):
    """Answer a clinical question using retrieved guideline chunks."""
    chunks = retrieve(query, top_k=top_k, persist_dir=persist_dir, rerank_fn=rerank)
    if not chunks:
        console.print("[yellow]No relevant guidelines found. Ingest PDFs first with: clinical-rag ingest <path>[/yellow]")
        sys.exit(2)

    prompt = build_prompt(query, chunks)
    answer = generate(prompt, model=model, provider=provider)
    citations = extract_citations(chunks)

    console.print(f"\n[bold]Q:[/bold] {query}\n")
    console.print(answer)
    refs = format_citations_block(citations)
    console.print(f"\n[dim]{refs}[/dim]")


@main.command()
@click.argument("path")
@click.option("--persist-dir", default="data/chromadb", help="Vector DB path")
def ingest(path: str, persist_dir: str):
    """Ingest PDF(s) from a file or directory."""
    result = ingest_pipeline(path, persist_dir=persist_dir)
    unreadable = False
    for item in result["ingested"]:
        if not item["chunks"]:
            unreadable = True
            console.print(f"  [red]✗[/red] {item['source']}: no readable text found, not added (an older copy, if any, is still there)")
            continue
        console.print(f"  [green]✓[/green] {item['source']}: {item['chunks']} chunks, {item['sections']} sections, {item['tables']} tables")
    console.print(f"\nStored in {result['persist_dir']}")
    if unreadable:
        sys.exit(1)


@main.command()
@click.option("--persist-dir", default="data/chromadb", help="Vector DB path")
def list_cmd(persist_dir: str):
    """List indexed guidelines."""
    s = stats(persist_dir=persist_dir)
    if not s["sources"]:
        console.print("[yellow]No guidelines indexed yet.[/yellow]")
        return
    table = Table(title="Indexed Guidelines")
    table.add_column("Source", style="cyan")
    table.add_column("Chunks", style="green")
    for src in s["sources"]:
        coll = None  # already computed in stats... simplify
        from ..ingestion.store import get_client
        client = get_client(persist_dir)
        coll = client.get_collection(f"guideline_{src}")
        table.add_row(src, str(coll.count()))
    console.print(table)


@main.command()
@click.option("--persist-dir", default="data/chromadb", help="Vector DB path")
def stats_cmd(persist_dir: str):
    """Show ingestion statistics."""
    s = stats(persist_dir=persist_dir)
    console.print(f"[bold]Sources:[/bold] {len(s['sources'])}")
    console.print(f"[bold]Total chunks:[/bold] {s['total_chunks']}")


@main.command()
@click.option("--seed", default=None, type=int, help="Random seed for manual split")
@click.option("--all-manual", is_flag=True, help="Review all queries manually")
@click.option("--all-auto", is_flag=True, help="Skip manual review entirely")
@click.option("--top-k", default=5, help="Chunks to retrieve per query")
@click.option("--persist-dir", default="data/chromadb", help="Vector DB path")
@click.option("--model", default=None, help="Model name (overrides CLINICAL_RAG_MODEL or OPENROUTER_MODEL)")
@click.option("--provider", default=None, help="LLM provider: ollama or openrouter")
def eval_cmd(seed: int | None, all_manual: bool, all_auto: bool, top_k: int, persist_dir: str, model: str | None, provider: str | None):
    """Run the evaluation suite (70% auto, 30% manual)."""
    eval_file = Path(__file__).parents[3] / "eval" / "queries.json"
    if not eval_file.exists():
        console.print("[red]eval/queries.json not found[/red]")
        sys.exit(1)

    queries = json.loads(eval_file.read_text())["queries"]

    if all_manual:
        auto_queries, manual_queries = [], queries
    elif all_auto:
        auto_queries, manual_queries = queries, []
    else:
        rng = random.Random(seed)
        shuffled = list(queries)
        rng.shuffle(shuffled)
        split = int(len(shuffled) * 0.7)
        auto_queries = shuffled[:split]
        manual_queries = shuffled[split:]

    auto_passed = 0
    auto_total = 0
    for q in auto_queries:
        chunks = retrieve(q["question"], top_k=top_k, persist_dir=persist_dir, rerank_fn=rerank)
        expected = q["auto_check"]
        passed = True
        for es in expected.get("expected_sources", []):
            found = any(es in c.get("metadata", c).get("source", "") for c in chunks)
            if not found:
                passed = False
                break
        for esec in expected.get("expected_sections", []):
            found = any(esec in c.get("metadata", c).get("section", "") for c in chunks)
            if not found:
                passed = False
                break
        auto_total += 1
        if passed:
            auto_passed += 1
            console.print(f"  [green]✓[/green] {q['id']}")
        else:
            console.print(f"  [red]✗[/red] {q['id']}  — expected sources not found")

    console.print(f"\n[bold]Auto:[/bold] {auto_passed}/{auto_total} passed")

    manual_accepted = 0
    manual_total = 0
    for q in manual_queries:
        chunks = retrieve(q["question"], top_k=top_k, persist_dir=persist_dir, rerank_fn=rerank)
        prompt = build_prompt(q["question"], chunks)
        answer = generate(prompt, model=model, provider=provider)
        console.print(f"\n[bold]? {q['id']}[/bold]")
        console.print(f"  Q: {q['question']}")
        console.print(f"  Bot: {answer}")
        console.print(f"  Ref: {q['manual_ref']}")
        manual_total += 1
        try:
            response = click.prompt("  ➤ [a]ccept / [r]eject", type=click.Choice(["a", "r"]))
            if response == "a":
                manual_accepted += 1
        except (EOFError, click.Abort):
            console.print("\n[yellow]Manual review interrupted[/yellow]")
            break

    console.print(f"\n[bold]Manual:[/bold] {manual_accepted}/{manual_total} accepted")
    total_passed = auto_passed + manual_accepted
    total = auto_total + manual_total
    console.print(f"\n[bold]Final:[/bold] {total_passed}/{total}")
