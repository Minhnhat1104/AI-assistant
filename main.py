import argparse
import os
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

from scraper import DEFAULT_LOCALE, DEFAULT_OUTPUT_DIR, fetch_articles, write_articles
from uploader import (
    DEFAULT_MAX_CHUNK_TOKENS,
    DEFAULT_OVERLAP_TOKENS,
    DEFAULT_STORE_NAME,
    build_chunking_strategy,
    get_api_key,
    get_or_create_vector_store,
    sync_directory,
)


def main() -> None:
    load_dotenv()

    parser = argparse.ArgumentParser(description="Daily OptiSigns KB scraper + delta uploader.")
    parser.add_argument("--limit", type=int, default=0, help="Max articles to fetch (0 = all).")
    parser.add_argument("--locale", default=DEFAULT_LOCALE)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--store-id", default=os.getenv("OPENAI_VECTOR_STORE_ID") or None)
    parser.add_argument("--store-name", default=DEFAULT_STORE_NAME)
    parser.add_argument("--max-chunk-tokens", type=int, default=DEFAULT_MAX_CHUNK_TOKENS)
    parser.add_argument("--chunk-overlap-tokens", type=int, default=DEFAULT_OVERLAP_TOKENS)
    args = parser.parse_args()

    started = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    print(f"[{started}] Starting OptiSigns KB sync job...", flush=True)

    # 1. Re-scrape Help Center articles
    articles = fetch_articles(limit=args.limit, locale=args.locale)
    written = write_articles(articles, args.output_dir)
    print(f"Scraped {len(written)} articles to {args.output_dir.resolve()}", flush=True)

    # 2. Detect delta (SHA-256) and upload only added/updated articles
    client = OpenAI(api_key=get_api_key())
    strategy = build_chunking_strategy(args.max_chunk_tokens, args.chunk_overlap_tokens)
    store_id = get_or_create_vector_store(client, args.store_id, args.store_name, strategy)
    sync_directory(
        client=client,
        vector_store_id=store_id,
        input_dir=args.output_dir,
        max_chunk_tokens=args.max_chunk_tokens,
        chunk_overlap_tokens=args.chunk_overlap_tokens,
    )

    finished = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    print(f"[{finished}] Job completed successfully.", flush=True)


if __name__ == "__main__":
    main()
