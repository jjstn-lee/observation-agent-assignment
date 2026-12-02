#!/usr/bin/env python3
"""Compute hours_per_month from structured fields output by batch-analyzer.

Arithmetic performed here (not by the model):
- hours_per_month = round(hours_per_event * events_per_month, 1)
"""

import glob
import json
import sys
from pathlib import Path

FINDINGS_GLOB = "data/findings/batch_*_findings.json"


def compute_hours(hours_per_event: float, events_per_month: float) -> float:
    return round(hours_per_event * events_per_month, 1)


def main():
    paths = sorted(glob.glob(FINDINGS_GLOB))
    if not paths:
        print("no findings files found", file=sys.stderr)
        sys.exit(1)

    updated = 0
    skipped = 0
    for path in paths:
        data = json.loads(Path(path).read_text())
        changed = False
        for proc in data.get("processes", []):
            if "hours_per_event" in proc and "events_per_month" in proc:
                proc["hours_per_month"] = compute_hours(
                    proc["hours_per_event"], proc["events_per_month"]
                )
                changed = True
            # Legacy format: hours_per_month already present as a float — leave as-is.
        if changed:
            Path(path).write_text(json.dumps(data, indent=2))
            updated += 1
        else:
            skipped += 1

    print(f"compute_hours: {updated} files updated, {skipped} skipped (legacy format)")


if __name__ == "__main__":
    main()
