# ADR-0004 · Orchestration: scheduled command-line jobs

Status: **Proposed** · Date: 2026-12-06

## Context

Doc 05 defines seven deterministic pipelines and two LLM steps. All are daily or slower. Runs must be idempotent and replayable (INV-025). Nobody is available to operate extra services.

## Options considered

| Option | For | Against |
|---|---|---|
| Plain commands run by the operating system's scheduler, with our own run log | Nothing extra to run. Idempotency and replay are already required by INV-025, so the run log exists anyway. | No built-in UI, backfill tooling or dependency graph. |
| A workflow orchestrator (for example Airflow, Dagster or Prefect) | Scheduling, retries, backfills and a UI. | A service to deploy, secure and upgrade for seven jobs. |
| An agent framework for the LLM steps | Flexible multi-step model behaviour. | Not needed: both LLM steps are single schema-constrained calls. Model-chosen control flow is harder to replay and to bound in cost. |

These are judgements, not sourced findings.

## Decision

- Each pipeline is a command that takes `as_of` and is safe to rerun.
- The operating system's scheduler starts them. Order is enforced by each job checking the run log for its inputs.
- LLM steps are plain function calls from code. No agent loop in v0.
- Revisit an orchestrator when there are more than about ten pipelines, more than one machine, or routine backfills.

## Consequences

- We write a small amount of run-tracking code ourselves (C-12).
- A missed schedule is visible as a gap in the run log, and as a late `knowable_at`. It is never papered over.
- Retry rules live in our code and follow doc 05 §2.2.
