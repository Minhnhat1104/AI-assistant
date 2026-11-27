# OptiSigns Support Scraper -> Markdown

Python script to ingest articles from [support.optisigns.com](https://support.optisigns.com) via the Zendesk Help Center API and normalize each article into clean Markdown (`<slug>.md`).

## Features

- Fetches published articles via the Zendesk Help Center API (`>= 30` articles; default `50`, or `--limit 0` for all).
- Strips scripts, styles, navigation/ad boilerplate, and noisy WYSIWYG wrappers (`<span>`, `<font>`, empty anchors).
- Preserves ATX headings (`#`, `##`, `###`), relative/anchor links, tables, images, and fenced code blocks (` ``` `).
- Saves each article to `output/<slug>.md` with YAML metadata frontmatter (`id`, `title`, `url`, `section_id`, `updated_at`, `labels`).

## Setup

### Windows (PowerShell)
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### macOS / Linux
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
