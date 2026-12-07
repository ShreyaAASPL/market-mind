# ADR-0007 · Hosting: local-first, GitHub for code and CI

Status: **Proposed** · Date: 2026-12-06

## Context

No budget and no cloud choice yet (OQ-006). v0 is internal and paper only (doc 04, RB-1). Workload is small daily batch jobs. The forward record needs the collectors to run every trading day.

- **Finding F-021:** standard GitHub-hosted Actions runners are free for public repositories.

## Options considered

| Option | For | Against |
|---|---|---|
| One machine we already have, with containers | Zero cost. Simple. | A machine that is off misses a day of collection. Backups are manual. |
| One small cloud virtual machine | Always on. | Costs money. |
| Managed cloud services | Less to operate at scale. | Costs money; more than v0 needs. |
| Scheduled jobs on free CI runners | Free and always available (F-021). | Runners keep no state. Collected data would need somewhere to live, and licensed data must not go in a public repository. |

## Decision

- Run v0 on one machine with PostgreSQL and the jobs in containers.
- Code, issues and CI live on GitHub. CI runs tests, lint, the import check and leak tests on every change.
- Database dumps and the raw-document store are backed up off the machine on a schedule.
- Move to an always-on host when there is a budget, or sooner if missed collection days exceed the tolerance set in doc 06.

## Consequences

- A missed day is recorded honestly as a gap (ADR-0004). Too many gaps weaken the forward record.
- Containers make the later move to a cloud host a deployment change, not a rewrite.
- The public repository holds code and docs only. No data, no secrets.
