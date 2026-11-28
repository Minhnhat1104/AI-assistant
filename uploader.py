import argparse
import math
import os
from contextlib import ExitStack
from pathlib import Path

import tiktoken
from dotenv import load_dotenv
from openai import OpenAI

DEFAULT_INPUT_DIR = Path("output")
DEFAULT_STORE_NAME = "OptiSigns Support KB"
DEFAULT_MAX_CHUNK_TOKENS = 600
DEFAULT_OVERLAP_TOKENS = 120
BATCH_SIZE = 100


def build_chunking_strategy(max_tokens: int, overlap_tokens: int) -> dict:
    return {
        "type": "static",
        "static": {
            "max_chunk_size_tokens": max_tokens,
            "chunk_overlap_tokens": overlap_tokens,
        },
    }


def count_tokens_and_chunks(
    text: str,
    encoding: tiktoken.Encoding,
    max_tokens: int,
    overlap_tokens: int,
) -> tuple[int, int]:
    tokens = len(encoding.encode(text))
    if tokens == 0:
        return 0, 0
    if tokens <= max_tokens:
        return tokens, 1
    step = max(1, max_tokens - overlap_tokens)
    chunks = math.ceil((tokens - max_tokens) / step) + 1
    return tokens, chunks


def get_or_create_vector_store(
    client: OpenAI,
    store_id: str | None,
    store_name: str,
    chunking_strategy: dict,
) -> str:
    if store_id:
        store = client.vector_stores.retrieve(store_id)
        print(f"Using existing Vector Store: {store.id} ({store.name})")
        return store.id

    store = client.vector_stores.create(
        name=store_name,
        chunking_strategy=chunking_strategy,
    )
    print(f"Created Vector Store: {store.id} ({store.name})")
    print(f"Save to .env -> OPENAI_VECTOR_STORE_ID={store.id}")
    return store.id


def upload_directory(
    client: OpenAI,
    vector_store_id: str,
    input_dir: Path,
    max_chunk_tokens: int = DEFAULT_MAX_CHUNK_TOKENS,
    chunk_overlap_tokens: int = DEFAULT_OVERLAP_TOKENS,
) -> dict:
    files = sorted(input_dir.glob("*.md"))
    if not files:
        raise FileNotFoundError(f"No .md files found in {input_dir.resolve()}")

    encoding = tiktoken.get_encoding("cl100k_base")
    chunking_strategy = build_chunking_strategy(max_chunk_tokens, chunk_overlap_tokens)

    total_tokens = 0
    total_chunks = 0
    for path in files:
        tokens, chunks = count_tokens_and_chunks(
            path.read_text(encoding="utf-8"),
            encoding,
            max_chunk_tokens,
            chunk_overlap_tokens,
        )
        total_tokens += tokens
        total_chunks += chunks

    completed = 0
    failed = 0
    for start in range(0, len(files), BATCH_SIZE):
        batch_paths = files[start : start + BATCH_SIZE]
        with ExitStack() as stack:
            streams = [stack.enter_context(p.open("rb")) for p in batch_paths]
            batch = client.vector_stores.file_batches.upload_and_poll(
                vector_store_id=vector_store_id,
                files=streams,
                chunking_strategy=chunking_strategy,
                max_concurrency=10,
            )
        completed += batch.file_counts.completed
        failed += batch.file_counts.failed
        print(
            f"Batch {start // BATCH_SIZE + 1}: "
            f"completed={batch.file_counts.completed}, failed={batch.file_counts.failed}",
            flush=True,
        )

    print(
        f"Embedded summary: files={completed}/{len(files)} "
        f"(failed={failed}), chunks={total_chunks}, tokens={total_tokens:,}, "
        f"strategy=static({max_chunk_tokens}/{chunk_overlap_tokens})",
        flush=True,
    )
    return {
        "vector_store_id": vector_store_id,
        "files_total": len(files),
        "files_completed": completed,
        "files_failed": failed,
        "total_tokens": total_tokens,
        "total_chunks": total_chunks,
    }


def main() -> None:
    load_dotenv()

    parser = argparse.ArgumentParser(description="Upload Markdown docs to an OpenAI Vector Store.")
    parser.add_argument("--input-dir", type=Path, default=DEFAULT_INPUT_DIR)
    parser.add_argument("--store-id", default=os.getenv("OPENAI_VECTOR_STORE_ID") or None)
    parser.add_argument("--store-name", default=DEFAULT_STORE_NAME)
    parser.add_argument("--max-chunk-tokens", type=int, default=DEFAULT_MAX_CHUNK_TOKENS)
    parser.add_argument("--chunk-overlap-tokens", type=int, default=DEFAULT_OVERLAP_TOKENS)
    args = parser.parse_args()

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("Missing OPENAI_API_KEY in .env")

    client = OpenAI(api_key=api_key)
    strategy = build_chunking_strategy(args.max_chunk_tokens, args.chunk_overlap_tokens)
    store_id = get_or_create_vector_store(client, args.store_id, args.store_name, strategy)
    upload_directory(
        client=client,
        vector_store_id=store_id,
        input_dir=args.input_dir,
        max_chunk_tokens=args.max_chunk_tokens,
        chunk_overlap_tokens=args.chunk_overlap_tokens,
    )


if __name__ == "__main__":
    main()
