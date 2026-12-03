# NOTES.md

## Project Overview

This pipeline runs inside Claude Code and analyzes a company's email corpus to identify recurring business processes, estimate their time cost, and surface automation opportunities on a frontend dashboard. The corpus is 3,240 Enron emails — roughly 30× a single context window — so no one agent can read it all. The design flows from that constraint.

---

## Pipeline Stages

### Stage 1 — Preprocess `[Python]`

`preprocess/preprocess.py` reads `corpus/**` and:

1. Deduplicates exact-content copies
2. Groups emails into threads by normalized subject (strips `RE:`/`FW:` prefixes)
3. Slims each thread to its latest email and only the fields analyzers need
4. Runs a prompt injection guard (regex scan before any model sees the data)
5. Bin-packs threads into batches by body character count (~300K chars each)

Emails are batched across the full corpus, not sharded by sender. `batch-analyzer` subagents are meant to identify organization-level processes, not per-person activity.

---

### Stage 2 — Batch Analysis `[LLM × 11, parallel]`

The orchestrator spawns 11 `batch-analyzer` subagents in parallel. Each reads one `data/batches/batch_NNN.json` file, works through every thread, and identifies recurring operational processes. For each process it records `hours_per_event` and `events_per_month` as separate observables — not their product. Python multiplies them afterward (see arithmetic constraint below).

---

### Stage 2b — Compute Hours `[Python]`

`validate/compute_hours.py` reads `data/findings/batch_*_findings.json` and writes `hours_per_month = hours_per_event × events_per_month` back to each findings file in place.

---

### Stage 3a — Synthesis `[LLM × 1, sequential]`

The synthesis subagent reads `data/manifest.json` and all 11 findings files to produce `data/report_header.json` and a set of `data/processes/chunk_NNN.json` files.

This stage was the hardest to budget. Multiple synthesis subagents would each have an incomplete picture of the data, defeating the purpose of the stage — but one agent reading all 11 files at full fidelity fills the context window before output can begin.

**Two-pass strategy:**
- *Pass 1:* Read all 11 files, discard citation text, keep only compact fields. Group processes from different batches that describe the same real-world workflow. Decide which processes survive into the final report. Record weak signals that appear in multiple batches as corroborated (and therefore promotable).
- *Pass 2:* Re-read only the files containing survivors. Retrieve citations for those entries only. Write merged, ranked output.

Output is written in chunk files of 8 processes each (~6 writes total) rather than one monolithic JSON, to avoid context exhaustion mid-write.

---

### Stage 3b — Merge Report `[Python]`

`validate/merge_report.py` loads all chunk files, computes the average `hours_per_month` per process, re-sorts by `hours_per_month` descending, sums the total, and writes `data/report.json`.

---

### Stage 4a/4b — Citation Validation and Repair `[Python]`

`validate/validate.py` fuzzy-matches each `verbatim_quote` against its claimed source file (≥90% SequenceMatcher similarity). Results are stamped inline on `data/report.json` as `citation_valid` fields.

`validate/repair.py` runs for each `citation_valid: false` entry: a sliding-window search over the source file finds the highest-scoring window of the same length as the stored quote, then replaces the stored quote with the actual file text. Quotes below a 0.5 similarity floor are skipped (indicating a wrong `file_path`, not just a wording mismatch). After repair, `validate.py` re-runs to stamp the repaired citations.

---

### Stage 5a — Filter Processes `[Python]`

`artifacts/filter_processes.py` filters to processes with `dollars_per_month >= 800`, then subtracts any whose output file already exists in `data/artifacts/`. This threshold was chosen somewhat arbitrarily; across the development cycle, most significant processes fell above it.

---

### Stage 5b — Artifact Drafting `[LLM × N, parallel]`

One `artifact-drafter` subagent per qualifying process. Each selects 3–6 stakeholder recipients from the participants list (guided by role signals in the description) and drafts a business-professional email proposing automation. The automation section is omitted entirely when `automation_potential` is not `"high"`.

---

### Stage 6 — Dashboard `[Frontend]`

Presents the pipeline output as a ranked, ruled-table dashboard. Developed using [Impeccable](https://impeccable.style/#language), which handled the visual design so I could focus on the pipeline.

---

## Subagent Design

Three subagent types carry all model work. Each is defined as a `.claude/agents/*.md` file with its own frontmatter (`model`, `tools`). All three are pinned to `claude-sonnet-4-6` with only `Read` and `Write` — no shell access, no broader tool surface.

**batch-analyzer** (11 instances, parallel): Each instance receives one pre-stripped batch JSON — only the fields it actually needs (`from`, `to`, `body`, `file_path`, `email_count`), with bodies capped at 20K chars. It outputs two separate numeric observables (`hours_per_event`, `events_per_month`) rather than their product. The split matters: the CLAUDE.md constraint prohibits delegating arithmetic to a model, and `hours_per_event × events_per_month` is arithmetic. Python multiplies them afterward.

**synthesis** (1 instance, sequential): A single instance sees all 11 findings files — multiple instances would each have an incomplete picture. Context budget is managed via the two-pass strategy described above. The agent collects raw `hours_per_month_estimates` as a list rather than averaging them; `merge_report.py` computes the mean. Output is written in chunk files of 8 processes each to avoid context exhaustion mid-write.

**artifact-drafter** (N instances, parallel): One per qualifying process. Each instance reads `data/report.json` and finds its specific process by ID. It has no knowledge of other processes or pipeline state. This is the simplest of the three: the agent definition is essentially a formatting spec for the email it produces.

---

## Important Decisions

### Context Budgeting

`batch_NNN.json` files target ~300K body characters, but `char_count` only measures email body text — it doesn't include `from`/`to` arrays, file paths, or other metadata, so a few batches cut it closer to the token limit than the number suggests.

11 batch-analyzer subagents run in parallel, but this number was chosen somewhat arbitrarily. The Claude Code documentation says up to 20 subagents can be spawned at a time, but attempting 20 caused the pipeline to stall. I could not find documentation explaining the limit, so I started at 10. For this specific corpus the orchestrator had one leftover batch running in a separate pass, which was wasteful — so I bumped the group size to 11. A smarter implementation would derive the group size from corpus size dynamically.

### Arithmetic Constraint

Claude Code was persistent about doing arithmetic in model prompts even when explicitly prohibited by CLAUDE.md and reiterated in conversation. The violations required multiple manual reviews and a dedicated audit pass to catch. All three that were found — batch-level hours computation, synthesis averaging, and dollar calculation — were caught by reviewing agent prompts against the stated constraint, not by observing wrong outputs in the data.
