import re
from enum import StrEnum


class ChunkStrategy(StrEnum):
    FIXED = "fixed"
    SENTENCE = "sentence"


def _fixed(text: str, size: int, overlap: int) -> list[str]:
    stop = max(len(text) - overlap, 1)
    return [text[i : i + size] for i in range(0, stop, size - overlap)]


def _sentence(text: str, size: int, overlap: int) -> list[str]:
    """Pack whole sentences; `overlap` > 0 repeats the last sentence if it fits."""
    chunks: list[str] = []
    current: list[str] = []
    for sentence in re.split(r"(?<=[.!?])\s+", text):
        for part in _fixed(sentence, size, 0):
            if current and len(" ".join([*current, part])) > size:
                chunks.append(" ".join(current))
                tail = current[-1]
                current = [tail] if overlap and len(tail) + len(part) < size else []
            current.append(part)
    return [*chunks, " ".join(current)] if current else chunks


def chunk_text(text: str, strategy: ChunkStrategy, size: int = 800, overlap: int = 120) -> list[str]:
    text = " ".join(text.split())
    if not text:
        return []
    splitter = _fixed if strategy is ChunkStrategy.FIXED else _sentence
    return splitter(text, size, overlap)
