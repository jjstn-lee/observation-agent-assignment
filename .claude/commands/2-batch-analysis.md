Re-run the batch analysis stage only. Use this to recover from a partial run where some batch-analyzer subagents failed or were skipped.

## Step 1 — Check prerequisites

Confirm the preprocessor has already run:

```bash
ls data/manifest.json data/batches/batch_000.json 2>/dev/null
```

If either file is missing, run the preprocessor first:

```bash
python preprocess/preprocess.py
```

## Step 2 — Identify missing findings

```bash
ls data/findings/
```

Read `data/manifest.json` to get the full batch list. For each `batch_NNN` in the manifest, check whether `data/findings/batch_NNN_findings.json` exists.

## Step 3 — Spawn missing batch analyzers (parallel)

For each batch WITHOUT a findings file, spawn a `batch-analyzer` subagent. The input message to each subagent should be:

```
Analyze data/batches/batch_NNN.json
```

Spawn missing batches in groups of 11. Send all 11 Agent tool calls in a single message so they run in parallel within the group, then wait for all 11 to finish before sending the next group. This prevents rate limiting from launching too many subagents at once.

If all findings files already exist, report "all batches already analyzed" and stop.

## Step 4 — Compute hours

After all subagents complete, run:

```bash
python validate/compute_hours.py
```

This converts each process's `hours_per_event` × `events_per_month` into `hours_per_month` in-place. Report its output.

## Step 5 — Report

List the findings directory:

```bash
ls -la data/findings/
```

Report how many findings files now exist vs. how many batches are in the manifest.
