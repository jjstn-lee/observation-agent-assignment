#!/usr/bin/env python3
"""Filter report.json to processes above the $800/month artifact threshold.

Outputs a JSON array (to stdout) of process objects that qualify and do not
yet have a draft email artifact, plus a human-readable summary line.

Usage:
    python artifacts/filter_processes.py
"""

import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
REPORT_PATH = REPO_ROOT / "data" / "report.json"
ARTIFACTS_DIR = REPO_ROOT / "data" / "artifacts"
THRESHOLD = 800.0


def main() -> None:
    if not REPORT_PATH.exists():
        print("ERROR: data/report.json not found — run synthesis first", file=sys.stderr)
        sys.exit(1)

    report = json.loads(REPORT_PATH.read_text())
    processes = report.get("processes", [])

    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)

    qualifying = [p for p in processes if p.get("dollars_per_month", 0.0) >= THRESHOLD]
    needs_draft = [
        p for p in qualifying
        if not (ARTIFACTS_DIR / f"{p['id']}_email.md").exists()
    ]

    print(json.dumps(needs_draft, indent=2))
    print(
        f"{len(qualifying)} qualifying processes, {len(needs_draft)} need drafting",
        file=sys.stderr,
    )


if __name__ == "__main__":
    main()
