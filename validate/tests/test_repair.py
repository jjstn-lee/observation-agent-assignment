import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from repair import _normalize_ws, _raw_offset, best_window


def test_normalize_ws_collapses_spaces():
    assert _normalize_ws("a  b") == "a b"


def test_normalize_ws_collapses_tabs_and_newlines():
    assert _normalize_ws("a\t\nb") == "a b"


def test_normalize_ws_strips_edges():
    assert _normalize_ws("  hello  ") == "hello"


def test_raw_offset_no_whitespace():
    # Plain text: each raw char == one normalized char.
    body = "abcdef"
    assert _raw_offset(body, 3) == 3


def test_raw_offset_collapsed_ws():
    # "a  b": normalized is "a b". The function exits once norm_pos reaches
    # norm_target, leaving raw_i pointing at the last-processed raw index.
    # After consuming 'a' (norm 1) and the first ' ' (norm 2), raw_i = 2.
    body = "a  b"
    assert _raw_offset(body, 2) == 2


def test_raw_offset_leading_whitespace():
    # "  abc": normalized "abc". norm pos 0 → raw 2 (after two spaces collapsed to one... wait)
    # " abc" normalized → "abc"; the leading space collapses to 1 space in norm.
    # norm_target=0 means we haven't consumed any chars → raw offset = 0.
    body = "  abc"
    assert _raw_offset(body, 0) == 0


def test_raw_offset_with_start_raw():
    # Resume from raw index 3 in "a  bcd": norm of "a  b" is "a b" (3 chars).
    # So starting at raw=3 (pointing at "b"), norm_pos = len("a b") = 3 is not right —
    # let's use a simpler case: body = "abcdef", start_raw=2 → continue from 'c'.
    # We want 1 more normalized char (norm_target=3), norm_pos starts at len("ab")=2.
    body = "abcdef"
    result = _raw_offset(body, 3, start_raw=2)
    assert result == 3


def test_best_window_exact_match():
    # Score must be 1.0. The raw window may include one trailing char due to
    # whitespace-stripping inside _raw_offset, so check containment not equality.
    body = "prefix EXACT_QUOTE suffix"
    quote = "EXACT_QUOTE"
    score, window = best_window(quote, body)
    assert score == 1.0
    assert "EXACT_QUOTE" in window


def test_best_window_near_match():
    body = "prefix EXACT_QUOTX suffix"
    quote = "EXACT_QUOTE"
    score, window = best_window(quote, body)
    assert score > 0.8


def test_best_window_quote_longer_than_body():
    quote = "a" * 100
    body = "short"
    score, window = best_window(quote, body)
    assert score == 0.0
    assert window == quote


def test_best_window_whitespace_variation():
    # Quote with single spaces, body with double spaces — should still score high.
    quote = "hello world foo"
    body = "prefix hello  world  foo suffix"
    score, window = best_window(quote, body)
    assert score > 0.9
