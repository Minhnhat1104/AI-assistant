import argparse
import json
import re
import time
from pathlib import Path
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup, Comment, Tag
from markdownify import MarkdownConverter

API_URL = "https://support.optisigns.com/api/v2/help_center/{locale}/articles.json"
DEFAULT_OUTPUT_DIR = Path("output")
DEFAULT_LIMIT = 50
DEFAULT_LOCALE = "en-us"
REQUEST_TIMEOUT = 30
USER_AGENT = "optisigns-kb-scraper/1.0"

STRIP_TAGS = {
    "script", "style", "noscript", "nav", "header", "footer",
    "aside", "form", "button", "input", "select", "textarea", "svg",
}
NOISE_ROLES = {"navigation", "banner", "complementary", "contentinfo"}
NOISE_ATTR_RE = re.compile(
    r"(^|[-_])(nav|navbar|sidebar|breadcrumbs?|ads?|advert|banner|promo|"
    r"cookie|consent|social|share|comments?|votes?|article-votes|"
    r"article-footer|recently-viewed|related-articles-sidebar)($|[-_])",
    re.IGNORECASE,
)

CODE_LANG_RE = re.compile(r"^(?:language|lang)-([a-zA-Z0-9_+-]+)$")
GENERIC_LANGS = {"auto", "none", "plaintext", "text", "plain", "nohighlight"}
FENCE_RE = re.compile(r"^(`{3,}|~{3,})")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$")


def _extract_code_lang(*tags: Tag | None) -> str:
    for tag in tags:
        if not tag:
            continue
        for cls in tag.get("class") or ():
            match = CODE_LANG_RE.match(cls)
            if match:
                lang = match.group(1).lower()
                if lang not in GENERIC_LANGS:
                    return lang
                break
    return ""


class ArticleConverter(MarkdownConverter):
    def convert_pre(self, el: Tag, text: str, parent_tags: set[str]) -> str:
        code_el = el.find("code")
        code = code_el.get_text() if code_el else el.get_text()
        code = code.replace("\r\n", "\n").replace("\r", "\n").strip("\n")
        if not code.strip():
            return ""

        lang = _extract_code_lang(code_el, el)
        fence = "```"
        while fence in code:
            fence += "`"
        return f"\n\n{fence}{lang}\n{code}\n{fence}\n\n"

    def convert_a(self, el: Tag, text: str, parent_tags: set[str]) -> str:
        href = (el.get("href") or "").strip()
        label = " ".join(text.split())
        if not href:
            return label
        if not label:
            return ""

        title = (el.get("title") or "").strip()
        if title:
            escaped = title.replace('"', '\\"')
            return f'[{label}]({href} "{escaped}")'
        return f"[{label}]({href})"

    def convert_img(self, el: Tag, text: str, parent_tags: set[str]) -> str:
        src = (el.get("src") or "").strip()
        if not src:
            return ""
        alt = " ".join((el.get("alt") or "").split())
        return f"![{alt}]({src})"

    def convert_iframe(self, el: Tag, text: str, parent_tags: set[str]) -> str:
        src = (el.get("src") or "").strip()
        if not src:
            return ""
        title = (el.get("title") or "Embedded content").strip()
        return f"\n\n[{title}]({src})\n\n"


