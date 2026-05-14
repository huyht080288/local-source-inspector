from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ChunkConfig:
    """Default limits aligned with LlamaIndex CodeSplitter-style caps."""

    max_chars: int = 4000
    chunk_overlap: int = 120


# Suffix (lower case, with dot) -> tree_sitter_language_pack process() language id.
# None = heuristic / SentenceSplitter only (no structure pass).
EXTENSION_TO_PROCESS_LANGUAGE: dict[str, str | None] = {
    ".py": "python",
    ".cs": "csharp",
    ".csx": "csharp",
    ".vb": "vb",
    ".java": "java",
    ".kt": "kotlin",
    ".kts": "kotlin",
    ".ts": "typescript",
    ".tsx": "tsx",
    ".mts": "typescript",
    ".cts": "typescript",
    ".js": "javascript",
    ".jsx": "javascript",
    ".mjs": "javascript",
    ".cjs": "javascript",
    ".vue": "vue",
    ".sql": "sql",
    ".rs": "rust",
    ".go": "go",
    ".cpp": "cpp",
    ".cc": "cpp",
    ".cxx": "cpp",
    ".hpp": "cpp",
    ".hh": "cpp",
    ".c": "c",
    ".h": "c",
}


def language_id_for_path(path: Path) -> str | None:
    ext = path.suffix.lower()
    if ext in EXTENSION_TO_PROCESS_LANGUAGE:
        return EXTENSION_TO_PROCESS_LANGUAGE[ext]
    return None


def display_language(path: Path) -> str:
    ext = path.suffix.lower()
    if ext:
        return ext.lstrip(".")
    return "text"
