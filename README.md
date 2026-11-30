# OptiBot Mini-Clone (KB Scraper, Vector Store Loader & Daily Sync)

Automated pipeline that scrapes [support.optisigns.com](https://support.optisigns.com) into normalized Markdown, syncs only new/updated articles to an OpenAI Vector Store via API, and runs daily via Docker.

## Run with Docker

```bash
# Runs once and exits 0 (accepts API_KEY or OPENAI_API_KEY)
docker build -t optibot-sync .
docker run --rm -e API_KEY="$OPENAI_API_KEY" optibot-sync main.py
```

## Setup & Run Locally (Bash / uv)

```bash
cp .env.sample .env   # Set OPENAI_API_KEY (OPENAI_VECTOR_STORE_ID is optional)
uv sync

# Full pipeline: scrape all articles + delta sync to Vector Store
uv run main.py

# Or run each step individually
uv run scraper.py --limit 0
uv run uploader.py
```

## Chunking & Delta Sync Strategy

- **Chunking:** Whole `.md` articles (1 file = 1 article) are uploaded via API with `static` chunking (`max_chunk_size_tokens = 600`, `chunk_overlap_tokens = 120`, 20% overlap). 600 tokens fits 1–2 complete Help Center steps for tighter retrieval than OpenAI's `auto` (`800 / 400`), while `tiktoken` logs embedded chunk counts.
- **Stateless Delta Sync:** Each Vector Store file stores `{"filename", "sha256"}` in its OpenAI `attributes`. On every run, `main.py` re-scrapes, hashes each article, and uploads only `added` or `updated` files (replacing the old file ID), skipping unchanged ones — no external database needed.

Sample daily sync log:
```text
Scraped 396 articles to /app/output
Found existing Vector Store: vs_6b0a68a1c1788191b7df82537c5e9bbc (OptiSigns Support KB)
Delta summary: added=0, updated=0, skipped=396
Embedded summary: uploaded_files=0, uploaded_chunks=0, total_files=396, total_chunks=1492, strategy=static(600/120)
```

## Daily Job Deployment & Logs

Scheduled daily at `02:00 UTC` via GitHub Actions (`.github/workflows/daily-sync.yml`), which builds the `Dockerfile`, runs `docker run --rm ... optibot-sync main.py`, and archives `sync.log` as a run artifact:

- **Daily Job Logs & Artifacts:** https://github.com/Minhnhat1104/AI-assistant/actions/workflows/daily-sync.yml

## Assistant Sanity Check

Tested in OpenAI Playground (`gpt-6-luna` + File Search on Vector Store `vs_6b0a68a1c1788191b7df82537c5e9bbc`, Web Search off):

![OptiBot answering "How do I add a YouTube video?" with Article URL citation](docs/optibot-sanity-check.png)

![File search connected to OptiSigns Support KB Vector Store](docs/optibot-vector-store.png)
