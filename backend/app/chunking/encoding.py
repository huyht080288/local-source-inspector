"""Best-effort decoding for legacy Windows / Japanese source files."""

from __future__ import annotations

from pathlib import Path


def read_source_text(path: Path) -> tuple[str, str]:
    """
    Read a source file with encoding detection suited to VB/C# on Windows.

    Tries UTF-8 (strict), then CP932 (Shift-JIS / Japanese Windows), then UTF-16
    with BOM, then Windows-1252, then Latin-1 (never fails).

    Returns ``(text, encoding_label)`` where ``encoding_label`` is the codec name used.
    """
    raw = path.read_bytes()
    if raw.startswith(b"\xff\xfe") or raw.startswith(b"\xfe\xff"):
        return raw.decode("utf-16"), "utf-16"
    if raw.startswith(b"\xef\xbb\xbf"):
        return raw[3:].decode("utf-8"), "utf-8-sig"

    for enc in ("utf-8", "cp932", "cp1252"):
        try:
            return raw.decode(enc), enc
        except UnicodeDecodeError:
            continue
    return raw.decode("latin-1"), "latin-1"
