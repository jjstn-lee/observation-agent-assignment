"""
Tests for validate.fuzzy_contains.
Specifically guards against the sliding-window step-size bug where a match
starting at a position not divisible by (quote_len // 4) was missed.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from validate import fuzzy_contains


def test_exact_match():
    assert fuzzy_contains("hello world", "prefix hello world suffix")


def test_no_match():
    assert not fuzzy_contains("completely different text", "hello world example body")


def test_match_at_offset_not_divisible_by_step():
    # Quote is 200 chars; with step = 200//4 = 50, windows start at 0, 50, 100, ...
    # Place the quote at offset 73 so it falls between two step boundaries.
    quote = "a" * 190 + "UNIQUE_MARKER"  # 203 chars
    prefix = "x" * 73
    suffix = "y" * 100
    body = prefix + quote + suffix
    assert fuzzy_contains(quote, body), (
        "fuzzy_contains missed a match at an offset not aligned to the old step size"
    )


def test_near_match_with_whitespace_variation():
    # Corpus emails have trailing spaces before newlines; the stored quote may not.
    # fuzzy match should still pass at >= 90% similarity.
    quote = "Daren - meter 1601 has flow from 11/8-11/10.  There is no deal for these\ndays.  Last deal used was for Oct. - 413538."
    body = "Daren - meter 1601 has flow from 11/8-11/10.  There is no deal for these \ndays.  Last deal used was for Oct. - 413538."
    assert fuzzy_contains(quote, body)


def test_empty_quote_returns_false():
    assert not fuzzy_contains("", "some body text")


def test_quote_longer_than_body_returns_false():
    assert not fuzzy_contains("a" * 100, "short")
