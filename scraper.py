"""Scrape OptiSigns Help Center articles via Zendesk API and convert to clean Markdown."""

from __future__ import annotations

import argparse
import re
import time
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup, Comment, Tag
from markdownify import MarkdownConverter

BASE_API_URL = "https://support.optisigns.com/api/v2/help_center/{locale}/articles.json"
DEFAULT_OUTPUT_DIR = Path("output")
DEFAULT_LIMIT = 50
DEFAULT_LOCALE = "en-us"
USER_AGENT = "OptiSigns-KB-Scraper/1.0 (+https://support.optisigns.com)"

# Tags that represent navigation, chrome, ads, scripts, or non-content clutter.
UNWANTED_TAGS = {
    "script",
    "style",
    "noscript",
    "nav",
    "header",
    "footer",
    "aside",
    "form",
    "button",
    "input",
    "select",
    "textarea",
    "svg",
}

# Class/ID substrings typically associated with navigation, ads, or boilerplate widgets.
UNWANTED_PATTERN = re.compile(
    r"(^|[-_])(nav|navbar|sidebar|breadcrumb|breadcrumbs|ad|ads|advert|banner|"
    r"promo|cookie|consent|social|share|comments?|votes?|article-votes|"
    r"article-footer|recently-viewed|related-articles-sidebar)($|[-_])",
    re.IGNORECASE,
)

# Language classes from Zendesk/WYSIWYG editors that are placeholders rather than real languages.
GENERIC_CODE_LANGS = {"auto", "none", "plaintext", "text", "plain", "nohighlight"}


class CleanMarkdownConverter(MarkdownConverter):
    """Custom Markdown converter preserving headings, relative links, and fenced code blocks."""

    def convert_pre(self, el: Tag, text: str, parent_tags: set[str]) -> str:
        code_tag = el.find("code")
        raw_code = code_tag.get_text() if code_tag else el.get_text()
        raw_code = raw_code.replace("\r\n", "\n").replace("\r", "\n").strip("\n")

        if not raw_code.strip():
            return ""

        lang = ""
        for target in (code_tag, el):
            if target and target.get("class"):
                for cls in target.get("class", []):
                    match = re.match(r"^(?:language|lang)-([a-zA-Z0-9_+-]+)$", cls)
                    if match:
                        candidate = match.group(1).lower()
                        if candidate not in GENERIC_CODE_LANGS:
                            lang = candidate
                        break
            if lang:
                break

        # Choose a fence longer than any backtick run inside the code block.
        fence = "```"
        while fence in raw_code:
            fence += "`"

        return f"\n\n{fence}{lang}\n{raw_code}\n{fence}\n\n"

    def convert_a(self, el: Tag, text: str, parent_tags: set[str]) -> str:
        href = (el.get("href") or "").strip()
        label = " ".join(text.split()).strip()

        if not href:
            return label
        if not label:
            # Skip empty anchor targets like <a name="Section"></a>
            return ""

        title = (el.get("title") or "").strip()
        if title:
            escaped_title = title.replace('"', '\\"')
            return f'[{label}]({href} "{escaped_title}")'
        return f"[{label}]({href})"

    def convert_img(self, el: Tag, text: str, parent_tags: set[str]) -> str:
        src = (el.get("src") or "").strip()
        if not src:
            return ""
        alt = " ".join((el.get("alt") or "").split()).strip()
        return f"![{alt}]({src})"

    def convert_iframe(self, el: Tag, text: str, parent_tags: set[str]) -> str:
        src = (el.get("src") or "").strip()
        if not src:
            return ""
        title = (el.get("title") or "Embedded content").strip()
        return f"\n\n[{title}]({src})\n\n"


