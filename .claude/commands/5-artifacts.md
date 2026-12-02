Run the artifact drafting stage of the observation-agent pipeline.

## Step 1 — Filter qualifying processes

```bash
python artifacts/filter_processes.py
```

This prints a JSON array of processes with `dollars_per_month >= 800` that do not yet have a draft email in `data/artifacts/`. It also prints a summary line to stderr.

Parse the JSON output. If the array is empty, report "artifacts current — skipping" and stop.

## Step 2 — Spawn artifact-drafter subagents (parallel, groups of 10)

For each process in the list, spawn one `artifact-drafter` subagent with the message:

```
Draft artifact email for process ID: <process_id>
```

Spawn in groups of 10 — send all calls in a single message so they run in parallel within the group, then wait for the group to finish before sending the next. This follows the same pattern as Stage 2 batch analysis.

## Step 3 — Report

After all subagents complete:

```bash
ls data/artifacts/
```

Report the total number of artifact files now in `data/artifacts/`.
