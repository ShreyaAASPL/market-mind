# ADR-0004 · Orchestration: a workflow orchestrator, no agent loop

Status: **Proposed** (revised 2026-12-06 after ADR-0008; the earlier version chose plain scheduled commands)

## Context

Doc 05 now defines twelve pipelines, including training, validation, historical backfills and scheduled retraining. Runs must be idempotent and replayable (INV-025). Six LLM steps are single calls ordered by code. Budget is not the constraint it was.

## Options considered

| Option | For | Against |
|---|---|---|
| Plain commands on the operating system's scheduler (earlier decision) | Nothing extra to run. | Backfills over years of history, dependencies between twelve pipelines and retraining are painful by hand. |
| **A workflow orchestrator with date-partitioned runs** (for example Dagster, Airflow or Prefect) | Dependencies, backfills by date, retries and a run view come built in. Date partitions match our `as_of` keys. | A service to deploy, secure and upgrade. |
| An agent framework for the LLM steps | Flexible multi-step model behaviour. | Not needed, and not allowed: no model has tools or authority (INV-027). Model-chosen control flow is hard to replay and to bound in cost. |

These are judgements, not sourced findings.

## Decision

- Adopt one workflow orchestrator. The choice between candidates is made by a short trial against three needs: backfill by date partition, a rerun that writes nothing new, and local development.
- Each pipeline stays a command that takes `as_of` and is safe to rerun. The orchestrator schedules and orders them; it is not the system of record.
- Our own run log (C-12) remains the record of what ran. The orchestrator is a carrier.
- LLM steps are plain function calls from code. No agent loop.
- Training (P-11) and validation (P-12) are separate jobs under separate roles, so training cannot grade itself (INV-024).

## Consequences

- Pipelines must not depend on orchestrator features for correctness; idempotency lives in our keys (doc 05 §2.1).
- A missed schedule is visible as a gap in the run log and as a late `knowable_at`. It is never papered over.
- Retry rules live in our code and follow doc 05 §2.2.
- The orchestrator is one more thing to operate. A managed offering may be used (ADR-0007).