def strip_html_noise(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")

    for comment in soup.find_all(string=lambda s: isinstance(s, Comment)):
        comment.extract()

    for tag in soup.find_all(STRIP_TAGS):
        tag.decompose()

    for tag in list(soup.find_all(True)):
        if not tag.attrs:
            continue
        classes = " ".join(tag.get("class") or ())
        tag_id = str(tag.get("id") or "")
        role = str(tag.get("role") or "").lower()
        if role in NOISE_ROLES or NOISE_ATTR_RE.search(classes) or NOISE_ATTR_RE.search(tag_id):
            tag.decompose()

    for tag in soup.find_all(["span", "font"]):
        tag.unwrap()

    for link in soup.find_all("a"):
        if not link.get("href") and not link.get_text(strip=True):
            link.decompose()

    for para in soup.find_all("p"):
        if not para.get_text(strip=True) and not para.find(["img", "iframe", "video", "hr"]):
            para.decompose()

    return str(soup)


def tidy_markdown(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n").replace("\u00a0", " ")
    lines = []
    fence = ""
    blank_count = 0

    for line in text.split("\n"):
        stripped = line.lstrip()

        if fence:
            lines.append(line)
            if stripped.startswith(fence) and not stripped.strip(fence[0]).strip():
                fence = ""
            continue

        fence_match = FENCE_RE.match(stripped)
        if fence_match:
            fence = fence_match.group(1)
            blank_count = 0
            lines.append(line.rstrip())
            continue

        cleaned = line.rstrip()
        heading_match = HEADING_RE.match(cleaned)
        if heading_match:
            hashes, heading = heading_match.groups()
            heading = heading.strip()
            if not heading:
                continue
            cleaned = f"{hashes} {heading}"

        if cleaned == "":
            blank_count += 1
            if blank_count > 1:
                continue
        else:
            blank_count = 0

        lines.append(cleaned)

    return "\n".join(lines).strip() + "\n"


def html_to_markdown(html: str) -> str:
    converter = ArticleConverter(
        heading_style="ATX",
        bullets="-",
        strong_em_symbol="*",
        escape_asterisks=False,
        escape_underscores=False,
    )
    raw_md = converter.convert(strip_html_noise(html))
    return tidy_markdown(raw_md)


def build_slug(article: dict) -> str:
    path_tail = urlparse(article.get("html_url") or "").path.rstrip("/").split("/")[-1]
    # Zendesk article URLs look like "<id>-Article-Title-Here"
    source = re.sub(r"^\d+-", "", path_tail) if path_tail else ""
    if not source or source.isdigit():
        source = article.get("title") or str(article.get("id", "article"))

    slug = re.sub(r"[^a-z0-9]+", "-", source.lower()).strip("-")
    return slug[:100] or f"article-{article.get('id', 'unknown')}"


def _yaml_str(value: str) -> str:
    return json.dumps(value.replace("\n", " "), ensure_ascii=False)


def render_article(article: dict) -> str:
    title = (article.get("title") or "Untitled").strip()
    url = (article.get("html_url") or "").strip()
    updated_at = (article.get("updated_at") or "").strip()
    labels = article.get("label_names") or []

    frontmatter = [
        "---",
        f"id: {article.get('id', '')}",
        f"title: {_yaml_str(title)}",
        f"url: {_yaml_str(url)}",
        f"section_id: {article.get('section_id', '')}",
        f"updated_at: {_yaml_str(updated_at)}",
    ]
    if labels:
        formatted = ", ".join(_yaml_str(str(label)) for label in labels)
        frontmatter.append(f"labels: [{formatted}]")
    frontmatter.append("---")

    body = html_to_markdown(article.get("body") or "")
    url_line = f"Article URL: {url}\n\n" if url else ""
    return "\n".join(frontmatter) + f"\n\n# {title}\n\n{url_line}{body}"


def _get_with_retry(
    session: requests.Session,
    url: str,
    params: dict | None,
    retries: int = 3,
) -> requests.Response:
    for attempt in range(retries):
        response = session.get(url, params=params, timeout=REQUEST_TIMEOUT)
        if response.status_code == 429 and attempt < retries - 1:
            time.sleep(int(response.headers.get("Retry-After", "5")))
            continue
        response.raise_for_status()
        return response
    raise RuntimeError(f"Failed to fetch {url}")


def fetch_articles(limit: int = DEFAULT_LIMIT, locale: str = DEFAULT_LOCALE) -> list[dict]:
    url = API_URL.format(locale=locale)
    params = {"per_page": 100}
    articles = []

    with requests.Session() as session:
        session.headers.update({"User-Agent": USER_AGENT, "Accept": "application/json"})

        while url:
            payload = _get_with_retry(session, url, params).json()
            for article in payload.get("articles", []):
                if article.get("draft") or not (article.get("body") or "").strip():
                    continue
                articles.append(article)
                if limit > 0 and len(articles) >= limit:
                    return articles

            url = payload.get("next_page")
            params = None  # next_page already includes pagination query params

    return articles


def write_articles(articles: list[dict], output_dir: Path) -> list[Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    written = []
    used_slugs = set()

    for article in articles:
        slug = build_slug(article)
        if slug in used_slugs:
            slug = f"{slug}-{article.get('id', len(used_slugs))}"
        used_slugs.add(slug)

        path = output_dir / f"{slug}.md"
        path.write_text(render_article(article), encoding="utf-8")
        written.append(path)

    return written


def main() -> None:
    parser = argparse.ArgumentParser(description="Scrape OptiSigns Help Center articles to Markdown.")
    parser.add_argument("--limit", type=int, default=DEFAULT_LIMIT, help="Max articles to fetch (0 = all).")
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR, help="Output directory.")
    parser.add_argument("--locale", default=DEFAULT_LOCALE, help="Help Center locale (default: en-us).")
    args = parser.parse_args()

    print(f"Fetching articles (locale={args.locale}, limit={args.limit or 'all'})...")
    articles = fetch_articles(limit=args.limit, locale=args.locale)
    written = write_articles(articles, args.output_dir)
    print(f"Wrote {len(written)} articles to {args.output_dir.resolve()}")


if __name__ == "__main__":
    main()
