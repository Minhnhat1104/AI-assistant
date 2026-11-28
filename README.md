# OptiSigns Support Scraper -> Markdown

Python script to ingest articles from [support.optisigns.com](https://support.optisigns.com) via the Zendesk Help Center API and normalize each article into clean Markdown (`<slug>.md`).

## Features

- Fetches published articles via the Zendesk Help Center API (`>= 30` articles; default `50`, or `--limit 0` for all).
- Strips scripts, styles, navigation/ad boilerplate, and noisy WYSIWYG wrappers (`<span>`, `<font>`, empty anchors).
- Preserves ATX headings (`#`, `##`, `###`), relative/anchor links, tables, images, and fenced code blocks (` ``` `).
- Saves each article to `output/<slug>.md` with YAML metadata frontmatter (`id`, `title`, `url`, `section_id`, `updated_at`, `labels`).

## Setup (Bash)

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Usage

```bash
# Fetch 50 articles (default) into ./output/
python scraper.py

# Fetch a custom number of articles (e.g., 30)
python scraper.py --limit 30

# Fetch all available articles into a custom directory
python scraper.py --limit 0 --output-dir articles
```

## Chunking Strategy

- **Upload unit:** Whole normalized `.md` articles are uploaded to the OpenAI Vector Store via API (1 file = 1 article), allowing OpenAI to handle server-side chunking/embedding and keeping daily delta updates (add/update/delete) simple per file.
- **Strategy:** `static` chunking with `max_chunk_size_tokens = 600` and `chunk_overlap_tokens = 120` (20% overlap).
- **Why:** OptiSigns Help Center articles are structured as step-by-step guides; 600 tokens fits 1–2 complete steps per chunk for tighter retrieval precision than OpenAI's `auto` default (`800 / 400`), while 20% overlap preserves heading/step continuity without bloating storage and lets the uploader accurately log embedded chunk counts via `tiktoken`.
