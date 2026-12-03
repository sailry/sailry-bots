---
name: frontend-design-craft
title: Frontend Design
description: Build polished frontends using concrete anti-AI-slop rules, semantic token recipes, and 7-state interaction discipline
---
# Frontend Design Craft

Use this skill when building new pages, refactoring complex layouts, or elevating frontend visual and interactive quality.

## Core Execution Rules
1. **Anchor to existing tokens first**: Reuse the codebase's semantic theme variables and shared components; avoid hardcoded colors or generic purple-gradient templates.
2. **Eliminate layout clutter & shift**: Avoid nested card boxes, enforce `min-width: 0` + clean single-line ellipsis on flex children, keep transitions snappy (`120–200ms`) with zero layout jitter.
3. **Ship all 7 states cleanly**: Empty, loading/skeleton, error/retry, disabled, long-text overflow, responsive/narrow pane layout, and accessible keyboard focus.
4. **Verify in real rendered output**: Check alignment, spacing rhythm, and contrast across both dark and light modes.

## Progressive-Disclosure Reference Manuals
Load these bundled references on demand for deep layout, palette, or aesthetic passes:
- `references/anti-slop-banlist.md` — Concrete AI clichés to eliminate and exact replacements.
- `references/palette-and-typography.md` — Contrast targets, semantic token roles, and tabular-numeral typography recipes.
- `references/layout-and-states.md` — `4/8px` grid spacing, zero-CLS rules, and 7-state verification checklist.
