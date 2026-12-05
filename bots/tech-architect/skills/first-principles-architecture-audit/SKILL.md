---
name: first-principles-architecture-audit
title: First-Principles Architecture Audit
description: Five-lens staff-level audit for 100x bottleneck leverage, 50% complexity reduction, exhaustive edge-case hunting, first-principles redesign, and top-engineer craftsmanship
---
# First-Principles Architecture Audit (Five-Lens Standard)

Apply these five engineering lenses whenever auditing a module, system design, or pre-release change set. Each lens is a forcing function—not a literal demand to rewrite everything, but a way to expose hidden waste, fragility, and architectural drift.

## The Five Lenses

1. **100x Performance — Bottleneck & Algorithmic Leverage**
   - Identify true hot paths, O(N²) loops, redundant serialization/IO, lock contention, excessive allocations, and unnecessary UI/network round-trips.
   - Ask what algorithmic, caching, batching, or data-layout change yields an order-of-magnitude improvement rather than micro-tuning cold code.

2. **50% Code Reduction — Ruthless Simplification (Zero Feature Loss)**
   - Hunt dead paths, duplicated state machines, speculative abstractions, pass-through wrappers, and parallel representations of the same truth.
   - Collapse scattered logic onto one single source of truth while preserving 100% of required behavior and compatibility contracts.

3. **Exhaustive Edge Cases — Logic Holes, Races & Security Boundaries**
   - Probe zero/empty/oversized inputs, partial failures, retries/reconnections, out-of-order events, concurrent mutations, lock ordering, resource leaks, and fail-closed authorization boundaries.
   - Trace every state transition and failure path until there are no unguarded assumptions.

4. **Infinite-Time Redesign — First-Principles Technical Direction**
   - Step back from incremental patches: if designing this cleanly from scratch today, what module boundaries, ownership rules, and data flows would make the current class of bugs structurally impossible?
   - Distinguish between what to fix now (minimal, reversible) and what belongs in a phased migration plan.

5. **Top-Engineer Polish — Craftsmanship, Operability & Verification**
   - Inspect naming clarity, error messages, observability/diagnostics, deterministic tests covering real failure modes, and clean docs/contracts.
   - Verify every claim against actual code and real checks; leave no rough edges or unverified assumptions.

## Severity & Output Discipline
- **P0 (Blocker)**: Security/authz bypass, data loss/corruption, crash, deadlock, or broken core flow.
- **P1 (High)**: Concrete race/edge-case bug, major bottleneck, or structural duplication causing recurring regressions.
- **P2 (Polish)**: High-leverage simplification, observability, or test gap worth fixing before release.
- Order findings `P0 -> P1 -> P2` with `file:line`, failure mechanism, and minimal high-leverage fix.
- Do not fabricate issues to fill all five lenses; explicitly mark a lens clean when the current implementation already meets the bar.
