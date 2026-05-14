from __future__ import annotations

import hashlib
from pathlib import Path

from llama_index.core import Document
from llama_index.core.node_parser import SentenceSplitter
from llama_index.core.schema import TextNode

from app.chunking.config import ChunkConfig, display_language, language_id_for_path
from app.chunking.encoding import read_source_text
from app.chunking.line_utils import end_line_inclusive_at_byte, line_number_at_byte
from app.chunking.process_splitter import (
    structure_raw_chunks,
    subsplit_oversized,
    uncovered_byte_ranges,
)


def _apply_source_encoding(nodes: list[TextNode], enc: str | None) -> list[TextNode]:
    if enc:
        for n in nodes:
            n.metadata["source_encoding"] = enc
    return nodes


def _char_index_from_byte(text: str, byte_offset: int) -> int:
    return len(text.encode("utf-8")[: max(0, byte_offset)].decode("utf-8", errors="replace"))


def _line_at_char(text: str, char_index: int) -> int:
    if char_index <= 0:
        return 1
    prefix = text[: min(len(text), char_index)]
    return prefix.count("\n") + 1


def _stable_chunk_id(file_path: str, start_byte: int, end_byte: int, seq: int) -> str:
    h = hashlib.sha256(f"{file_path}:{start_byte}:{end_byte}:{seq}".encode()).hexdigest()[:16]
    return f"chk-{h}"


def _sentence_splitter(cfg: ChunkConfig) -> SentenceSplitter:
    return SentenceSplitter(
        separator="\n",
        chunk_size=cfg.max_chars,
        chunk_overlap=cfg.chunk_overlap,
    )


def _meta(
    *,
    file_path: str,
    repo: str,
    layer: str,
    language: str,
    process_language: str | None,
    strategy: str,
    start_line: int,
    end_line: int,
    symbol: str | None,
    structure_kind: str | None,
    start_byte: int,
    end_byte: int,
) -> dict:
    m: dict = {
        "file_path": file_path,
        "repo": repo,
        "layer": layer,
        "language": language,
        "start_line": start_line,
        "end_line": end_line,
        "chunk_strategy": strategy,
        "start_byte": start_byte,
        "end_byte": end_byte,
    }
    if process_language is not None:
        m["process_language"] = process_language
    if symbol:
        m["symbol"] = symbol
    if structure_kind:
        m["structure_kind"] = structure_kind
    return m


def _nodes_sentence_on_slice(
    full_text: str,
    slice_text: str,
    slice_start_byte: int,
    *,
    file_path: str,
    repo: str,
    layer: str,
    language: str,
    process_language: str | None,
    strategy: str,
    symbol: str | None,
    structure_kind: str | None,
    cfg: ChunkConfig,
    id_seq: int,
) -> tuple[list[TextNode], int]:
    splitter = _sentence_splitter(cfg)
    doc = Document(text=slice_text)
    out_nodes = splitter.get_nodes_from_documents([doc])
    nodes: list[TextNode] = []
    base_char = _char_index_from_byte(full_text, slice_start_byte)
    for n in out_nodes:
        abs_start_char = base_char + n.start_char_idx
        abs_end_char = base_char + n.end_char_idx
        start_line = _line_at_char(full_text, abs_start_char)
        end_line = _line_at_char(full_text, max(0, abs_end_char - 1))
        start_byte = len(full_text[:abs_start_char].encode("utf-8"))
        end_byte = len(full_text[:abs_end_char].encode("utf-8"))
        meta = _meta(
            file_path=file_path,
            repo=repo,
            layer=layer,
            language=language,
            process_language=process_language,
            strategy=strategy,
            start_line=start_line,
            end_line=end_line,
            symbol=symbol,
            structure_kind=structure_kind,
            start_byte=start_byte,
            end_byte=end_byte,
        )
        nodes.append(
            TextNode(
                text=n.text,
                metadata=meta,
                id_=_stable_chunk_id(file_path, start_byte, end_byte, id_seq),
            )
        )
        id_seq += 1
    return nodes, id_seq


