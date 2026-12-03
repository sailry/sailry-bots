---
name: targeted-test-design
title: Targeted Test Design
description: Cover failure paths, boundary matrices, condition-based waiting, and race safety without flaky tests
---
# Targeted Test & Anti-Flake Checklist

Use this skill when building regression suites, filling test gaps, or fixing flaky tests.

## 1. Four High-Value Test Categories
- **Core contract path**: Real end-to-end behavior with meaningful assertions.
- **Boundaries & malformed input**: Empty/zero values, multi-byte UTF-8, duplicates, and out-of-range indices.
- **Failure & authz paths**: Validation rejections, dependency errors, clean state after partial failure, and idempotent retries.
- **Concurrency & lifecycle**: Race-detector coverage and safe callback cancellation after close/unmount.

## 2. Anti-Flake Discipline
- Avoid wall-clock assumptions, fixed ports, live internet calls, or shared user directories.
- Replace fixed sleeps with channels, deterministic hooks, or condition polling.
- Never weaken assertions to hide a real production defect.
