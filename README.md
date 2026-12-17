# Course Notes RAG

[![CI](https://github.com/Kabha1/course-notes-rag/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Kabha1/course-notes-rag/actions/workflows/ci.yml)

Ask questions about your own lecture notes and get answers that come only from your files, with sources.

Built with Python, Chroma (vector database), Claude or Ollama (LLM) and Streamlit, packaged with Docker
and tested with GitHub Actions.

## How it works

```
 your notes (PDF / MD / TXT)
        │  ingest: read → split into chunks → embed
        ▼
 Chroma vector database  (saved to disk)
        │  retrieve: find the chunks closest in meaning to the question
        ▼
 prompt = question + top chunks
        │  generate
        ▼
 LLM (Claude or Ollama) → answer with [1] [2] source references
```

| File | What it does |
|---|---|
| `app/ingest.py` | Reads PDFs and text, splits them into overlapping chunks tagged with the file's title, stores them in Chroma |
| `app/store.py` | Opens the persistent Chroma collection |
| `app/rag.py` | Retrieves the top chunks and builds the prompt |
| `app/llm.py` | Talks to Claude (API key) or Ollama (free, local) |
| `streamlit_app.py` | Web UI: upload notes, ask questions, see sources |
| `tests/` | Unit tests (no API key or model download needed) |

## Run it locally

```bash
git clone https://github.com/Kabha1/course-notes-rag.git && cd course-notes-rag
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env          # then put your ANTHROPIC_API_KEY in .env

python -m app.ingest data/notes   # index the notes folder
streamlit run streamlit_app.py    # open http://localhost:8501
```

The first run downloads a small embedding model (about 80 MB) automatically.

### Free option: Ollama instead of an API key

Install [Ollama](https://ollama.com), run `ollama pull llama3.2`, and set `LLM_PROVIDER=ollama` in `.env`.

## Run it with Docker

```bash
cp .env.example .env   # fill in your key
docker compose up --build
```

Open http://localhost:8501. The index is kept in a Docker volume, so it survives restarts.
Using Ollama on your computer from inside Docker? Set `OLLAMA_URL=http://host.docker.internal:11434`.

## CI/CD

Every push and pull request runs GitHub Actions (`.github/workflows/ci.yml`):

1. `ruff check` and `ruff format --check` (lint and formatting)
2. `pytest` (unit tests)
3. `docker build` (only if the tests pass)

## Run the tests

```bash
pip install -r requirements-dev.txt
ruff check . && pytest -q
```

## Settings (`.env`)

| Variable | Default | Meaning |
|---|---|---|
| `LLM_PROVIDER` | `anthropic` | `anthropic` or `ollama` |
| `ANTHROPIC_MODEL` | `claude-sonnet-5-5` | Claude model |
| `OLLAMA_MODEL` | `llama3.2` | Ollama model |
| `CHUNK_SIZE` / `CHUNK_OVERLAP` | `800` / `150` | Chunk length and overlap, in characters |
| `TOP_K` | `4` | How many chunks are sent to the LLM |
| `RAG_DB_PATH` | `./chroma_db` | Where the index is stored |

## Author

Mohammed Kabha

- GitHub: <https://github.com/Kabha1>
- LinkedIn: <https://www.linkedin.com/in/muhammad-kabha-7b0a19421>
