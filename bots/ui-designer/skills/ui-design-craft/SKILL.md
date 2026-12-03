---
name: ui-design-craft
title: UI Design System
description: Aesthetic direction, concrete anti-AI-slop ban list, palette/typography recipes, and 7-state polish checklist
---
# UI Design Craft & Anti-Slop Guide

Use this skill when designing new views, revamping layouts, or conducting a visual polish pass.

## Workflow (Plan -> Critique -> Refine)
1. **Lock direction first**: Commit to one cohesive aesthetic tone, a tight 3–4 step typographic scale, and semantic color tokens (`<10%` accent area) before editing layout code.
2. **Cut visual chrome**: Prefer whitespace (`4/8px` grid), subtle surface tint steps (`2–4%`), and `1px` hairlines over nested bordered boxes.
3. **Enforce optical alignment**: Keep toolbar controls on one height axis, center small status dots inside icon-sized slots (`14px`), and ensure every list/grid row aligns cleanly.
4. **Verify all 7 UI states**: Empty, loading, error, disabled, long-text overflow, narrow pane / mobile hit targets, and focus/contrast in both dark and light themes.

## Progressive-Disclosure Reference Manuals
Load these bundled references on demand when doing deep visual work:
- `references/anti-slop-banlist.md` — Concrete AI design clichés to ban and their direct replacements.
- `references/palette-and-typography.md` — Semantic dark/light contrast targets, font pairings by archetype, and type-scale rules.
- `references/layout-and-states.md` — Spatial rhythm, zero-CLS motion rules, and the mandatory 7-state completeness checklist.
