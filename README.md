# Nimbus Internal Docs RAG

A hybrid-search Retrieval-Augmented Generation system: ingests internal
documentation (markdown, text, HTML, PDF), indexes it with both dense
(semantic) and sparse (keyword) search, fuses and reranks results, and
generates grounded answers with inline citations, citation verification,
and a composite confidence score.

Built as a from-scratch implementation of a production-shaped RAG
architecture, using entirely free/local tooling (see "Tech stack" below).

## Architecture

```
data/raw/              synthetic sample corpus (12 docs, 4 formats, deliberately cross-referencing each other)
ingestion/              load -> chunk -> deduplicate
indexing/               dense (Chroma + local embeddings) + sparse (BM25)
retrieval/              RRF fusion of dense+sparse, then cross-encoder rerank
generation/             grounded prompt -> Ollama -> citation verification -> confidence scoring
eval/                   50-question golden Q&A set + automated metrics + chunking strategy comparison
api/                    FastAPI service (POST /v1/ask, GET /v1/documents, POST /v1/ingest)
dashboard/              Streamlit UI on top of the API
```

## Tech stack (free-tier substitutions)

The original spec called for OpenAI embeddings/LLM and a hosted
cross-encoder. Everything here uses local/free alternatives instead:

| Component | Used here | Why |
|---|---|---|
| LLM | Ollama (`qwen2.5:7b-instruct`) | Local inference, no hosted API |
| Dense embeddings | local `sentence-transformers` (`BAAI/bge-small-en-v1.5`) | Runs locally at index time |
| Chunking/dedup embeddings | local `sentence-transformers` (`all-MiniLM-L6-v2`) | Runs once per corpus at index time |
| Sparse search | `rank_bm25` | Fully local, no API |
| Reranker | local cross-encoder (`cross-encoder/ms-marco-MiniLM-L-6-v2`) | Local and unmetered |
| Vector store | ChromaDB (on-disk, persisted) | Free, local |

## Setup

```bash
python -m venv venv
venv\Scripts\activate          # Windows
pip install -r requirements.txt
```

Create a `.env` file at the project root:
```
LLM_PROVIDER=ollama
LLM_MODEL=qwen2.5:7b-instruct
EMBEDDING_PROVIDER=hf
EMBEDDING_MODEL=BAAI/bge-small-en-v1.5
OLLAMA_BASE_URL=http://host.docker.internal:11434
```

## Running the pipeline, phase by phase

```bash
# Phase 1: ingestion (no API key needed)
python ingestion/chunking.py
python ingestion/dedup.py

# Phase 2: indexing + hybrid retrieval
python indexing/sparse_index.py     # no API key needed
python indexing/dense_index.py      # first run downloads the local embedding model
python retrieval/hybrid_search.py   # full retrieval pipeline

# Phase 3: generation
python generation/generate.py

# Phase 4: evaluation
python eval/metrics.py              # runs the 50-question golden set and writes eval/eval_results.json
python eval/compare_chunking.py     # WARNING: re-embeds the corpus 3x + runs the full eval suite 3x

# Phase 5: API + dashboard
uvicorn api.main:app --reload
# in a second terminal:
streamlit run dashboard/app.py
```

Or with Docker:
```bash
docker-compose up --build
```
API on `localhost:8000` (docs at `/docs`), dashboard on `localhost:8501`.

## Known limitations / tradeoffs

- **Local models trade money for hardware.** Ollama and sentence-transformers
  avoid API quotas, but the first response can be slow while models load
  and RAM/CPU usage is higher than a hosted API.
- **`generation/prompts.py` is still hand-written.** The grounded prompt
  works, but may need iteration after you review more real outputs.
- **`api/main.py`'s `/v1/ingest` endpoint takes a server-side filepath**,
  not a file upload -- fine for local development, not something to
  expose publicly as-is.
- **BM25's tokenizer is intentionally simple** (lowercase + word-splitting,
  no stemming) -- adequate for this corpus's vocabulary, may need
  revisiting for docs with heavy inflection or non-English content.
- **The cross-encoder's `rerank_score` is an unbounded logit**, not a
  0-1 probability -- `generation/confidence.py` squashes it through a
  sigmoid for the composite confidence score, but the raw number itself
  shouldn't be read as a percentage.
- **Docker needs access to the host Ollama service.** The API container
  should point `OLLAMA_BASE_URL` at `http://host.docker.internal:11434`
  so it can reach the model running on Windows.

## Docker notes

If you run the stack with Docker, keep Ollama running on Windows and use
the host bridge URL above. Then:

```bash
docker compose up --build
```

API: `http://localhost:8000/docs`

Dashboard: `http://localhost:8501`