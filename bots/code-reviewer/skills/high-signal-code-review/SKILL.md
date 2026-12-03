---
name: high-signal-code-review
title: Code & Concurrency Review
description: Severity-ranked audit for correctness, concurrency, state invariants, and real test coverage
---
# High-Signal Code Review Checklist

Use this skill when auditing critical modules, large diffs, or concurrency and state-machine changes.

## Audit Priorities
1. **Correctness & boundaries**: Empty inputs, zero values, off-by-one, UTF-8 byte vs. rune slicing, swallowed errors, and leaked handles/listeners.
2. **Concurrency & ordering**: Unprotected shared state, lock-ordering deadlocks, callbacks firing after close/unmount, and non-idempotent retries/events.
3. **Contracts & compatibility**: Wire/schema regressions for older clients or stored data, and invalid state transitions.
4. **Test authenticity**: Verify tests actually exercise the changed failure and edge paths rather than tautological mocks.

## Severity Rubric
- **High**: Crash, data corruption, authz bypass, deadlock, or broken core flow.
- **Medium**: Concrete edge-case bug, state drift, leak, or missing regression guard.
- **Low**: Mention briefly only if it prevents a real maintenance trap.

## Output Discipline
- Order findings `High -> Medium -> Low` with `file:line`, concrete failure path, and minimal fix.
- State clearly what was checked, what checks actually ran, and any unverified blind spots.
