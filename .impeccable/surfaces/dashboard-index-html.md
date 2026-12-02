---
version: 1
slug: "dashboard-index-html"
primary_target: "dashboard/index.html"
related_targets: []
---

## Scope
dashboard/index.html · Operate mode · Primary surface of the Process Intelligence Dashboard.

## Audience and job
Two users weighted equally: an executive reviewing automation ROI (needs to trust headline numbers fast) and an assignment evaluator verifying that every citation traces back to a real source file and that dollar arithmetic is correct.

## Direction contract

THESIS: An actuarial opinion's ruled table grammar applied to a business process intelligence dashboard. The category-default floating card grid is refused in favor of a continuous dense ruled table where every row is a finding and every expanded row is a formal evidence footnote — exactly how an actuary documents evidence.

OWN-WORLD: Off-white (#fafaf8) ground, hairline rules (#d0d0cc) as the visual skeleton. Deep navy (#1e3a5f) owns chrome — top bar and column headers. IBM Plex Mono (tabular) for all numeric columns: hours, dollars, corroboration ratio. IBM Plex Sans Condensed for labels and descriptions. Tracked all-caps for section heads (not kickers — column labels and section separators). 3px fill bar embedded in numeric cells encodes magnitude. Citation validity: green ✓ Verified or red ✗ VOID inline in the footnote block. Raised: VOID/✓ stamp vocabulary from jet-age ticket wallet; magnitude bar from labanotation; committed fill ratio from metro tiles.

STORY: The visitor reads three top-line figures immediately — total hours, total dollars, citation pass rate. They scan the ranked table (processes ordered by monthly dollar value). Clicking a row expands it inline as a findings footnote: verbatim quote, source file path, verification mark. Clicking the file path opens the raw email in a new tab. Weak signals and validation banner are below the fold.

FIRST VIEWPORT: Deep-navy top bar (product name left, metadata right, no decorative elements). Three-stat horizontal row with hairline separators — recoverable hours, monthly dollar value in navy, citation pass rate. Full-width process table fills the remainder. Table header in tracked small caps. First row expanded as a footnote to demonstrate the mechanism on load. Each row: rank, process name + description, hours/month with inline bar, dollars/month with inline bar, frequency, corroboration (N/17), automation potential badge.

FORM: Candidate 4 of ordered list; Actuarial opinion letter. seed: 4af18a190387c812.

FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance.
