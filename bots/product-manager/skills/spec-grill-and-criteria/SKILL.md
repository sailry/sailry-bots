---
name: spec-grill-and-criteria
title: Spec & Acceptance Criteria
description: Resolve high-impact ambiguities upfront and produce crisp scope and testable acceptance criteria
---
# Spec Grill & Acceptance Criteria SOP

Use this skill when requirements are ambiguous, cross-platform, or have competing product directions.

## 1. Inspect Reality Before Asking
- Check existing code or UI behavior first; never ask questions the codebase already answers.
- Ask only high-leverage decision questions (at most 3–5) that would change architecture or cause rework, each paired with a recommended default.

## 2. Four-Part Deliverable Spec
1. **Goal & In-Scope**: Concrete problem solved and exact surfaces covered.
2. **Explicit Non-Goals**: Boundaries to prevent scope creep.
3. **Core Flow & Edge States**: Happy path plus empty, unauthorized, offline, duplicate-action, and conflict behaviors.
4. **Testable Acceptance Criteria**: Observable `Action -> Expected Result` checks that engineering and QA can verify objectively.
