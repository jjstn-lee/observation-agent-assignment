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

<!-- impeccable:design-map -->
Name: Process Intelligence Dashboard
Colors: primary: navy #1e3a5f; secondary: valid-green #2a7a4f; tertiary: invalid-red #c0392b; neutral: parchment #fafaf8; primary: navy-light #2a5080; neutral: footnote-bg #f4f4f0 (+6 more in the sidecar)
Fonts: IBM Plex Mono (display); IBM Plex Sans Condensed (headline, title, body, label)
Spacing: xs 2px, sm 4px, md 8px, lg 12px, xl 16px, 2xl 32px
Radius: none 0px, micro 1px, xs 2px, scroll 3px
North Star: "The Actuarial Opinion Letter"
Rules:
- The Navy-Chrome-Only Rule. Navy (#1e3a5f) is restricted to the top bar background, the $/Mo value column tint, and left border stripes on valid citations.
- The Two-State Validity Rule. #2a7a4f and #c0392b appear only as validity stamps and their associated count tokens.
- The Mono-Numeric Rule. Every column displaying a quantity — hours per month, dollars per month, corroboration ratio, citation count — uses IBM Plex Mono with font-feature-settings "tnum" active.
- The No-Display-Face Rule. No system font faces (Georgia, Times, Arial) appear anywhere.
- The No-Shadow Rule. No `box-shadow` or `drop-shadow` is applied to any element.
- The Zero-Radius Rule. Interactive and structural elements carry no border-radius.
Don't:
- Don't use box-shadow or drop-shadow on any element.
- Don't apply border-radius to any interactive element (rows, buttons, banners, containers).
- Don't use navy (#1e3a5f) as a panel fill, section background, or decorative block color anywhere outside the top bar.
- Don't use IBM Plex Sans Condensed for numeric column values.
- Don't introduce a third typeface, a system display face, or an icon font.
- Don't add rounded cards, floating panels, or any grid-of-cards layout.
Do:
- Do use IBM Plex Mono (font-feature-settings "tnum") for every numeric value: hours, dollars, ratios, counts, percentages.
- Do use the 7-column CSS Grid template (`36px minmax(220px,1fr) 88px 96px 68px 76px 68px`) for both the header row and all data/footnote rows so columns align throughout the table.
- Do apply navy (#1e3a5f) text exclusively to dollar-denominated values and citation left-border stripes — the color carries the meaning "monetary" and "verified."
- Do use footnote-bg (#f4f4f0) as the tonal step for all expanded/recessed content blocks; it is the only depth mechanism.
- (+2 more)
Full: .impeccable/design-full.md (read a section when you need its detail)
