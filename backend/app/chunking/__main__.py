"""CLI: preview chunks for one file (task 003). Run from ``backend/``:

    python -m app.chunking --repo demo --layer be path/to/File.cs
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from app.chunking import ChunkConfig, chunk_source_file


def main() -> None:
    p = argparse.ArgumentParser(description="Preview structured chunks for a source file.")
    p.add_argument("file", type=Path, help="Path to source file")
    p.add_argument("--repo", default="local", help="repo id for metadata")
    p.add_argument("--layer", default="shared", help="layer fe|be|db|shared")
    p.add_argument("--max-chars", type=int, default=4000)
    p.add_argument("--overlap", type=int, default=120)
    p.add_argument("--limit", type=int, default=12, help="max chunks to print")
    p.add_argument("--json", action="store_true", help="print JSON lines (text truncated)")
    args = p.parse_args()

    cfg = ChunkConfig(max_chars=args.max_chars, chunk_overlap=args.overlap)
    nodes = chunk_source_file(args.file, repo=args.repo, layer=args.layer, config=cfg)

    if nodes:
        enc = nodes[0].metadata.get("source_encoding")
        if enc and not args.json:
            print(f"source_encoding={enc}", flush=True)
        if enc and args.json:
            print(json.dumps({"source_encoding": enc}, ensure_ascii=False), flush=True)

    if args.json:
        for i, n in enumerate(nodes[: args.limit]):
            row = {
                "i": i,
                "strategy": n.metadata.get("chunk_strategy"),
                "start_line": n.metadata.get("start_line"),
                "end_line": n.metadata.get("end_line"),
                "symbol": n.metadata.get("symbol"),
                "text_preview": (n.text[:200] + "…") if len(n.text) > 200 else n.text,
            }
            print(json.dumps(row, ensure_ascii=False))
        print(f"total_chunks={len(nodes)}", flush=True)
        return

    for i, n in enumerate(nodes[: args.limit]):
        print("---", i, n.metadata.get("chunk_strategy"), "---")
        print(
            f"lines {n.metadata.get('start_line')}-{n.metadata.get('end_line')}",
            f"symbol={n.metadata.get('symbol')!r}",
        )
        preview = n.text[:500] + ("…" if len(n.text) > 500 else "")
        print(preview)
    if len(nodes) > args.limit:
        print(f"... ({len(nodes) - args.limit} more chunks)")
    print(f"total_chunks={len(nodes)}", flush=True)


if __name__ == "__main__":
    main()
