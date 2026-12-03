---
name: systematic-debugging
title: Systematic Debugging
description: Repro-first isolation, backward call-stack tracing, 3-strike assumption reset, and regression lock-in
---
# Systematic Debugging SOP

Use this skill for complex defects, flaky races, state corruption, or bugs that survived an initial fix attempt.

## Phase 1: Reproduce & Capture Full Evidence
1. Read the complete error message, stack trace, exit code, and surrounding logs without skipping warnings.
2. Establish a minimal reproduction (targeted unit test, minimal payload, or recent diff bisection) so the failure is observable on demand.

## Phase 2: Backward Call-Stack Tracing
1. Start where the bad state or crash surfaces and trace upward: where did this invalid value or unexpected transition originate?
2. Separate upstream bad input, concurrent interleaving, and stale cache/projection state with narrow assertions or instrumentation.
3. Never hide an upstream invariant break with a silent downstream `if x == nil { return }` band-aid.

## Phase 3: Three-Strike Guardrail
- If **2–3 fix attempts** fail to resolve the issue, **stop patching immediately**:
  - Challenge every assumption you treated as guaranteed;
  - Check for stale builds, wrong target binary/environment, or broken state ownership.

## Phase 4: Minimal Fix & Regression Lock-In
1. Fix the true root cause cleanly (adding boundary validation only where appropriate).
2. Add a targeted regression test that reproduces the bug and passes reliably (with race detection and repeated runs for concurrency bugs).
