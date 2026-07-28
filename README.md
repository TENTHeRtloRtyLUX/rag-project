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
indexing/               dense (Chroma + Gemini embeddings) + sparse (BM25)
retrieval/              RRF fusion of dense+sparse, then cross-encoder rerank
generation/             grounded prompt -> Gemini -> citation verification -> confidence scoring
eval/                   50-question golden Q&A set + automated metrics + chunking strategy comparison
api/                    FastAPI service (POST /v1/ask, GET /v1/documents, POST /v1/ingest)
dashboard/              Streamlit UI on top of the API
```

## Tech stack (free-tier substitutions)

The original spec called for OpenAI embeddings/LLM and a hosted
cross-encoder. Everything here uses free alternatives instead:

| Component | Used here | Why |
|---|---|---|
| LLM | Gemini (`gemini-flash-lite-latest`) | Free tier, no local compute needed |
| Dense embeddings | Gemini (`gemini-embedding-2-preview`) | Free tier |
| Chunking/dedup embeddings | local `sentence-transformers` (`all-MiniLM-L6-v2`) | Runs once per corpus at index time -- kept off Gemini's free-tier quota deliberately |
| Sparse search | `rank_bm25` | Fully local, no API |
| Reranker | local cross-encoder (`cross-encoder/ms-marco-MiniLM-L-6-v2`) | Free, no rate limit, since it runs on every query's top-20 candidates |
| Vector store | ChromaDB (on-disk, persisted) | Free, local |

## Setup

```bash
python -m venv venv
venv\Scripts\activate          # Windows
pip install -r requirements.txt
```

Create a `.env` file at the project root:
```
GOOGLE_API_KEY=your-key-here
```
(Get a free key from https://aistudio.google.com/apikey)

## Running the pipeline, phase by phase

```bash
# Phase 1: ingestion (no API key needed)
python ingestion/chunking.py
python ingestion/dedup.py

# Phase 2: indexing + hybrid retrieval
python indexing/sparse_index.py     # no API key needed
python indexing/dense_index.py      # needs GOOGLE_API_KEY
python retrieval/hybrid_search.py   # full retrieval pipeline

# Phase 3: generation
python generation/generate.py

# Phase 4: evaluation
python eval/metrics.py              # runs the 50-question golden set; saves progress
                                     # incrementally and resumes on rerun if interrupted
                                     # by a Gemini quota limit (see Known limitations below)
python eval/compare_chunking.py     # WARNING: re-embeds the corpus 3x + runs
                                     # the full eval suite 3x. Very likely to hit
                                     # Gemini's free-tier daily quota on a full run.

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

- **Gemini free-tier quotas are real and will bite you.** There are two
  separate limits to know about: a **per-minute** cap (~15 requests/min
  for `gemini-flash-lite-latest`) and a **per-day** cap (500 requests/day
  for that model). `generation/llm_utils.py`'s `invoke_with_retry()`
  automatically retries and waits out per-minute limits, but a per-day
  exhaustion can't be waited out in the same run -- you have to wait for
  the daily reset. `eval/metrics.py` saves progress after every single
  question and skips already-completed ones on a rerun, specifically so
  a quota hit mid-run doesn't cost you a full re-run from scratch. As of
  this writing, neither `eval/metrics.py` nor `eval/compare_chunking.py`
  has completed a full, uninterrupted run yet -- both have hit the daily
  quota partway through. This is expected to resolve itself once quota
  resets and the run is simply repeated, not something to debug further.
- **`hub.pull`-style prompt tuning wasn't done here** -- the grounded
  generation prompt in `generation/prompts.py` is hand-written for
  Gemini, not ported from an OpenAI-tuned template, so wording may need
  iteration once you've seen real outputs.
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
- **Docker is confirmed working end-to-end** -- both the API and dashboard
  containers build and run correctly together, with the dashboard
  correctly reaching the API via Docker's internal service-name DNS
  (`http://api:8000`). One real gap surfaced *because* of testing this:
  `langchain-community` and `requests` were installed locally by hand at
  some point and silently never added to `requirements.txt` -- a clean
  Docker build (which installs from `requirements.txt` alone, unlike a
  long-lived local venv) caught this immediately. Worth remembering:
  Docker's clean-room install is a good way to catch "works on my
  machine" gaps even if you never plan to actually deploy via Docker.