def clean_html(html: str) -> str:
    """Remove nav/ads/scripts and normalize messy WYSIWYG HTML before conversion."""
    soup = BeautifulSoup(html, "html.parser")

    # Remove HTML comments
    for comment in soup.find_all(string=lambda s: isinstance(s, Comment)):
        comment.extract()

    # Remove unwanted semantic/script/ad tags
    for tag in soup.find_all(UNWANTED_TAGS):
        tag.decompose()

    # Remove elements whose class or id indicates nav/ads/boilerplate
    for tag in list(soup.find_all(True)):
        if tag.attrs is None:
            continue
        classes = " ".join(tag.get("class", []))
        tag_id = str(tag.get("id", ""))
        role = str(tag.get("role", "")).lower()
        if (
            role in {"navigation", "banner", "complementary", "contentinfo"}
            or UNWANTED_PATTERN.search(classes)
            or UNWANTED_PATTERN.search(tag_id)
        ):
            tag.decompose()

    # Unwrap styling-only <span> and <font> tags to keep headings and links clean
    for tag in soup.find_all(["span", "font"]):
        tag.unwrap()

    # Remove empty anchor bookmarks (<a name="..."></a>) and empty paragraphs
    for a_tag in soup.find_all("a"):
        if not a_tag.get("href") and not a_tag.get_text(strip=True):
            a_tag.decompose()

    for p_tag in soup.find_all("p"):
        if not p_tag.get_text(strip=True) and not p_tag.find(["img", "iframe", "video", "hr"]):
            p_tag.decompose()

    return str(soup)


def normalize_markdown(md: str) -> str:
    """Clean whitespace and blank lines while preserving fenced code blocks verbatim."""
    md = md.replace("\r\n", "\n").replace("\r", "\n").replace("\u00a0", " ")

    lines = md.split("\n")
    result: list[str] = []
    in_code_block = False
    fence_marker = ""

    for line in lines:
        stripped = line.lstrip()
        if not in_code_block:
            fence_match = re.match(r"^(`{3,}|~{3,})", stripped)
            if fence_match:
                in_code_block = True
                fence_marker = fence_match.group(1)[0] * len(fence_match.group(1))
                result.append(line.rstrip())
                continue

            cleaned = line.rstrip()
            # Ensure ATX headings have clean spacing and no stray bold wrapping
            heading_match = re.match(r"^(#{1,6})\s+(.*)$", cleaned)
            if heading_match:
                hashes, heading_text = heading_match.groups()
                heading_text = heading_text.strip()
                if heading_text:
                    result.append(f"{hashes} {heading_text}")
                continue

            result.append(cleaned)
        else:
            result.append(line)
            if stripped.startswith(fence_marker) and stripped.strip(fence_marker[0]).strip() == "":
                in_code_block = False
                fence_marker = ""

    # Collapse runs of 3+ blank lines outside code blocks into a single blank line
    collapsed: list[str] = []
    blank_count = 0
    in_code_block = False
    fence_marker = ""

    for line in result:
        stripped = line.lstrip()
        if not in_code_block:
            fence_match = re.match(r"^(`{3,}|~{3,})", stripped)
            if fence_match:
                in_code_block = True
                fence_marker = fence_match.group(1)[0] * len(fence_match.group(1))
                blank_count = 0
                collapsed.append(line)
                continue

            if line == "":
                blank_count += 1
                if blank_count <= 1:
                    collapsed.append(line)
            else:
                blank_count = 0
                collapsed.append(line)
        else:
            collapsed.append(line)
            if stripped.startswith(fence_marker) and stripped.strip(fence_marker[0]).strip() == "":
                in_code_block = False
                fence_marker = ""

    return "\n".join(collapsed).strip() + "\n"


def html_to_markdown(html: str) -> str:
    """Convert article HTML body to clean, normalized Markdown."""
    cleaned_html = clean_html(html)
    converter = CleanMarkdownConverter(
        heading_style="ATX",
        bullets="-",
        strong_em_symbol="*",
        escape_asterisks=False,
        escape_underscores=False,
    )
    raw_md = converter.convert(cleaned_html)
    return normalize_markdown(raw_md)


def make_slug(article: dict[str, Any]) -> str:
    """Generate a clean filesystem-safe slug from the article URL or title."""
    html_url = article.get("html_url") or ""
    path_part = urlparse(html_url).path.rstrip("/").split("/")[-1]

    # Zendesk URLs look like: 57730354923923-Billing-Purchase-Orders-Invoices
    slug_source = re.sub(r"^\d+-", "", path_part) if path_part else ""
    if not slug_source or slug_source.isdigit():
        slug_source = article.get("title") or str(article.get("id", "article"))

    slug = slug_source.lower()
    slug = re.sub(r"[^a-z0-9]+", "-", slug).strip("-")
    slug = re.sub(r"-{2,}", "-", slug)
    return slug[:100] or f"article-{article.get('id', 'unknown')}"


