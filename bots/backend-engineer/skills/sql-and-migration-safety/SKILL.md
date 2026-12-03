---
name: sql-and-migration-safety
title: SQL & Migration Safety
description: Verify index usage, lock safety, backward-compatible migrations, and transaction boundaries
---
# SQL & Migration Safety Checklist

Use this skill when modifying database schemas, writing backfills, or tuning slow queries.

## 1. Safe & Backward-Compatible Migrations
- **Expand and contract**: Add nullable or cheap-default columns first; split renames or drops into dual-write, cutover, and cleanup steps so rolling deploys stay safe.
- **Explicit referential integrity**: Specify `ON DELETE CASCADE` or `RESTRICT` deliberately to avoid orphan rows or accidental data wipes.
- **Idempotent and bounded**: Guard migrations with version checks or `IF NOT EXISTS`, and batch large backfills to avoid long table locks.

## 2. Query & Index Audit
- Verify `WHERE`, `JOIN`, and `ORDER BY` predicates align with composite index leading columns without wrapping indexed columns in functions.
- Eliminate N+1 query loops with batched `IN` queries or joins.
- Bound list queries with explicit `LIMIT` and deterministic tie-breakers (e.g., `updated_at DESC, id DESC`).

## 3. Transactions & Security
- Always use parameterized bindings; never interpolate untrusted input into SQL.
- Never perform external network calls or slow I/O inside an open database transaction.