def _split_oversized_slice(
    full_text: str,
    start_byte: int,
    end_byte: int,
    *,
    file_path: str,
    repo: str,
    layer: str,
    language: str,
    process_language: str | None,
    strategy: str,
    symbol: str | None,
    structure_kind: str | None,
    cfg: ChunkConfig,
    id_seq: int,
) -> tuple[list[TextNode], int]:
    splitter = _sentence_splitter(cfg)

    def split_fn(t: str) -> list[str]:
        return splitter.split_text(t)

    pieces = subsplit_oversized(full_text, start_byte, end_byte, cfg.max_chars, cfg.chunk_overlap, split_fn)
    nodes: list[TextNode] = []
    for piece, sb, eb in pieces:
        sl = line_number_at_byte(full_text, sb)
        el = end_line_inclusive_at_byte(full_text, eb)
        meta = _meta(
            file_path=file_path,
            repo=repo,
            layer=layer,
            language=language,
            process_language=process_language,
            strategy=strategy,
            start_line=sl,
            end_line=el,
            symbol=symbol,
            structure_kind=structure_kind,
            start_byte=sb,
            end_byte=eb,
        )
        nodes.append(
            TextNode(
                text=piece,
                metadata=meta,
                id_=_stable_chunk_id(file_path, sb, eb, id_seq),
            )
        )
        id_seq += 1
    return nodes, id_seq


def chunk_source_text(
    text: str,
    path: Path,
    *,
    repo: str,
    layer: str,
    config: ChunkConfig | None = None,
    source_encoding: str | None = None,
) -> list[TextNode]:
    """
    Split source into ``TextNode`` list for embedding (task 004) / Qdrant (task 005).

    Routing: extension → ``tree_sitter_language_pack.process()`` structure leaves;
    gaps between spans and unknown extensions → newline ``SentenceSplitter``.

    ``source_encoding``: when set (typically by ``chunk_source_file``), stored on every
    node metadata for traceability (e.g. ``cp932`` for legacy VB).
    """
    cfg = config or ChunkConfig()
    file_path = path.as_posix()
    lang_display = display_language(path)
    proc_lang = language_id_for_path(path)
    id_seq = 0

    structure = []
    if proc_lang:
        try:
            structure = structure_raw_chunks(text, proc_lang)
        except Exception:
            structure = []

    if not structure:
        nodes, _ = _nodes_sentence_on_slice(
            text,
            text,
            0,
            file_path=file_path,
            repo=repo,
            layer=layer,
            language=lang_display,
            process_language=proc_lang,
            strategy="fallback_full",
            symbol=None,
            structure_kind=None,
            cfg=cfg,
            id_seq=id_seq,
        )
        return _apply_source_encoding(nodes, source_encoding)

    nodes: list[TextNode] = []
    covered_spans: list[tuple[int, int]] = []
    for c in structure:
        covered_spans.append((c.start_byte, c.end_byte))
        if len(c.text) > cfg.max_chars:
            sub, id_seq = _split_oversized_slice(
                full_text=text,
                start_byte=c.start_byte,
                end_byte=c.end_byte,
                file_path=file_path,
                repo=repo,
                layer=layer,
                language=lang_display,
                process_language=proc_lang,
                strategy="structure",
                symbol=c.symbol,
                structure_kind=c.structure_kind,
                cfg=cfg,
                id_seq=id_seq,
            )
            nodes.extend(sub)
        else:
            sl = line_number_at_byte(text, c.start_byte)
            el = end_line_inclusive_at_byte(text, c.end_byte)
            meta = _meta(
                file_path=file_path,
                repo=repo,
                layer=layer,
                language=lang_display,
                process_language=proc_lang,
                strategy="structure",
                start_line=sl,
                end_line=el,
                symbol=c.symbol,
                structure_kind=c.structure_kind,
                start_byte=c.start_byte,
                end_byte=c.end_byte,
            )
            nodes.append(
                TextNode(
                    text=c.text,
                    metadata=meta,
                    id_=_stable_chunk_id(file_path, c.start_byte, c.end_byte, id_seq),
                )
            )
            id_seq += 1

    for gap_start, gap_end in uncovered_byte_ranges(text, covered_spans):
        gap_text = text.encode("utf-8")[gap_start:gap_end].decode("utf-8", errors="replace")
        if len(gap_text.strip()) < 8:
            continue
        extra, id_seq = _nodes_sentence_on_slice(
            text,
            gap_text,
            gap_start,
            file_path=file_path,
            repo=repo,
            layer=layer,
            language=lang_display,
            process_language=proc_lang,
            strategy="gap_fill",
            symbol=None,
            structure_kind=None,
            cfg=cfg,
            id_seq=id_seq,
        )
        nodes.extend(extra)

    nodes.sort(key=lambda n: (n.metadata.get("start_byte", 0), n.metadata.get("end_byte", 0)))
    return _apply_source_encoding(nodes, source_encoding)


def chunk_source_file(
    path: Path,
    *,
    repo: str,
    layer: str,
    config: ChunkConfig | None = None,
) -> list[TextNode]:
    text, used_enc = read_source_text(path)
    return chunk_source_text(
        text,
        path,
        repo=repo,
        layer=layer,
        config=config,
        source_encoding=used_enc,
    )
