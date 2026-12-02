#!/usr/bin/env python3
"""
Citation repair: for each citation_valid=false entry in report.json, finds the
best-matching window in the source file and replaces the stored quote with the
actual verbatim text from that file. Idempotent: skips citations already valid.
"""
import json
import re
import sys
from difflib import SequenceMatcher
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
REPORT_PATH = REPO_ROOT / "data" / "report.json"


def _normalize_ws(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def best_window(quote: str, body: str) -> tuple[float, str]:
    """Return (best_score, verbatim_window) from raw body matching normalized quote."""
    norm_q = _normalize_ws(quote)
    norm_b = _normalize_ws(body)
    q_len = len(norm_q)

    if q_len > len(norm_b):
        return 0.0, quote

    best_score = 0.0
    best_norm_start = 0
    for i in range(0, len(norm_b) - q_len + 1):
        score = SequenceMatcher(None, norm_q, norm_b[i:i + q_len]).ratio()
        if score > best_score:
            best_score = score
            best_norm_start = i

    # Map normalized offset back to raw body offset by counting through whitespace.
    # Walk the raw body, tracking position in the normalized string.
    raw_start = _raw_offset(body, best_norm_start)
    raw_end = _raw_offset(body, best_norm_start + q_len, start_raw=raw_start)
    return best_score, body[raw_start:raw_end]


def _raw_offset(body: str, norm_target: int, start_raw: int = 0) -> int:
    """Return the raw index corresponding to norm_target chars in _normalize_ws(body)."""
    norm_pos = 0
    in_ws = False
    raw_i = start_raw

    # Count how many normalized chars we've seen before start_raw
    if start_raw > 0:
        prefix_norm = _normalize_ws(body[:start_raw])
        norm_pos = len(prefix_norm)
        # if prefix ends in whitespace and next char in body is also whitespace,
        # we're mid-collapse — advance norm_pos by 0 (the space was already counted)

    while raw_i < len(body) and norm_pos < norm_target:
        ch = body[raw_i]
        if re.match(r"\s", ch):
            if not in_ws:
                in_ws = True
                norm_pos += 1  # counts as one space in normalized form
        else:
            in_ws = False
            norm_pos += 1
        raw_i += 1

    return raw_i


def repair_citation(citation: dict) -> bool:
    """Replace verbatim_quote with verbatim text from source file. Returns True if repaired."""
    file_path = REPO_ROOT / citation["file_path"]
    if not file_path.exists():
        print(f"  SKIP (file not found): {citation['file_path']}", file=sys.stderr)
        return False

    body = file_path.read_text(errors="replace")
    score, window = best_window(citation["verbatim_quote"], body)

    if score < 0.5:
        print(f"  SKIP (best score {score:.2f} too low): {citation['file_path']}", file=sys.stderr)
        return False

    citation["verbatim_quote"] = window
    citation["citation_valid"] = False  # will be re-stamped by validate.py
    return True


def main():
    if not REPORT_PATH.exists():
        print("data/report.json not found.", file=sys.stderr)
        sys.exit(1)

    report = json.loads(REPORT_PATH.read_text())

    all_citations = [
        cit
        for proc in report.get("processes", [])
        for cit in proc.get("citations", [])
    ] + [
        cit
        for sig in report.get("weak_signals", [])
        for cit in sig.get("citations", [])
    ]

    invalid = [c for c in all_citations if not c.get("citation_valid", False)]
    if not invalid:
        print("No invalid citations — nothing to repair.")
        return

    repaired = 0
    for cit in invalid:
        if repair_citation(cit):
            repaired += 1

    REPORT_PATH.write_text(json.dumps(report, indent=2, ensure_ascii=False))
    print(f"Repaired {repaired}/{len(invalid)} invalid citations. Re-run validate.py to confirm.")


if __name__ == "__main__":
    main()
