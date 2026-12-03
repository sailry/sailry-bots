# Palette, Contrast & Typography Recipes

## 1. Semantic Token Discipline (Dark & Light)
Always reuse the host app's semantic theme tokens first. When creating a bespoke web surface, lock 6 roles before coding:

1. **Canvas**: Base page background (dark `#0D0F12`–`#141619`, light `#F8F9FB`–`#FFFFFF`).
2. **Surface**: Elevated panel/card (`+2.5%` to `+4%` white overlay in dark mode; `#FFFFFF` with subtle border in light mode).
3. **Border / Hairline**: Crisp 1px separator (`rgba(255,255,255,0.08–0.12)` dark; `rgba(15,23,42,0.08–0.12)` light).
4. **Primary Ink**: High-contrast text (`>= 7:1` for headings/body, e.g. `#F2F4F7` dark / `#111827` light).
5. **Muted Ink**: Secondary metadata & section headers (`>= 4.5:1` WCAG AA, never unreadable faint gray).
6. **Single Accent + Semantic States**: One intentional primary action color; reserve green/amber/red strictly for real status (`success`, `warning`, `danger`), tinted at `10–14%` alpha for soft badges.

## 2. Typography Pairings by Product Archetype
- **Precision Developer / Desktop Workspace**: Clean humanist/neo-grotesque UI sans (`Geist`, `SF Pro`, `PingFang SC`, `Noto Sans SC`) + crisp monospace (`JetBrains Mono`, `SF Mono`) for IDs, commits, paths, and tabular numerals (`font-variant-numeric: tabular-nums`).
- **Editorial / Documentation / Knowledge**: Expressive serif or geometric display heading (`Newsreader`, `Instrument Serif`, `Source Han Serif`) paired with neutral sans body (`15–16px`, `line-height: 1.65`, measure `62–72ch`).
- **Data / Monitoring / Ops Dashboard**: Compact UI sans (`14px` base) + tabular numerals (`tnum`) on every metric, latency, count, and timestamp so numbers never jitter horizontally on refresh.

## 3. Scale & Weight Rules
- Keep line height generous: `1.25–1.35` for display headings, `1.45–1.6` for multi-line body copy.
- Never pair low contrast (`<4.5:1`) with thin weights (`300`).
- Use tabular numerals (`tnum`) on all timers, counts, percentages, and timestamps.
