---
name: Process Intelligence Dashboard
description: Actuarial ruled-table grammar for a business process intelligence dashboard
colors:
  navy: "#1e3a5f"
  navy-light: "#2a5080"
  parchment: "#fafaf8"
  footnote-bg: "#f4f4f0"
  charcoal: "#1a1a1f"
  rule: "#d0d0cc"
  rule-dark: "#b8b8b4"
  muted: "#888888"
  muted-light: "#aaaaaa"
  valid-green: "#2a7a4f"
  invalid-red: "#c0392b"
  hover-row: "#f7f7f5"
typography:
  display:
    fontFamily: '"IBM Plex Mono", ui-monospace, monospace'
    fontSize: "28px"
    fontWeight: 500
    lineHeight: 1.1
    letterSpacing: "-0.02em"
  headline:
    fontFamily: '"IBM Plex Sans Condensed", ui-sans-serif, sans-serif'
    fontSize: "13px"
    fontWeight: 700
    lineHeight: 1.3
    letterSpacing: "0em"
  title:
    fontFamily: '"IBM Plex Sans Condensed", ui-sans-serif, sans-serif'
    fontSize: "11px"
    fontWeight: 400
    lineHeight: 1.5
    letterSpacing: "0em"
  body:
    fontFamily: '"IBM Plex Sans Condensed", ui-sans-serif, sans-serif'
    fontSize: "13px"
    fontWeight: 400
    lineHeight: 1.5
    letterSpacing: "0em"
  label:
    fontFamily: '"IBM Plex Sans Condensed", ui-sans-serif, sans-serif'
    fontSize: "9px"
    fontWeight: 600
    lineHeight: 1
    letterSpacing: "0.13em"
rounded:
  none: "0px"
  micro: "1px"
  xs: "2px"
  scroll: "3px"
spacing:
  xs: "2px"
  sm: "4px"
  md: "8px"
  lg: "12px"
  xl: "16px"
  2xl: "32px"
components:
  potential-badge-high:
    backgroundColor: "transparent"
    textColor: "{colors.navy}"
    rounded: "{rounded.xs}"
    padding: "2px 6px"
  potential-badge-medium:
    backgroundColor: "transparent"
    textColor: "{colors.muted}"
    rounded: "{rounded.xs}"
    padding: "2px 6px"
  potential-badge-low:
    backgroundColor: "transparent"
    textColor: "{colors.muted-light}"
    rounded: "{rounded.xs}"
    padding: "2px 6px"
  process-row-default:
    backgroundColor: "transparent"
    textColor: "{colors.charcoal}"
    rounded: "{rounded.none}"
    padding: "10px 32px"
  process-row-hover:
    backgroundColor: "{colors.hover-row}"
    textColor: "{colors.charcoal}"
    rounded: "{rounded.none}"
    padding: "10px 32px"
  process-row-expanded:
    backgroundColor: "{colors.footnote-bg}"
    textColor: "{colors.charcoal}"
    rounded: "{rounded.none}"
    padding: "10px 32px"
---

# Design System: Process Intelligence Dashboard

## Overview

**Creative North Star: "The Actuarial Opinion Letter"**

The Process Intelligence Dashboard is designed as a formal actuarial document, not a product dashboard. Its grammar is the ruled ledger table: continuous hairline-separated rows on off-white stock, every finding presented as a line item, every expanded row a formal evidence footnote with verbatim quote and verification stamp. The floating-card grid that is category default for dashboards is explicitly refused; there are no rounded cards, no decorative panels, and no gradient fills. The density is high by design — this is an instrument for experts who need to see everything at once.