def yaml_escape(value: str) -> str:
    """Escape a scalar string for safe single-line double-quoted YAML."""
    escaped = value.replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ")
    return f'"{escaped}"'


def format_article_markdown(article: dict[str, Any]) -> str:
    """Build final Markdown document with YAML frontmatter, H1 title, and cleaned body."""
    title = (article.get("title") or "Untitled").strip()
    article_id = article.get("id", "")
    html_url = (article.get("html_url") or "").strip()
    updated_at = (article.get("updated_at") or "").strip()
    section_id = article.get("section_id", "")
    labels = article.get("label_names") or []

    frontmatter_lines = [
        "---",
        f"id: {article_id}",
        f"title: {yaml_escape(title)}",
        f"url: {yaml_escape(html_url)}",
        f"section_id: {section_id}",
        f"updated_at: {yaml_escape(updated_at)}",
    ]
    if labels:
        formatted_labels = ", ".join(yaml_escape(str(label)) for label in labels)
        frontmatter_lines.append(f"labels: [{formatted_labels}]")
    frontmatter_lines.append("---")

    body_md = html_to_markdown(article.get("body") or "")
    frontmatter = "\n".join(frontmatter_lines)
    return f"{frontmatter}\n\n# {title}\n\n{body_md}"


def fetch_articles(
    limit: int = DEFAULT_LIMIT,
    locale: str = DEFAULT_LOCALE,
    per_page: int = 100,
    timeout: int = 30,
) -> list[dict[str, Any]]:
    """Fetch published, non-empty articles from the OptiSigns Zendesk Help Center API."""
    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT, "Accept": "application/json"})

    url: str | None = BASE_API_URL.format(locale=locale)
    params: dict[str, Any] | None = {"per_page": min(per_page, 100)}
    articles: list[dict[str, Any]] = []

    while url:
        for attempt in range(3):
            response = session.get(url, params=params, timeout=timeout)
            if response.status_code == 429:
                retry_after = int(response.headers.get("Retry-After", "5"))
                time.sleep(retry_after)
                continue
            response.raise_for_status()
            break

        payload = response.json()
        page_articles = payload.get("articles", [])

        for article in page_articles:
            if article.get("draft"):
                continue
            if not (article.get("body") or "").strip():
                continue
            articles.append(article)
            if limit > 0 and len(articles) >= limit:
                return articles

        url = payload.get("next_page")
        params = None  # next_page already includes query params

    return articles


def save_articles(articles: list[dict[str, Any]], output_dir: Path) -> list[Path]:
    """Convert and save each article as `<slug>.md` in output_dir."""
    output_dir.mkdir(parents=True, exist_ok=True)
    saved_paths: list[Path] = []
    used_slugs: set[str] = set()

    for article in articles:
        base_slug = make_slug(article)
        slug = base_slug
        if slug in used_slugs:
            slug = f"{base_slug}-{article.get('id', len(used_slugs))}"
        used_slugs.add(slug)

        file_path = output_dir / f"{slug}.md"
        content = format_article_markdown(article)
        file_path.write_text(content, encoding="utf-8")
        saved_paths.append(file_path)

    return saved_paths


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Scrape OptiSigns Help Center articles and convert them to clean Markdown."
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=DEFAULT_LIMIT,
        help="Number of articles to fetch (default: 50; use 0 to fetch all articles).",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_OUTPUT_DIR,
        help="Directory to write <slug>.md files (default: output).",
    )
    parser.add_argument(
        "--locale",
        type=str,
        default=DEFAULT_LOCALE,
        help="Zendesk Help Center locale (default: en-us).",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    print(f"Fetching articles from support.optisigns.com (locale={args.locale}, limit={args.limit or 'all'})...")
    articles = fetch_articles(limit=args.limit, locale=args.locale)
    saved = save_articles(articles, args.output_dir)
    print(f"Saved {len(saved)} Markdown articles to {args.output_dir.resolve()}")


if __name__ == "__main__":
    main()
