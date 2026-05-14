from __future__ import annotations


def line_number_at_byte(text: str, byte_offset: int) -> int:
    """1-based start line for a UTF-8 byte offset into ``text``."""
    raw = text.encode("utf-8")[: max(0, byte_offset)]
    prefix = raw.decode("utf-8", errors="replace")
    return prefix.count("\n") + 1


def end_line_inclusive_at_byte(text: str, end_byte: int) -> int:
    """1-based inclusive end line for slice ``text[start_byte:end_byte]`` (uses end_byte only)."""
    raw = text.encode("utf-8")[: max(0, end_byte)]
    body = raw.decode("utf-8", errors="replace")
    if not body:
        return 1
    return body.count("\n") + 1
