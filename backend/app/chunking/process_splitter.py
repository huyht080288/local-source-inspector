from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable

@dataclass(frozen=True)
class RawChunk:
    text: str
    start_byte: int
    end_byte: int
    symbol: str | None
    structure_kind: str | None


def _walk_structure_leaves(
    items: list[Any],
    out: list[tuple[Any, list[str]]],
    name_path: list[str],
) -> None:
    """Collect leaf structure nodes (DFS); parent-only when no children."""
    for item in items:
        name = getattr(item, "name", None) or ""
        kind = getattr(item, "kind", None) or ""
        seg = [p for p in name_path + ([str(name)] if name else []) if p]
        children = getattr(item, "children", None) or []
        if children:
            _walk_structure_leaves(children, out, seg)
        else:
            out.append((item, seg))


def structure_raw_chunks(source: str, process_language: str) -> list[RawChunk]:
    """
    Use tree_sitter_language_pack ``process()`` AST summaries (not LlamaIndex CodeSplitter)
    so we stay compatible with current ``tree-sitter`` / language-pack bindings.
    """
    try:
        import tree_sitter_language_pack as tsp  # type: ignore[import-not-found]
    except ImportError:
        return []

    if not tsp.has_language(process_language):
        return []

    result = tsp.process(source, tsp.ProcessConfig(language=process_language))
    structure = getattr(result, "structure", None) or []
    leaves: list[tuple[Any, list[str]]] = []
    _walk_structure_leaves(structure, leaves, [])

    raw: list[RawChunk] = []
    source_bytes = len(source.encode("utf-8"))
    for item, name_path in leaves:
        span = getattr(item, "span", None)
        if span is None:
            continue
        start_b = int(span.start_byte)
        end_b = int(span.end_byte)
        if start_b < 0 or end_b > source_bytes or start_b >= end_b:
            continue
        piece = source.encode("utf-8")[start_b:end_b].decode("utf-8", errors="replace")
        if not piece.strip():
            continue
        sym = ".".join(name_path) if name_path else None
        kind = getattr(item, "kind", None)
        raw.append(
            RawChunk(
                text=piece,
                start_byte=start_b,
                end_byte=end_b,
                symbol=sym,
                structure_kind=str(kind) if kind is not None else None,
            )
        )

    raw.sort(key=lambda c: c.start_byte)
    return raw


def subsplit_oversized(
    text: str,
    start_byte: int,
    end_byte: int,
    max_chars: int,
    overlap: int,
    split_fn: Callable[[str], list[str]],
) -> list[tuple[str, int, int]]:
    """Split a span that exceeds ``max_chars`` using ``split_fn`` on slice text."""
    full = text.encode("utf-8")[start_byte:end_byte].decode("utf-8", errors="replace")
    if len(full) <= max_chars:
        return [(full, start_byte, end_byte)]
    parts = split_fn(full)
    out: list[tuple[str, int, int]] = []
    pos = start_byte
    enc = text.encode("utf-8")
    for p in parts:
        b = p.encode("utf-8")
        # approximate mapping: sequential advance (good enough for oversized rare blocks)
        idx = enc.find(b, pos)
        if idx < 0:
            idx = pos
        pb, pe = idx, idx + len(b)
        out.append((p, pb, pe))
        pos = max(pos, pe - overlap)
    return out if out else [(full, start_byte, end_byte)]


def uncovered_byte_ranges(text: str, covered: list[tuple[int, int]]) -> list[tuple[int, int]]:
    """Return sorted non-overlapping gaps inside [0, len_utf8_bytes)."""
    total = len(text.encode("utf-8"))
    if total == 0:
        return []
    spans = sorted((max(0, a), min(total, b)) for a, b in covered if a < b)
    merged: list[tuple[int, int]] = []
    for a, b in spans:
        if not merged or a > merged[-1][1]:
            merged.append((a, b))
        else:
            merged[-1] = (merged[-1][0], max(merged[-1][1], b))
    gaps: list[tuple[int, int]] = []
    cur = 0
    for a, b in merged:
        if cur < a:
            gaps.append((cur, a))
        cur = max(cur, b)
    if cur < total:
        gaps.append((cur, total))
    return gaps
