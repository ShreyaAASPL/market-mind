# ADR-0002 · Language: Python

Status: **Proposed** · Date: 2026-12-06

## Context

The system is daily batch work on tabular data, plus calls to a model provider. There is no team yet and no budget (OQ-005, OQ-006). The harness must be separable from generation code (INV-024).

## Options considered

| Option | For | Against |
|---|---|---|
| Python | Widest data tooling. Official SDKs from model providers. Largest hiring pool for this kind of work. | Loose typing unless enforced. Slower than compiled languages. |
| TypeScript | One language if a web surface comes later. | Thinner numerical and data tooling. |
| Go, Rust or Java | Strong typing and speed. | Slower to build in; speed is not needed for end-of-day work. |

These are judgements, not sourced findings.

## Decision

Python for all pipelines, the harness and tooling. One repository, two installable packages: generation and evaluation.

## Consequences

- A type checker, a linter and tests run in CI on every change.
- An import check fails the build if the evaluation package imports the generation package (INV-024).
- Money and returns use exact decimal types, not binary floats, wherever a value is recorded.
- A web surface (S-09) may later add a second language. That needs its own ADR.
