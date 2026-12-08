# ADR-0007 · Hosting: an always-on managed host, GitHub for code and CI

Status: **Accepted** (owner, 2026-12-07, prompt #24) (revised 2026-12-06 after ADR-0008; the earlier version chose one local machine). Acceptance does not choose a provider or region (Q-12) and does not authorise a sign-up or spend: those wait for Q-12 and the phase caps (Q-11, E-80).

## Context

The system now runs daily collection, AI ingestion, scoring, watching, scheduled training and an orchestrator. A missed day weakens both the forward record and the training data. v0 is still internal and paper only (doc 04, RB-1). Budget is not a constraint for now.

- **Finding F-021:** standard GitHub-hosted Actions runners are free for public repositories.

## Options considered

| Option | For | Against |
|---|---|---|
| One machine we already have (earlier decision) | Free. | A machine that is off misses a day. Backups are manual. Too small for training and backfills. |
| **Managed services on one major cloud** | Always on. Managed database, object storage, secrets and backups. Scales for backfills and training. | Cost. Provider dependence. |
| Self-managed virtual machines | Cheaper per unit. Full control. | We run the database, backups and patching ourselves. |

These are judgements, not sourced findings.

## Decision

- Run on managed services of one major cloud: managed PostgreSQL, object storage for raw documents and model artefacts, container jobs for pipelines, a secret store.
- Provider and region are not chosen here (OQ-013). The region may be constrained by the operator's regulator, so the choice waits for the posture decision where it can, and is kept portable where it cannot.
- Everything is defined as code and runs in containers, so a move between providers is a deployment change.
- Development and tests run locally against the same containers.
- Code, issues and CI stay on GitHub. CI runs tests, lint, the import check and leak tests on every change.
- Tree and linear models need no special hardware. Neural models (ladder rung 3) would need a new ADR.

## Consequences

- A missed day is still recorded honestly as a gap (ADR-0004).
- Costs start on day one. Spend is tagged per pipeline so baseline budgets can be set (OQ-014).
- The public repository holds code and docs only. No data, no secrets, no model artefacts trained on licensed data.
