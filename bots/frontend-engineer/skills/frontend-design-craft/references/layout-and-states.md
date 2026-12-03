# Layout Rhythm, Motion & 7-State Completeness Checklist

## 1. Spatial Rhythm (`4px / 8px` Grid)
- **Tight coupling** (icon + label, label + input): `4–8px`
- **Card / row internal padding**: `10–16px` (`12–16px` for desktop cards, `14–16px` for mobile list rows)
- **Section separation**: `16–24px` (use space before adding divider lines)
- **Equal-width / equal-height grids**: For metric/fact tiles or filter tabs, use CSS Grid / `Expanded` / `ui.Grid` so rows never leave awkward ragged gaps.
- **Browser-bar / dense toolbars**: Keep source picker, search box, filter select, and icon actions on one flush height (`28–32px`) inside a `40px` header band with subtle bottom hairline.

## 2. Motion & Zero Layout Shift (CLS)
- Keep hover/press/expand transitions crisp (`120–200ms`, ease-out).
- Never animate layout width/padding per character or split inline pills across frames (causes visible jitter).
- Reserve space for hover-revealed controls (or overlay cleanly in a fixed-width slot) so hovering a list row never shifts text horizontally.

## 3. Mandatory 7-State Checklist (Verify Before Done)
1. **Empty state**: Concise, centered or cleanly framed, actionable next step if relevant, zero trailing punctuation.
2. **Loading / Skeleton**: Subtle non-jarring skeleton or inline spinner; keep header controls stable while data loads.
3. **Error / Warning**: Clear inline callout with concrete reason and retry action; never silent failure.
4. **Disabled / Read-only**: Visually distinct muted affordance, no hover highlight, pointer cursor removed.
5. **Overflow & Long Content**: Single-line titles truncate cleanly (`ellipsis`), long URLs/IDs wrap or clamp cleanly without pushing sibling buttons off-screen.
6. **Responsive / Narrow Pane**: Works cleanly inside narrow side drawers (`340–420px`) as well as wide viewports and mobile screens (`375–430px`, hit targets `>= 44px`).
7. **Keyboard & Focus**: Visible focus ring, Enter/Escape dialog handling, accessible labels on icon-only buttons.