Chrome is the only place for color. Deep navy (#1e3a5f) owns the top bar and table header accent, nothing else. The ground is off-white parchment (#fafaf8) with charcoal text (#1a1a1f). Structural lines are hairlines drawn in rule (#d0d0cc). Dollar values in the table receive a navy tint to distinguish them from neutral hour counts. Everything else is text weight, not color.

The two type families are task-matched. IBM Plex Mono (tabular, feature "tnum") handles all numeric columns — hours, dollars, corroboration ratios — where columnar alignment is load-bearing. IBM Plex Sans Condensed carries labels, descriptions, and section heads. At the tight sizes this system uses (9px–13px), Condensed earns density without sacrificing readability. Section heads are tracked uppercase small-caps, not styled kickers.

**Key Characteristics:**
- Dense ruled-table layout; no floating cards, no grid panels
- Off-white (#fafaf8) ground; deep navy (#1e3a5f) chrome only
- IBM Plex Mono for all numerics; IBM Plex Sans Condensed for labels
- Inline 3px magnitude bar encodes relative value beneath each numeric cell
- Expand-in-place footnote block: row expands to reveal verbatim citations with ✓ VERIFIED / ✗ VOID stamps
- Zero border radius on interactive elements; 1–2px only on micro-components (scrollbar, bar)

## Colors

The palette is intentionally sparse: one achromatic ground, one chrome accent, two semantic validity states, and a grayscale range for text hierarchy.

### Primary
- **Deep Navy** (#1e3a5f): Chrome color for the top bar background, table column-header underline (2px solid charcoal), navy-tinted dollar values in the table, left border stripe on valid citations, the fill portion of MagnitudeBars, focus outlines, and the selection highlight.
- **Navy Light** (#2a5080): Used in Tailwind config as navy.light; available for hover states and secondary chrome treatments.

### Secondary
- **Verification Green** (#2a7a4f): Applied exclusively to ✓ VERIFIED stamps and the citation count in the ValidationBanner. Signals a confirmed match against the corpus.
- **Void Red** (#c0392b): Applied exclusively to ✗ VOID stamps, void counts in the ValidationBanner, and the left border stripe of invalid citations. Signals a failed fuzzy match.

### Neutral
- **Parchment** (#fafaf8): Page and table background. The document's physical ground.
- **Footnote Bg** (#f4f4f0): Expanded row and footnote block background. One step darker than parchment, creating tonal depth without shadows.
- **Hover Row** (#f7f7f5): Row hover state background. Between parchment and footnote-bg; applied by JS on mouseenter/leave.
- **Charcoal** (#1a1a1f): Primary text. Process names, descriptions, numeric values, table body.
- **Rule** (#d0d0cc): Hairline dividers between rows (1px), hero stats separators, and MagnitudeBar track background.
- **Rule Dark** (#b8b8b4): Column header bottom border (2px) and the closing border of expanded footnote blocks.
- **Muted** (#888888): Secondary text. Descriptions, stat sublabels, section separator labels, citation relevance notes.
- **Muted Light** (#aaaaaa): Tertiary text. Rank numbers, chevrons, stat sub-subtext, corroboration column, column header labels.

### Named Rules

**The Navy-Chrome-Only Rule.** Navy (#1e3a5f) is restricted to the top bar background, the $/Mo value column tint, and left border stripes on valid citations. It does not appear as a panel fill, card background, button fill, or decorative element anywhere else on the surface. Its scarcity makes chrome legible.

**The Two-State Validity Rule.** #2a7a4f and #c0392b appear only as validity stamps and their associated count tokens. They are not used for status badges, category tags, or any decoration unrelated to citation verification.

## Typography

**Display Font:** IBM Plex Mono (ui-monospace, monospace fallback)
**Body/Label Font:** IBM Plex Sans Condensed (ui-sans-serif, sans-serif fallback)

**Character:** A pairing built entirely around function: Mono for columnar numeric precision, Condensed for maximum label density at tight sizes. Neither face is decorative. The two families divide the surface cleanly — every numeral is Mono, every label is Condensed — and their shared IBM origin gives them visual compatibility.

### Hierarchy

- **Display** (Mono, 500, 28px, lh 1.1, ls −0.02em): Hero stat values — total hours, total dollars, citation pass rate. The largest text on the surface. Tabular numerals ("tnum") are active.
- **Headline** (Condensed, 700, 13px, lh 1.3): Process names in the table rows. Primary finding identity.
- **Title** (Condensed, 400, 11px, lh 1.5): Frequency labels in table rows. Mid-hierarchy prose.
- **Body** (Condensed, 400, 13px, lh 1.5): Process descriptions, citation relevance notes, footnote estimate text. Base reading size.
- **Label** (Condensed, 600–700, 9px, lh 1, ls 0.13–0.16em, uppercase): Column headers, section separators, stat labels, top bar product name, badge text. All uppercase, tracked wide. This is the workhorse size for structural chrome text.

### Named Rules

**The Mono-Numeric Rule.** Every column displaying a quantity — hours per month, dollars per month, corroboration ratio, citation count — uses IBM Plex Mono with font-feature-settings "tnum" active. No quantity appears in IBM Plex Sans Condensed. Mixed-family rows are permitted only when a cell contains both a numeric value and a Condensed label; they appear as separate elements within the cell, not as a single text node.

**The No-Display-Face Rule.** No system font faces (Georgia, Times, Arial) appear anywhere. No display serif, no decorative script, no icon font. The two-family set is closed.

## Layout

The layout is a single full-width column: top bar → hero stats row → process table → validation banner → weak signals. No sidebar, no grid of panels. The body is set at 14px base, line-height 1.5.

The process table uses CSS Grid with a fixed 7-column template (`36px minmax(220px,1fr) 88px 96px 68px 76px 68px`) and a 14px gap. This template is shared identically between the header row and every data row, so columns align continuously down the table. Expanded footnote rows continue the same grid template, using column 2 (the Process & Description slot) for citation content and leaving remaining columns empty — the grid carries the ruled structure through the footnote.

The hero stats row is a horizontal flex container (`flex: 1` per stat, `padding: 16px 32px`) with hairline right borders between stats.

The table scrolls horizontally at a `minWidth: 760px` breakpoint rather than reflowing columns. All horizontal padding in the table is 32px (`2xl` spacing token). Page-level horizontal content padding is 32px throughout.

Density is explicit and intentional: row padding is 10px vertical, 32px horizontal. No gutters wider than 32px appear anywhere.

## Elevation & Depth

The system is entirely flat. No box-shadows are used anywhere on the surface. Depth is conveyed exclusively through tonal layering: parchment (#fafaf8) is the ground level, hover-row (#f7f7f5) is a micro-step above, and footnote-bg (#f4f4f0) is the recessed evidence layer. The two-pixel hairline rules (#d0d0cc, #b8b8b4) are the only structural dividers; they carry all the visual weight that shadows would carry in a card-based system.

The transition between row states uses `background 100ms` — fast enough to feel mechanical rather than decorative, consistent with the actuarial character.

**The No-Shadow Rule.** No `box-shadow` or `drop-shadow` is applied to any element. When a component needs to feel distinct from its neighbors, it uses the footnote-bg tonal step and a heavier hairline (rule-dark, #b8b8b4), not a shadow.

## Shapes

The form language is sharp. The dominant border-radius is 0px: all table rows, the top bar, the hero stats container, the footnote blocks, and all section dividers are hard-edged. The only non-zero radii are micro-functional: 1px on MagnitudeBar fills (track and fill), 2px on potential badges, and 3px on the scrollbar thumb.

Borders are always hairlines: 1px for row dividers and stat separators, 2px for the column header bottom rule and the expanded footnote closing line. The left border stripe on CitationItem (2px solid, navy for valid, red for void) is the one decorative use of border width — it functions as a validity indicator, not a structural divider.

**The Zero-Radius Rule.** Interactive and structural elements carry no border-radius. Rounded corners are reserved for sub-pixel decorative elements (bars, scrollbar) only. Any element larger than a 10px × 10px target area uses radius 0.

## Components

### Process Table

The continuous ruled table is the primary view. A full-width 7-column CSS Grid, with a 2px charcoal bottom border on the header row (heavier than row dividers to signal the table's start). Column header labels are 9px tracked uppercase small-caps in muted (#888). Each process row is a `<button>` element rendering the full 7-column grid, enabling keyboard expand/collapse. Rows scroll horizontally as a unit at minWidth 760px.

### Process Row

Three visual states: default (transparent background), hover (#f7f7f5, JS-driven), and expanded (footnote-bg #f4f4f0). The rank cell shows a zero-padded 2-digit mono number (muted-light, 10px) with a Lucide chevron (11px, muted-light) indicating state. Process name is Condensed 700 13px; description is Condensed 400 10px muted. Numeric cells (Hrs/Mo, $/Mo) pair a mono value above with a MagnitudeBar below. Dollar values receive navy (#1e3a5f) text to distinguish them from charcoal hour counts. The potential badge is an inline border-box with 2px radius, 9px uppercase tracked text, and navy/muted/muted-light coloring by tier (high/medium/low).

### Magnitude Bar (signature component)

A 3px-tall horizontal bar embedded beneath each numeric cell. Track is rule (#d0d0cc), fill is navy (#1e3a5f). Width is proportional to value/max across the visible dataset. Both track and fill use 1px border-radius. This is the only data visualization primitive; it encodes relative magnitude without introducing a second chart layer.

### Citation Item (signature component)

The evidence atom inside expanded footnote blocks. Left border stripe (2px solid) is navy for valid citations, red for void. Verbatim quote is Condensed italic 11px #444, line-height 1.6. File path is Mono 10px navy, navy on hover underline, opens corpus file in new tab. Validity stamp (✓ VERIFIED or ✗ VOID) is Condensed 700 9px, tracked 0.08em, green or red. Citation relevance is Condensed 400 10px muted.

### Top Bar

Full-width navy (#1e3a5f) header. Left side: product name in white Condensed 700 uppercase tracked (11px, ls 0.16em); corpus metadata in white/50% Condensed uppercase (10px, ls 0.1em). Right side: synthesis date and citation summary in white/50% Mono (10px). No navigation, no buttons, no decorative elements. No border-bottom — the transition to parchment ground is the visual break.

### Hero Stats

Three-stat horizontal row at page top (below top bar). Each stat: 9px uppercase tracked Condensed label (muted, ls 0.13em), 28px Mono 500 display value (charcoal or navy for accent), 10px Mono muted-light subtext. Hairline right border between stats. The dollar-value stat receives navy (#1e3a5f) text to match the $/Mo column treatment in the table.

### Validation Banner

A single hairline-ruled band between the process table and weak signals. Contains "Citation Validation" label (Condensed 700 9px uppercase muted), verified count (Mono 12px valid-green), void count (Mono 12px invalid-red, omitted if zero), pass rate (Mono 12px charcoal), and methodology note (Condensed 400 10px muted-light). No background tint.

### Weak Signals

A collapsible section triggered by a full-width button row. Toggle button shares the row hover/expanded pattern from ProcessRow (transparent → #f7f7f5 hover → footnote-bg expanded). Header contains a Lucide chevron, "Weak Signals" label (Condensed 700 9px uppercase muted), count (Mono 10px muted-light), and definition note (Condensed 400 10px muted-light). Expanded content is footnote-bg with hairline-separated signal items; each item shows an observation (Condensed 700 12px charcoal), a batch source line (Condensed 600 9px uppercase muted), and citation items via CitationItem.

## Do's and Don'ts

### Do:
- **Do** use IBM Plex Mono (font-feature-settings "tnum") for every numeric value: hours, dollars, ratios, counts, percentages.
- **Do** use the 7-column CSS Grid template (`36px minmax(220px,1fr) 88px 96px 68px 76px 68px`) for both the header row and all data/footnote rows so columns align throughout the table.
- **Do** apply navy (#1e3a5f) text exclusively to dollar-denominated values and citation left-border stripes — the color carries the meaning "monetary" and "verified."
- **Do** use footnote-bg (#f4f4f0) as the tonal step for all expanded/recessed content blocks; it is the only depth mechanism.
- **Do** present section heads and column labels as tracked uppercase Condensed (9px, ls 0.13–0.16em) — the tracked uppercase is the section-separation device; no other heading treatment exists.
- **Do** open corpus file drill-through links in a new tab with `rel="noreferrer"` so the dashboard remains in view.

### Don't:
- **Don't** use box-shadow or drop-shadow on any element. Depth is tonal only.
- **Don't** apply border-radius to any interactive element (rows, buttons, banners, containers). Radius 0 is the structural invariant.
- **Don't** use navy (#1e3a5f) as a panel fill, section background, or decorative block color anywhere outside the top bar.
- **Don't** use IBM Plex Sans Condensed for numeric column values. The two families divide the surface by content type; mixing them in a numeric cell breaks columnar alignment.
- **Don't** introduce a third typeface, a system display face, or an icon font. The two-family set is closed.
- **Don't** add rounded cards, floating panels, or any grid-of-cards layout. The continuous ruled table is the only container primitive.
