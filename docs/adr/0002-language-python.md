# ADR-0002 · Language: Python

Status: **Accepted** (owner, 2026-12-07, prompt #24) · Date: 2026-12-06

## Context

The system is daily batch work on tabular data, model training, and calls to an LLM provider. There is no team yet (OQ-005). The harness must be separable from generation code (INV-024).

## Options considered

| Option | For | Against |
|---|---|---|
| Python | Widest data tooling. Official SDKs from model providers. Largest hiring pool for this kind of work. | Loose typing unless enforced. Slower than compiled languages. |
| TypeScript | One language if a web surface comes later. | Thinner numerical and data tooling. |
| Go, Rust or Java | Strong typing and speed. | Slower to build in; speed is not needed for end-of-day work. |

These are judgements, not sourced findings.

## Decision

Python for all pipelines, model training, the harness and tooling. One repository, three installable packages: generation (including training), evaluation, and the small shared returns library that evaluation owns (doc 05 §2.3).

## Consequences

- A type checker, a linter and tests run in CI on every change.
- An import check fails the build if the evaluation package imports the generation package, or if generation imports anything from evaluation except the returns library (INV-024).
- Money and returns use exact decimal types, not binary floats, wherever a value is recorded.
- A web surface (S-11) may later add a second language. That needs its own ADR.
- Code conventions that follow from this choice are in [doc 09](../09-engineering-conventions.md). The tools for tests, lint, types and the import check are not named yet (Q-14).
