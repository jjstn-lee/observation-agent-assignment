# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack

React + TypeScript + Tailwind CSS, with shadcn/ui and other React UI libraries permitted. Backend: Python stdlib HTTP server (`http.server`) serving the built assets and `data/report.json`. No paid dependencies.

## Users

Two audiences, weighted equally:

1. **Executive reviewer ("client president"):** a senior business stakeholder opening the dashboard to evaluate automation ROI. They need to trust the headline numbers immediately, understand what processes are costing the company, and feel confident the evidence is real — without having to dig.

2. **Assignment evaluator:** a technically literate reviewer verifying that every cited claim traces back to a real source file, that dollar arithmetic is correct, and that the pipeline design holds up under inspection. Drill-through must work; citation validity must be visible.

## Product Purpose

The dashboard presents the output of an AI-driven email corpus analysis: a ranked list of recurring business processes identified in 3,240 Enron emails, each with an estimated time cost, projected dollar savings at $85/hr, and verbatim citations traceable to the original email files. It makes the analysis actionable by surfacing the top automation opportunities and letting any claim be verified in one click.

## Positioning

Every ranked finding is backed by a verbatim quote from a specific email file, validated by deterministic fuzzy matching at ≥90% similarity. The pipeline is auditable end-to-end: source → batch analysis → synthesis → citation validation → dashboard. No claim ships without traceable evidence.

## Operating Context

- Desktop browser only — no mobile layout
- Runs locally on `localhost` after `python dashboard/server.py`
- Data source: `data/report.json` (25 ranked processes + weak signals, `citation_valid` flags per citation)
- Corpus files at `corpus/` are served statically for drill-through
- One-command pipeline via `/run` (preprocess → batch analysis → synthesis → citation validation → dashboard)
- Reviewed in a browser, potentially screen-shared or demoed

## Capabilities and Constraints

- Dollar total = `sum(hours_per_month × $85)` — computed in JS, not stored in report
- Each citation has a `citation_valid` boolean — valid vs. invalid must be visually distinct
- Corpus file drill-through: clicking a citation opens the raw email file in the browser
- Weak signals (unconfirmed observations) are a separate section from ranked processes
- No authentication, no persistence, no user accounts
- Must load and render without an internet connection

## Evidence on Hand

- `data/report.json`: 25 processes ranked by `hours_per_month`, 15 weak signals, 54/57 citations validated
- `data/validation_report.json`: pass rate 94.7%, 3 confirmed hallucinations flagged
- `corpus/`: 3,240 raw email files, served statically for drill-through

## Product Principles

1. **Evidence over assertion.** Every number on the dashboard has a source. The UI makes the chain from claim to corpus file traversable in one click.
2. **Executive clarity, evaluator depth.** The top of the page earns trust with clean headlines; below the fold, every detail is there for the person who checks.
3. **Determinism is a feature.** Dollar arithmetic, citation validation, and server logic are code, not model output. The dashboard is the last deterministic stage of a pipeline designed to keep the model out of anything that must be exactly right.
