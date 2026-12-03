# Anti-AI-Slop Visual Ban List & Replacements

Reject these common AI-generated UI clichés before writing or finalizing any layout:

| Cliché / Failure Mode | Why It Looks Cheap | Concrete Replacement |
| :--- | :--- | :--- |
| Generic purple/indigo-to-cyan gradient hero or glowing neon blobs | Immediately reads as boilerplate AI output with poor contrast | Grounded neutral canvas (`#0E1013` dark / `#FAFAFA` light) + 1 intentional domain accent at `<10%` visual area |
| Card-inside-card-inside-card nesting | Visual clutter, wasted horizontal space, muddy hierarchy | Use whitespace (`16–24px` group gap), 1 subtle surface step (`2–4%` tint), and `1px` hairlines (`border` at 50–75% opacity) |
| Centered hero + glowing pill badge + 3 identical stat/feature cards | Generic marketing template that hides actual product utility | Lead with the domain's real primary content, workspace controls, or high-signal summary |
| Misaligned icons, dots, and toolbar buttons | Feels unpolished even when colors are right | Share one vertical height axis in toolbars (`28px` / `32px`), and place smaller dots (`6–7px`) inside centered slots matching sibling icons (`14px`) |
| 5+ arbitrary font sizes (`11, 12.5, 13, 14, 15, 17, 20`) on one screen | No clear hierarchy; looks accidental | Stick to a strict 3–4 step scale: `12px` timestamps/mono metadata, `14px` default UI/body, `15–16px` card/value emphasis, `18–22px` page title |
| Bolding every section title and label | Everything shouts, nothing stands out | Use regular/medium (`400–500`) + muted ink for section headers; reserve `600` for page titles and primary entities |
| Trailing periods on buttons, hints, empty states, and short descriptions | Adds visual dust on compact UI surfaces | Short imperative verbs for buttons; concise direct phrases without trailing `.` or `。` |
| Unbounded flex rows that clip or wrap awkwardly | Broken layout at narrow drawer/panel widths | Always apply `min-width: 0`, `single-line + ellipsis` on titles, and `shrink: 0` on icons, timestamps, and action triggers |
