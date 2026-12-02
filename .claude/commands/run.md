Run the full observation-agent pipeline on the Enron email corpus. Execute each stage in order. Use the Bash tool for deterministic Python steps and the Agent tool for model-driven subagents.

## Stage 1 — Preprocess

```bash
python preprocess/preprocess.py
```

The script is idempotent: if `data/manifest.json` is newer than the corpus, it exits immediately. Report its output.

## Stage 2 — Batch analysis (parallel, groups of 11)

Read `data/manifest.json` to get the batch list. Then check what findings files already exist:

```bash
ls data/findings/
```

For each `batch_NNN` in the manifest that does NOT have a corresponding `data/findings/batch_NNN_findings.json`, spawn a `batch-analyzer` subagent. The input message to each subagent should be:

```
Analyze data/batches/batch_NNN.json
```

Spawn missing batches in groups of 11, waiting for each group to finish before starting the next. Send all 11 Agent tool calls in a single message so they run in parallel within the group. This prevents rate limiting from launching too many subagents at once.

Example: if batches 000–021 are all missing, send one message with Agent calls for 000–010, wait for all 11 to finish, then send 011–021. If all findings files already exist, report "batch analysis current — skipping" and move on.

After all batch subagents complete, run:

```bash
python validate/compute_hours.py
```

This converts each process's `hours_per_event` × `events_per_month` into `hours_per_month` in-place. Report its output.

## Stage 3 — Synthesis

After all batch findings files exist, check if synthesis is needed:

```bash
ls -t data/report.json data/findings/ 2>/dev/null | head -5
```

If `data/report.json` does not exist, or any findings file is newer than it, spawn the `synthesis` subagent with the message:

```
Synthesize all batch findings from data/findings/ and write data/report.json
```

After the synthesis subagent returns, run the merge script to assemble the per-process files into `data/report.json`:

```bash
python validate/merge_report.py
```

Report its output. If the merge script fails, stop and report the error.

Otherwise report "synthesis current — skipping".

## Stage 4 — Citation validation and repair

```bash
python validate/validate.py

Then repair any invalid citations by finding their best-matching verbatim window in the source file:

python validate/repair.py

Then re-run validation to confirm:

python validate/validate.py

Report the final pass/fail counts. If any citations still fail after repair, stop and report them — a persistent failure means the source file doesn't contain anything resembling the quote (wrong file path, not just a wording issue).
```

## Stage 5 — Artifact drafting

```bash
python artifacts/filter_processes.py
```

This prints a JSON array of processes with `dollars_per_month >= 800` that do not yet have a draft email in `data/artifacts/`, plus a summary line. If the array is empty, report "artifacts current — skipping" and proceed to Stage 6.

For each process in the list, spawn an `artifact-drafter` subagent with:

```
Draft artifact email for process ID: <process_id>
```

Spawn in groups of 11, using the same parallel pattern as Stage 2. After all subagents finish, list `data/artifacts/` and report the total file count.

## Stage 6 — Launch dashboard

Start the dashboard dev server in the background:

```bash
cd dashboard && npm run dev &
```

Wait up to 10 seconds for the server to be ready by polling for the port:

```bash
for i in $(seq 1 10); do curl -s http://localhost:5173 > /dev/null && echo "ready" && break || sleep 1; done
```

Report the URL (`http://localhost:5173`) and confirm the server is running.