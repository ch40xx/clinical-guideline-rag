# Clinical guideline RAG

[![check](https://github.com/ch40xx/clinical-guideline-rag/actions/workflows/check.yml/badge.svg)](https://github.com/ch40xx/clinical-guideline-rag/actions/workflows/check.yml)

Ask a question about a folder of clinical guideline PDFs and get an answer that points to the guideline, section and page it came from. Everything runs on your own machine: the search, the re-ranking and the language model (Phi-4 14B through [Ollama](https://ollama.com)) fit together on one 16 GB graphics card.

> **This is a learning project, not a medical device.** Answers can be wrong or incomplete. Always check the guideline itself, and don't use it to make decisions about a patient.

## Contents

- [How it works](#how-it-works)
- [Try it](#try-it)
- [Commands](#commands)
- [Settings](#settings)
- [How well does it work?](#how-well-does-it-work)
- [Troubleshooting](#troubleshooting)
- [For developers](#for-developers)

## How it works

```mermaid
flowchart LR
  P[Guideline PDFs] --> S[split by section] & T[one chunk per table row]
  S & T --> E[embed] --> DB[(ChromaDB)]
  Q[Question] --> H[meaning + keyword search] --> R[re-rank] --> L[Phi-4 14B] --> A[answer + citations]
  DB --> H
```

1. **Read.** Each PDF is split at its headings, so every piece keeps its section and page.
2. **Keep tables usable.** Each table row becomes its own piece with the column names attached ("Drug: Apixaban | Dose: 5mg BID"), so a dose isn't separated from its drug.
3. **Search two ways.** The closest pieces by meaning (`bge-large-en-v1.5`) are scored again with keywords (BM25), at 0.7 and 0.3.
4. **Re-rank.** A second model reads the question next to each piece and keeps the best five.
5. **Answer.** The language model is told to use only those pieces, to cite each claim, and to say so when the guidelines don't cover the question.

### Graphics memory (RTX 5060 Ti, 16 GB)

| Component | VRAM |
|---|---|
| Phi-4 14B (Q4_K_M) | ~9GB |
| Embeddings (bge-large-en-v1.5) | ~1.3GB |
| Cross-encoder reranker | ~0.5GB |
| Token/context buffer | ~2GB |
| **Total** | **~13GB** |
| Headroom | ~3GB |

## Try it

You need Python 3.11 or newer, [Ollama](https://ollama.com/download), and an NVIDIA card with at least 12 GB of memory for the default model. Reading PDFs and searching also work without a graphics card, only slower.

```sh
git clone https://github.com/ch40xx/clinical-guideline-rag.git
cd clinical-guideline-rag
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
ollama pull phi4:14b-q4_K_M
```

The repo has a small made-up guideline to try it with:

```sh
clinical-rag ingest tests/fixtures/sample.pdf
clinical-rag ask "What is first-line for rate control in atrial fibrillation?"
```

The first run downloads the search models (about 1.4 GB). The answer comes with a numbered list of the passages it was given.

For real use, put your own guideline PDFs in `pdfs/` and run `clinical-rag ingest pdfs/`. No guidelines are included, because most are copyrighted. Adding a PDF again replaces the old copy. If a PDF has no readable text (a scan, for example), you get an error and any older copy stays.

## Commands

| Command | What it does |
|---|---|
| `clinical-rag ask "<question>"` | answer a question with citations |
| `clinical-rag ingest <path>` | add one PDF, or every PDF in a folder |
| `clinical-rag list` | list the guidelines you have added |
| `clinical-rag stats` | count guidelines and chunks |
| `clinical-rag eval` | run the test questions |

Add `--help` to any of them for its options.

## Settings

All optional, set as environment variables:

| Variable | Default | Description |
|---|---|---|
| `CLINICAL_RAG_PROVIDER` | `ollama` | LLM provider: `ollama` or `openrouter` |
| `CLINICAL_RAG_MODEL` | `phi4:14b-q4_K_M` | Ollama model name |
| `OLLAMA_HOST` | `http://localhost:11434` | Ollama server address |
| `OPENROUTER_API_KEY` | — | OpenRouter API key (required for openrouter provider) |
| `OPENROUTER_MODEL` | `anthropic/claude-sonnet-5.6` | OpenRouter model name |
| `OPENROUTER_BASE_URL` | `https://openrouter.ai/api/v1` | OpenRouter API base URL |

### Use a hosted model instead of Ollama

This sends your question and the matching passages to [OpenRouter](https://openrouter.ai):

```bash
export CLINICAL_RAG_PROVIDER=openrouter
export OPENROUTER_API_KEY=sk-or-v1-...
clinical-rag ask "What is the first-line anticoagulant for non-valvular atrial fibrillation?"
```

Or pass `--provider openrouter` per-command. The `--model` flag overrides the provider's default model.

## How well does it work?

**There are no published scores yet.** The repo has ten test questions with reference answers in [`eval/queries.json`](eval/queries.json), covering atrial fibrillation, stroke, diabetes, high blood pressure, cholesterol and COPD. Running them needs the real guideline PDFs, with the file names used in that file (for example `ADA_Diabetes_Standards.pdf`).

`clinical-rag eval` checks 70% of the questions automatically, by looking for the expected guideline and section among the passages found. It shows you the other 30% next to the reference answer to accept or reject. Use `--all-auto` or `--all-manual` for one kind only, and `--seed N` to get the same split again.

The automatic part tests the search, not whether the written answer is right.

### Known limits

- **Headings are found by size and bold type.** A guideline laid out differently, or a scanned one with no text in it, won't split properly.
- **The reference list shows every passage the model was given,** including any it didn't use. The numbers in the answer are the ones it cites.
- **Table detection depends on the PDF.** Tables without ruled lines are read as ordinary text. In the sample PDF, that is what happens.
- **Nothing checks the answer against its sources afterwards.** The model is only instructed to stay within them.

## Troubleshooting

| Problem | Fix |
|---|---|
| "No relevant guidelines found" | Add PDFs first with `clinical-rag ingest`, and run commands from the same folder. The database is in `data/`. |
| Can't connect to Ollama | Start it with `ollama serve`, or set `OLLAMA_HOST`. |
| Out of graphics memory | Use a smaller model: `clinical-rag ask --model <name> "..."`. |

## For developers

```sh
pip install -e ".[dev]"
pytest
```

The tests need no graphics card, model download or Ollama. The behaviour of each part was written down first, in [`specs/`](specs/):

| Spec | Part |
|---|---|
| [`00-ingestion.md`](specs/00-ingestion.md) | reading, splitting and storing PDFs |
| [`01-retrieval.md`](specs/01-retrieval.md) | search and re-ranking |
| [`02-generation.md`](specs/02-generation.md) | the prompt, the model call and the citations |
| [`03-cli.md`](specs/03-cli.md) | commands and errors |

The code is in `src/clinical_guideline_rag/`, one folder per part: `ingestion`, `retrieval`, `generation` and `cli`.
