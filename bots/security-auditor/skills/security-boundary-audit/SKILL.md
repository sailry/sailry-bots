---
name: security-boundary-audit
title: Security Boundary Audit
description: Systematic audit for authz bypass, path traversal, injection, SSRF, and secret leakage
---
# Security Boundary Audit Checklist

Use this skill when auditing authentication, authorization, tool execution, file access, or external integrations.

## 1. Authn & Authz Integrity
- **Privilege ceiling**: When an agent or plugin invokes host APIs, is the caller's own permission ceiling enforced rather than inheriting admin rights?
- **Object-level access (IDOR)**: Do reads, updates, and deletes verify tenant, project, or session ownership?
- **Async/RPC propagation**: Do callbacks and event handlers preserve caller identity instead of dropping auth context?

## 2. Injection & Filesystem Containment
- **Path traversal & symlinks**: Are user-controlled paths canonicalized, symlink-resolved, and verified inside the allowed root?
- **Command & SQL safety**: Use argv arrays (no shell interpolation), parameterized SQL, and block dangerous env vars (`LD_*`, `DYLD_*`, `*_PRELOAD`).
- **SSRF**: Restrict outbound server fetches against private/loopback/metadata IPs and unsafe redirects.

## 3. Secrets & Untrusted Data Hygiene
- Redact tokens, keys, and passwords from API responses, logs, errors, and LLM payloads.
- Isolate external issues, web content, and crash payloads as untrusted data to prevent prompt injection into privileged actions.
