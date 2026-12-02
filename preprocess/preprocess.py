#!/usr/bin/env python3
"""
Preprocess the Enron email corpus into per-batch JSON files.
Outputs:
  data/manifest.json          — batch index + run metadata
  data/batches/batch_NNN.json — one file per batch, consumed by subagents

Idempotent: skips any batch file that is already newer than all corpus files.
"""
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CORPUS_DIR = REPO_ROOT / "corpus"
BATCHES_DIR = REPO_ROOT / "data" / "batches"
MANIFEST_PATH = REPO_ROOT / "data" / "manifest.json"

TARGET_CHARS_PER_BATCH = 300_000

# Fields the batch-analyzer actually uses; drop the rest to cut input tokens.
_KEEP_EMAIL_FIELDS = {"file_path", "from", "to", "body", "is_latest_in_thread"}
# One corpus email is 350 KB of pasted tabular data; cap bodies to prevent one
# outlier from dominating a batch. 20,000 chars passes all but 5 emails.
_MAX_BODY_CHARS = 20_000

INJECTION_GUARD_LOG = REPO_ROOT / "data" / "injection_guard.jsonl"

sys.path.insert(0, str(REPO_ROOT))

from preprocess.parse import parse_email
from preprocess.dedup import deduplicate
from preprocess.thread import group_into_threads, normalize_subject
from preprocess import inject_guard


def discover_files() -> list[Path]:
    files = [
        p for p in CORPUS_DIR.rglob("*")
        if p.is_file() and not p.name.startswith(".")
    ]
    return sorted(files)


def newest_corpus_mtime(corpus_files: list[Path]) -> float:
    return max(f.stat().st_mtime for f in corpus_files)


def compute_corpus_fingerprint(corpus_files: list[Path]) -> str:
    """SHA-256 of all corpus file contents in sorted path order."""
    h = hashlib.sha256()
    for path in corpus_files:  # already sorted by discover_files()
        h.update(path.read_bytes())
    return h.hexdigest()


def batch_is_current(batch_path: Path, corpus_mtime: float) -> bool:
    return batch_path.exists() and batch_path.stat().st_mtime >= corpus_mtime


def slim_thread(thread: dict) -> dict:
    """Return thread with only the latest email and only the fields analyzers need.

    email_count is kept as the original count so agents understand how much
    activity the thread represents, even though only one email is included.
    """
    latest = [e for e in thread["emails"] if e.get("is_latest_in_thread")]
    slimmed = [{k: v for k, v in e.items() if k in _KEEP_EMAIL_FIELDS} for e in latest]
    for e in slimmed:
        body = e.get("body", "")
        if len(body) > _MAX_BODY_CHARS:
            omitted = len(body) - _MAX_BODY_CHARS
            e["body"] = body[:_MAX_BODY_CHARS] + f"\n[body truncated: {omitted} chars omitted]"
    return {
        "thread_id": thread["thread_id"],
        "normalized_subject": thread["normalized_subject"],
        "email_count": thread["email_count"],
        "emails": slimmed,
    }


def _thread_chars(thread: dict) -> int:
    return sum(len(e.get("body", "")) for e in thread["emails"])


def pack_into_batches(threads: list[dict], target: int) -> list[list[dict]]:
    """Greedy bin-packing by body character count, largest threads first."""
    sorted_threads = sorted(threads, key=lambda t: -_thread_chars(t))
    batches: list[list[dict]] = []
    current: list[dict] = []
    current_count = 0

    for thread in sorted_threads:
        n = _thread_chars(thread)
        if current and current_count + n > target:
            batches.append(current)
            current = []
            current_count = 0
        current.append(thread)
        current_count += n

    if current:
        batches.append(current)

    return batches


