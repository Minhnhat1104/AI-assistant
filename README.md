# OptiSigns Support Scraper & Vector Store Loader

Python pipeline that scrapes [support.optisigns.com](https://support.optisigns.com) into clean Markdown and uploads articles via the OpenAI Vector Store API for OptiBot.

## Features

- **Scraper (`scraper.py`):** Fetches published articles via the Zendesk Help Center API (`--limit 0` for all 396 articles), strips nav/ad noise, preserves headings/links/code blocks, and writes `output/<slug>.md` with YAML frontmatter and `Article URL:`.
- **Uploader (`uploader.py`):** Creates or reuses an OpenAI Vector Store via API, uploads Markdown files in batches with `static` chunking, and logs embedded file and chunk counts.

## Setup (Bash)

```bash
cp .env.sample .env   # Fill in OPENAI_API_KEY
uv sync
```

## Usage

```bash
# 1. Scrape articles to ./output/ (default: 50, or 0 for all)
uv run scraper.py --limit 0

# 2. Upload Markdown articles to OpenAI Vector Store via API
uv run uploader.py
```

Sample upload log:
```text
Created Vector Store: vs_6b0a68a1c1788191b7df82537c5e9bbc (OptiSigns Support KB)
Embedded summary: files=396/396 (failed=0), chunks=1492, tokens=673,664, strategy=static(600/120)
```

## Chunking Strategy

- **Upload unit:** Whole normalized `.md` articles (1 file = 1 article) so OpenAI handles server-side chunking/embedding and daily delta sync stays file-level.
- **Strategy:** `static` chunking with `max_chunk_size_tokens = 600` and `chunk_overlap_tokens = 120` (20% overlap).
- **Why:** OptiSigns articles are step-by-step guides; 600 tokens keeps 1–2 complete steps per chunk for tighter retrieval precision than OpenAI's `auto` default (`800 / 400`), while 20% overlap preserves continuity without doubling storage and lets `uploader.py` accurately log chunk counts via `tiktoken`.

## Assistant Sanity Check

Tested in OpenAI Playground (`gpt-6-luna` + File Search on Vector Store `vs_6b0a68a1c1788191b7df82537c5e9bbc`, Web Search off):

![OptiBot answering "How do I add a YouTube video?" with Article URL citation](docs/optibot-sanity-check.png)

![File search connected to OptiSigns Support KB Vector Store](docs/optibot-vector-store.png)
