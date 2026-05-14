"""Structured multi-language code chunking (task 003)."""

from app.chunking.config import ChunkConfig
from app.chunking.pipeline import chunk_source_file, chunk_source_text

__all__ = ["ChunkConfig", "chunk_source_file", "chunk_source_text"]
