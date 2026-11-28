import argparse
import hashlib
import math
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import tiktoken
from dotenv import load_dotenv
from openai import OpenAI

DEFAULT_INPUT_DIR = Path("output")
DEFAULT_STORE_NAME = "OptiSigns Support KB"
DEFAULT_MAX_CHUNK_TOKENS = 600
DEFAULT_OVERLAP_TOKENS = 120
MAX_WORKERS = 8


def get_api_key() -> str:
    api_key = os.getenv("OPENAI_API_KEY") or os.getenv("API_KEY")
    if not api_key:
        raise ValueError("Missing OPENAI_API_KEY (or API_KEY) in environment / .env")
    return api_key


def build_chunking_strategy(max_tokens: int, overlap_tokens: int) -> dict:
    return {
        "type": "static",
        "static": {
            "max_chunk_size_tokens": max_tokens,
            "chunk_overlap_tokens": overlap_tokens,
        },
    }


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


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
    return tokens, math.ceil((tokens - max_tokens) / step) + 1


def get_or_create_vector_store(
    client: OpenAI,
    store_id: str | None,
    store_name: str,
    chunking_strategy: dict,
) -> str:
    if store_id:
        store = client.vector_stores.retrieve(store_id)
        print(f"Using Vector Store: {store.id} ({store.name})", flush=True)
        return store.id

    for store in client.vector_stores.list(limit=100):
        if store.name == store_name:
            print(f"Found existing Vector Store: {store.id} ({store.name})", flush=True)
            return store.id

    store = client.vector_stores.create(
        name=store_name,
        chunking_strategy=chunking_strategy,
    )
    print(f"Created Vector Store: {store.id} ({store.name})", flush=True)
    return store.id


def load_remote_index(client: OpenAI, vector_store_id: str) -> dict[str, dict]:
    vs_files = list(client.vector_stores.files.list(vector_store_id=vector_store_id, limit=100))

    # Fallback lookup only if older files don't have filename stored in attributes yet
    id_to_name: dict[str, str] = {}
    if any(not (f.attributes or {}).get("filename") for f in vs_files):
        id_to_name = {f.id: f.filename for f in client.files.list(purpose="assistants")}

    index: dict[str, dict] = {}
    for item in vs_files:
        if item.status != "completed":
            continue
        attrs = item.attributes or {}
        filename = str(attrs.get("filename") or id_to_name.get(item.id, ""))
        if filename:
            index[filename] = {
                "file_id": item.id,
                "sha256": str(attrs.get("sha256") or ""),
            }
    return index


def _upload_file(
    client: OpenAI,
    vector_store_id: str,
    path: Path,
    content_hash: str,
    chunking_strategy: dict,
) -> str:
    with path.open("rb") as stream:
        vs_file = client.vector_stores.files.upload_and_poll(
            vector_store_id=vector_store_id,
            file=stream,
            attributes={"filename": path.name, "sha256": content_hash},
            chunking_strategy=chunking_strategy,
        )
    if vs_file.status != "completed":
        raise RuntimeError(f"Upload failed for {path.name}: status={vs_file.status}")
    return vs_file.id


def _delete_old_file(client: OpenAI, vector_store_id: str, file_id: str) -> None:
    client.vector_stores.files.delete(vector_store_id=vector_store_id, file_id=file_id)
    try:
        client.files.delete(file_id)
    except Exception:
        pass


def sync_directory(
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
    strategy = build_chunking_strategy(max_chunk_tokens, chunk_overlap_tokens)
    remote = load_remote_index(client, vector_store_id)

    to_add: list[tuple[Path, str, int]] = []
    to_update: list[tuple[Path, str, str, int]] = []
    to_backfill: list[tuple[str, str, str]] = []
    skipped = 0
    total_chunks = 0

    for path in files:
        text = path.read_text(encoding="utf-8")
        content_hash = sha256_text(text)
        _, chunks = count_tokens_and_chunks(text, encoding, max_chunk_tokens, chunk_overlap_tokens)
        total_chunks += chunks

        existing = remote.get(path.name)
        if not existing:
            to_add.append((path, content_hash, chunks))
        elif not existing["sha256"]:
            # Already uploaded earlier without hash metadata -> tag once, skip re-upload
            to_backfill.append((existing["file_id"], path.name, content_hash))
            skipped += 1
        elif existing["sha256"] == content_hash:
            skipped += 1
        else:
            to_update.append((path, content_hash, existing["file_id"], chunks))

    if to_backfill:
        print(f"Tagging {len(to_backfill)} existing files with content hashes...", flush=True)
        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
            list(
                pool.map(
                    lambda item: client.vector_stores.files.update(
                        file_id=item[0],
                        vector_store_id=vector_store_id,
                        attributes={"filename": item[1], "sha256": item[2]},
                    ),
                    to_backfill,
                )
            )

    uploaded_chunks = 0
    if to_add:
        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
            list(
                pool.map(
                    lambda item: _upload_file(client, vector_store_id, item[0], item[1], strategy),
                    to_add,
                )
            )
        uploaded_chunks += sum(chunks for _, _, chunks in to_add)

    if to_update:
        def _replace(item: tuple[Path, str, str, int]) -> None:
            path, content_hash, old_file_id, _ = item
            _upload_file(client, vector_store_id, path, content_hash, strategy)
            _delete_old_file(client, vector_store_id, old_file_id)

        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
            list(pool.map(_replace, to_update))
        uploaded_chunks += sum(chunks for _, _, _, chunks in to_update)

    stats = {
        "vector_store_id": vector_store_id,
        "added": len(to_add),
        "updated": len(to_update),
        "skipped": skipped,
        "uploaded_chunks": uploaded_chunks,
        "total_files": len(files),
        "total_chunks": total_chunks,
    }
    print(
        f"Delta summary: added={stats['added']}, updated={stats['updated']}, "
        f"skipped={stats['skipped']}",
        flush=True,
    )
    print(
        f"Embedded summary: uploaded_files={stats['added'] + stats['updated']}, "
        f"uploaded_chunks={stats['uploaded_chunks']}, "
        f"total_files={stats['total_files']}, total_chunks={stats['total_chunks']}, "
        f"strategy=static({max_chunk_tokens}/{chunk_overlap_tokens})",
        flush=True,
    )
    return stats


def main() -> None:
    load_dotenv()

    parser = argparse.ArgumentParser(description="Sync Markdown docs to an OpenAI Vector Store.")
    parser.add_argument("--input-dir", type=Path, default=DEFAULT_INPUT_DIR)
    parser.add_argument("--store-id", default=os.getenv("OPENAI_VECTOR_STORE_ID") or None)
    parser.add_argument("--store-name", default=DEFAULT_STORE_NAME)
    parser.add_argument("--max-chunk-tokens", type=int, default=DEFAULT_MAX_CHUNK_TOKENS)
    parser.add_argument("--chunk-overlap-tokens", type=int, default=DEFAULT_OVERLAP_TOKENS)
    args = parser.parse_args()

    client = OpenAI(api_key=get_api_key())
    strategy = build_chunking_strategy(args.max_chunk_tokens, args.chunk_overlap_tokens)
    store_id = get_or_create_vector_store(client, args.store_id, args.store_name, strategy)
    sync_directory(
        client=client,
        vector_store_id=store_id,
        input_dir=args.input_dir,
        max_chunk_tokens=args.max_chunk_tokens,
        chunk_overlap_tokens=args.chunk_overlap_tokens,
    )


if __name__ == "__main__":
    main()
