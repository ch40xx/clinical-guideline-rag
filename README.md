# Clinical Guideline RAG Bot

Answer physician queries with citations from PDF clinical guidelines, powered by a local LLM on your GPU.

## Requirements

- **GPU**: NVIDIA RTX 5060 Ti (16GB GDDR7) or equivalent with ≥12GB VRAM
- **Python**: ≥3.11
- **Ollama**: installed with [Phi-4 14B Q4_K_M](https://ollama.com/library/phi4:14b-q4_K_M)

## Quick start

```bash
# Install Ollama and pull the model
curl -fsSL https://ollama.com/install.sh | sh
ollama pull phi4:14b-q4_K_M

# Set up Python environment
python3 -m venv .venv
source .venv/bin/activate
pip install -e .

# Ingest PDFs
clinical-rag ingest pdfs/

# Ask a question
clinical-rag ask "What is the first-line anticoagulant for non-valvular atrial fibrillation?"
```

## Commands

| Command | Description |
|---|---|
| `clinical-rag ask <query>` | Answer a question with citations |
| `clinical-rag ingest <path>` | Ingest PDF(s) from file or directory |
| `clinical-rag list` | List indexed guidelines |
| `clinical-rag stats` | Show ingestion statistics |
| `clinical-rag eval` | Run evaluation suite (70% auto, 30% manual) |

## Architecture

```
PDF → parser (PyMuPDF) → chunker (section-aware, 1000 chars)
    → table row extractor → embedder (bge-large-en-v1.5)
    → ChromaDB

Query → embed → hybrid search (0.7 dense + 0.3 BM25)
    → cross-encoder reranker → prompt builder
    → Ollama (Phi-4 14B) → answer + citations
```

### GPU VRAM budget (RTX 5060 Ti, 16GB)

| Component | VRAM |
|---|---|
| Phi-4 14B (Q4_K_M) | ~9GB |
| Embeddings (bge-large-en-v1.5) | ~1.3GB |
| Cross-encoder reranker | ~0.5GB |
| Token/context buffer | ~2GB |
| **Total** | **~13GB** |
| Headroom | ~3GB |

## Configuration

Environment variables:

| Variable | Default | Description |
|---|---|---|
| `CLINICAL_RAG_PROVIDER` | `ollama` | LLM provider: `ollama` or `openrouter` |
| `CLINICAL_RAG_MODEL` | `phi4:14b-q4_K_M` | Ollama model name |
| `OLLAMA_HOST` | `http://localhost:11434` | Ollama server address |
| `OPENROUTER_API_KEY` | — | OpenRouter API key (required for openrouter provider) |
| `OPENROUTER_MODEL` | `anthropic/claude-3.5-sonnet` | OpenRouter model name |
| `OPENROUTER_BASE_URL` | `https://openrouter.ai/api/v1` | OpenRouter API base URL |

To use OpenRouter instead of local Ollama:

```bash
export CLINICAL_RAG_PROVIDER=openrouter
export OPENROUTER_API_KEY=sk-or-v1-...
clinical-rag ask "What is the first-line anticoagulant for non-valvular atrial fibrillation?"
```

Or pass `--provider openrouter` per-command. The `--model` flag overrides the provider's default model.

## Evaluation

The eval suite in `eval/queries.json` contains 10 golden Q&A pairs.
Run `clinical-rag eval` to execute:

- **70% auto-checked**: verifies expected sources/sections appear in citations
- **30% manual review**: interactively compare bot answer with reference answer

Flags:
- `--all-auto` — skip manual review
- `--all-manual` — review all queries
- `--seed N` — reproducible shuffle

## Spec-driven development

Specs live in `specs/` and describe acceptance criteria for each component:

| Spec | Area |
|---|---|
| `00-ingestion.md` | PDF parsing, chunking, embedding, storage |
| `01-retrieval.md` | Hybrid search + cross-encoder reranking |
| `02-generation.md` | Prompt building, LLM call, citation formatting |
| `03-cli.md` | CLI commands, exit codes, error handling |

Tests (`tests/`) encode these criteria and must pass before the corresponding feature is considered done.

## Project structure

```
clinical-guideline-rag/
├── README.md
├── pyproject.toml
├── specs/             # Acceptance criteria
├── eval/              # Golden Q&A pairs
├── tests/             # Pytest suite
│   └── fixtures/      # Sample PDF for testing
├── src/
│   ├── ingestion/     # PDF parser, chunker, embedder, store
│   ├── retrieval/     # Hybrid search + reranker
│   ├── generation/    # Prompt builder, LLM client, citations
│   └── cli/           # CLI commands
├── pdfs/              # Place guideline PDFs here
└── data/              # ChromaDB persistence (auto-created)
```
