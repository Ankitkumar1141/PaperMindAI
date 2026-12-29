"""Bounded page-aware text chunking utilities."""

from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class TextChunk:
    chunk_index: int
    page_number: int
    content: str
    token_count: int


_HORIZONTAL_WS_RE = re.compile(r"[ \t\f\v]+")
_MULTI_NEWLINE_RE = re.compile(r"\n{3,}")


def clean_extracted_text(text: str) -> str:
    """Normalize horizontal whitespace and control characters while preserving paragraph breaks."""
    if not text:
        return ""
    cleaned = text.replace("\x00", " ").replace("\r\n", "\n").replace("\r", "\n")
    lines = [_HORIZONTAL_WS_RE.sub(" ", line).strip() for line in cleaned.split("\n")]
    return _MULTI_NEWLINE_RE.sub("\n\n", "\n".join(lines)).strip()


def chunk_pages(
    pages: list[tuple[int, str]],
    chunk_size_chars: int = 1100,
    overlap_chars: int = 160,
    max_chunks: int = 600,
) -> list[TextChunk]:
    """Split (page_number, text) pairs into bounded overlapping chunks."""
    chunks: list[TextChunk] = []
    idx = 0

    for page_number, raw_text in pages:
        text = clean_extracted_text(raw_text)
        if not text:
            continue

        start = 0
        length = len(text)
        while start < length:
            if len(chunks) >= max_chunks:
                return chunks

            end = min(start + chunk_size_chars, length)
            # Prefer breaking on paragraph, newline, sentence, or word boundaries
            if end < length:
                search_start = start + chunk_size_chars // 2
                boundary = max(
                    text.rfind("\n\n", search_start, end),
                    text.rfind("\n", search_start, end),
                    text.rfind(". ", search_start, end),
                    text.rfind(" ", search_start, end),
                )
                if boundary > start:
                    end = boundary + 1

            segment = text[start:end].strip()
            if len(segment) >= 20:
                approx_tokens = max(1, len(segment.split()))
                chunks.append(
                    TextChunk(
                        chunk_index=idx,
                        page_number=page_number,
                        content=segment,
                        token_count=approx_tokens,
                    )
                )
                idx += 1

            if end >= length:
                break
            start = max(end - overlap_chars, start + 1)

    return chunks


def select_representative_chunks(chunks: list, max_chars: int = 16000) -> str:
    """Select evenly spaced chunks across a paper within a bounded prompt budget."""
    if not chunks:
        return ""
    if len(chunks) <= 14:
        selected = chunks
    else:
        step = max(1, len(chunks) // 14)
        selected = list(chunks[::step][:14])
        if chunks[-1] not in selected:
            selected[-1] = chunks[-1]

    parts: list[str] = []
    total = 0
    for c in selected:
        block = f"[Page {c.page_number}] {c.content}"
        if total + len(block) > max_chars:
            if not parts and max_chars > 20:
                parts.append(block[:max_chars].rstrip())
            break
        parts.append(block)
        total += len(block)
    return "\n\n".join(parts)