def main():
    corpus_files = discover_files()
    if not corpus_files:
        print("No corpus files found.", file=sys.stderr)
        sys.exit(1)

    corpus_mtime = newest_corpus_mtime(corpus_files)

    print(f"Fingerprinting {len(corpus_files)} corpus files...")
    fingerprint = compute_corpus_fingerprint(corpus_files)

    if MANIFEST_PATH.exists():
        with open(MANIFEST_PATH, encoding="utf-8") as f:
            existing = json.load(f)
        if existing.get("corpus_fingerprint") == fingerprint:
            print("Preprocessed data is current. Skipping.")
            sys.exit(0)

    print(f"Parsing {len(corpus_files)} files...")
    emails = []
    parse_errors = 0
    for path in corpus_files:
        try:
            em = parse_email(str(path), str(REPO_ROOT))
            emails.append(em)
        except Exception as e:
            print(f"  WARN: failed to parse {path}: {e}", file=sys.stderr)
            parse_errors += 1

    total_files = len(corpus_files)

    for em in emails:
        em["normalized_subject"] = normalize_subject(em.get("subject", ""))

    print(f"Deduplicating {len(emails)} parsed emails...")
    deduped = deduplicate(emails)
    removed = len(emails) - len(deduped)
    print(f"  Removed {removed} duplicates. {len(deduped)} remain.")

    print("Grouping into threads...")
    threads = group_into_threads(deduped)
    print(f"  Found {len(threads)} threads.")

    slimmed_threads = [slim_thread(t) for t in threads]

    # Injection guard: exclude any email whose body matches a known injection
    # pattern, then drop threads that become empty.
    guard_entries: list[dict] = []
    clean_threads: list[dict] = []
    for thread in slimmed_threads:
        clean_emails = []
        for email in thread["emails"]:
            matches = inject_guard.scan_text(email.get("body", ""))
            if matches:
                guard_entries.append({
                    "file_path": email.get("file_path", ""),
                    "matches": [
                        {"pattern_name": m["pattern_name"], "matched_text": m["matched_text"]}
                        for m in matches
                    ],
                })
                print(f"  INJECTION GUARD: excluded {email.get('file_path', '?')} "
                      f"({len(matches)} pattern(s) matched)")
            else:
                clean_emails.append(email)
        if clean_emails:
            thread["emails"] = clean_emails
            clean_threads.append(thread)

    if guard_entries:
        INJECTION_GUARD_LOG.parent.mkdir(parents=True, exist_ok=True)
        with open(INJECTION_GUARD_LOG, "w", encoding="utf-8") as f:
            for entry in guard_entries:
                f.write(json.dumps(entry) + "\n")
        print(f"  Injection guard excluded {len(guard_entries)} email(s). "
              f"Log: {INJECTION_GUARD_LOG.relative_to(REPO_ROOT)}")
    elif INJECTION_GUARD_LOG.exists():
        INJECTION_GUARD_LOG.unlink()

    batches = pack_into_batches(clean_threads, TARGET_CHARS_PER_BATCH)
    print(f"  Packed into {len(batches)} batches (target {TARGET_CHARS_PER_BATCH:,} chars each).")

    BATCHES_DIR.mkdir(parents=True, exist_ok=True)

    batch_meta = []
    written = 0
    skipped = 0
    for i, batch_threads in enumerate(batches):
        batch_path = BATCHES_DIR / f"batch_{i:03d}.json"
        email_count = sum(t["email_count"] for t in batch_threads)

        char_count = sum(_thread_chars(t) for t in batch_threads)

        if batch_is_current(batch_path, corpus_mtime):
            skipped += 1
        else:
            batch_obj = {
                "batch_id": i,
                "thread_count": len(batch_threads),
                "email_count": email_count,
                "char_count": char_count,
                "threads": batch_threads,
            }
            with open(batch_path, "w", encoding="utf-8") as f:
                json.dump(batch_obj, f, indent=2, ensure_ascii=False)
            written += 1

        batch_meta.append({
            "batch_id": i,
            "path": str(batch_path.relative_to(REPO_ROOT)),
            "thread_count": len(batch_threads),
            "email_count": email_count,
            "char_count": char_count,
        })

    no_date = sum(1 for em in deduped if em.get("date") is None)
    char_counts = [b["char_count"] for b in batch_meta]

    manifest = {
        "processed_at": datetime.now(tz=timezone.utc).isoformat(),
        "corpus_fingerprint": fingerprint,
        "total_files": total_files,
        "deduplicated_count": len(deduped),
        "duplicates_removed": removed,
        "parse_errors": parse_errors,
        "no_date_count": no_date,
        "batch_count": len(batches),
        "batches": batch_meta,
    }
    with open(MANIFEST_PATH, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)

    print(f"Wrote {written} batch file(s), skipped {skipped} current.")
    print(f"Char counts per batch: min={min(char_counts):,}, max={max(char_counts):,}, avg={sum(char_counts)//len(char_counts):,}")
    print(f"Manifest written to {MANIFEST_PATH.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
