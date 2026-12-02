#!/usr/bin/env python3
"""
Citation validator: fuzzy-matches each verbatim_quote against its claimed file_path.
Reads data/report.json, adds citation_valid field to each citation in-place,
and writes data/validation_report.json with a summary of failures.
"""
import json
import re
import sys
from datetime import datetime, timezone
from difflib import SequenceMatcher
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
REPORT_PATH = REPO_ROOT / "data" / "report.json"
VALIDATION_PATH = REPO_ROOT / "data" / "validation_report.json"
THRESHOLD = 0.90


def _normalize_ws(text: str) -> str:
    """Collapse whitespace runs (including soft line-wraps) to a single space."""
    return re.sub(r"\s+", " ", text).strip()


def _fuzzy_match(quote: str, body: str) -> bool:
    """Return True if quote fuzzy-matches a window in body at >= THRESHOLD."""
    q_len = len(quote)
    if q_len > len(body):
        return False
    # step=1 is required: coarser steps miss matches because SequenceMatcher's peak
    # score can occur at a position that isn't a multiple of the step size.
    for i in range(0, len(body) - q_len + 1):
        if SequenceMatcher(None, quote, body[i:i + q_len]).ratio() >= THRESHOLD:
            return True
    return False


def fuzzy_contains(quote: str, body: str) -> bool:
    quote = quote.strip()
    if not quote:
        return False

    # 1. Exact substring.
    if quote in body:
        return True

    # 2. Ellipsis-segment matching: if the quote contains "...", validate each
    #    non-empty segment independently against the raw body.
    if "..." in quote:
        segments = [s.strip() for s in quote.split("...") if s.strip()]
        norm_body = _normalize_ws(body)
        return all(
            _normalize_ws(seg) in norm_body
            or _fuzzy_match(_normalize_ws(seg), norm_body)
            for seg in segments
        )

    # 3. Whitespace-normalized fuzzy match (handles soft line-wraps in corpus).
    norm_quote = _normalize_ws(quote)
    norm_body = _normalize_ws(body)
    if norm_quote in norm_body:
        return True
    return _fuzzy_match(norm_quote, norm_body)


def validate_citation(citation: dict) -> tuple[bool, str]:
    file_path = REPO_ROOT / citation["file_path"]
    if not file_path.exists():
        return False, f"file not found: {citation['file_path']}"
    try:
        body = file_path.read_text(errors="replace")
    except Exception as e:
        return False, str(e)
    if fuzzy_contains(citation["verbatim_quote"], body):
        return True, ""
    return False, "quote not found in source file"


def main():
    if not REPORT_PATH.exists():
        print("data/report.json not found. Run synthesis first.", file=sys.stderr)
        sys.exit(1)

    report = json.loads(REPORT_PATH.read_text())

    failures = []
    total = 0
    valid_count = 0

    all_citations = [
        (proc, cit)
        for proc in report.get("processes", [])
        for cit in proc.get("citations", [])
    ]
    all_citations += [
        (sig, cit)
        for sig in report.get("weak_signals", [])
        for cit in sig.get("citations", [])
    ]

    for entry, citation in all_citations:
        total += 1
        ok, reason = validate_citation(citation)
        citation["citation_valid"] = ok
        if ok:
            valid_count += 1
        else:
            failures.append({
                "process_id": entry.get("id", entry.get("observation", "")[:40]),
                "file_path": citation["file_path"],
                "verbatim_quote": citation["verbatim_quote"][:120],
                "reason": reason,
            })

    DOLLARS_PER_HOUR = 85.0
    for proc in report.get("processes", []):
        proc["dollars_per_month"] = round(proc["hours_per_month"] * DOLLARS_PER_HOUR, 2)
    report["total_dollars_per_month"] = round(
        sum(p["dollars_per_month"] for p in report.get("processes", [])), 2
    )

    REPORT_PATH.write_text(json.dumps(report, indent=2, ensure_ascii=False))

    invalid = total - valid_count
    validation_report = {
        "validated_at": datetime.now(tz=timezone.utc).isoformat(),
        "total_citations": total,
        "valid_citations": valid_count,
        "invalid_citations": invalid,
        "pass_rate": round(valid_count / total, 3) if total else 1.0,
        "failures": failures,
    }
    VALIDATION_PATH.write_text(json.dumps(validation_report, indent=2, ensure_ascii=False))

    print(f"Validated {total} citations: {valid_count} passed, {invalid} failed "
          f"({validation_report['pass_rate']:.1%} pass rate).")
    if failures:
        print(f"Failures written to {VALIDATION_PATH.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
