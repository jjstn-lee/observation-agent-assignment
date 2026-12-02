#!/usr/bin/env python3
"""Merge per-process files and report header into data/report.json.

Arithmetic performed here (not by the model):
- hours_per_month: average of hours_per_month_estimates per process
- total_hours_per_month: sum of all process hours_per_month values
- process_count: len(processes)
- Processes re-sorted by hours_per_month descending after averaging
"""

import glob
import json
import os
import sys

HEADER = "data/report_header.json"
PROCESSES_DIR = "data/processes"
OUTPUT = "data/report.json"


def _resolve_hours(proc: dict) -> None:
    """Compute hours_per_month from estimates list (new format) or leave as-is (legacy)."""
    estimates = proc.pop("hours_per_month_estimates", None)
    if estimates:
        proc["hours_per_month"] = round(sum(estimates) / len(estimates), 1)
    # Legacy format: hours_per_month already present as a float — keep it.


def main():
    if not os.path.exists(HEADER):
        print(f"error: {HEADER} not found — synthesis may not have completed", file=sys.stderr)
        sys.exit(1)

    with open(HEADER) as f:
        report = json.load(f)

    process_files = sorted(glob.glob(os.path.join(PROCESSES_DIR, "chunk_*.json")))
    if not process_files:
        # Fall back to legacy one-process-per-file format
        process_files = sorted(glob.glob(os.path.join(PROCESSES_DIR, "proc_synth_*.json")))
    if not process_files:
        print(f"error: no process files found in {PROCESSES_DIR}/", file=sys.stderr)
        sys.exit(1)

    processes = []
    for path in process_files:
        with open(path) as f:
            data = json.load(f)
        if isinstance(data, list):
            processes.extend(data)
        else:
            processes.append(data)

    # Compute hours_per_month from raw estimates, then sort and total.
    for proc in processes:
        _resolve_hours(proc)

    processes.sort(key=lambda p: p.get("hours_per_month", 0), reverse=True)

    report["processes"] = processes
    report["process_count"] = len(processes)
    report["total_hours_per_month"] = round(
        sum(p.get("hours_per_month", 0) for p in processes), 1
    )

    with open(OUTPUT, "w") as f:
        json.dump(report, f, indent=2)

    # Clean up temp files
    os.remove(HEADER)
    for path in process_files:
        os.remove(path)
    # Also clean up any leftover files from either format
    for leftover in glob.glob(os.path.join(PROCESSES_DIR, "*.json")):
        os.remove(leftover)
    if os.path.isdir(PROCESSES_DIR) and not os.listdir(PROCESSES_DIR):
        os.rmdir(PROCESSES_DIR)

    print(
        f"merge complete: {len(processes)} processes, "
        f"{report['total_hours_per_month']} hrs/month total → {OUTPUT}"
    )


if __name__ == "__main__":
    main()
