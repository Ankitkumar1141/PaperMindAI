import pytest

from app.utils.chunking import TextChunk, chunk_pages


@pytest.mark.parametrize("pages", [[], [(1, "")], [(1, " \t\r\n\x00\f\v ")]])
def test_empty_pages_produce_no_chunks(pages):
    assert chunk_pages(pages) == []


def test_minimum_length_is_applied_after_cleaning():
    pages = [(1, "  " + "a" * 19), (2, "b" * 20)]

    assert chunk_pages(pages) == [TextChunk(0, 2, "b" * 20, 1)]


@pytest.mark.parametrize("separator", ["\n\n", " "])
def test_chunk_ends_at_paragraph_or_sentence_boundary(separator):
    first = "A complete first sentence."
    second = "Another sentence follows."

    chunks = chunk_pages([(3, first + separator + second)], chunk_size_chars=31, overlap_chars=0)

    assert chunks == [TextChunk(0, 3, first, 4), TextChunk(1, 3, second, 3)]


def test_overlap_stays_within_a_page_and_indices_continue_across_pages():
    text = "abcdefghijklmnopqrstuvwxyz0123456789ABCD"
    pages = [(2, text), (3, ""), (4, "Results from trial two.")]

    chunks = chunk_pages(pages, chunk_size_chars=24, overlap_chars=8)

    assert chunks == [
        TextChunk(0, 2, text[:24], 1),
        TextChunk(1, 2, text[16:], 1),
        TextChunk(2, 4, "Results from trial two.", 4),
    ]


def test_max_chunks_applies_across_pages_with_long_text():
    pages = [(1, "Summary of the findings."), (2, "x" * 100_000)]

    chunks = chunk_pages(pages, chunk_size_chars=100, overlap_chars=0, max_chunks=3)

    assert chunks == [
        TextChunk(0, 1, "Summary of the findings.", 4),
        TextChunk(1, 2, "x" * 100, 1),
        TextChunk(2, 2, "x" * 100, 1),
    ]
