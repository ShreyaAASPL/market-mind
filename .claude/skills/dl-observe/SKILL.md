---
name: dl-observe
description: Stage 7 of the market-mind delivery loop - watch what runs, raise what is wrong, and feed it back into intake. Use this skill whenever the request is about monitoring, observability, alerts, incidents, failed or missed runs, logs, drift, cost or spend reports, the daily digest, a post-mortem, or measuring how well the delivery loop itself works (human touches per story, rework, cycle time). Watchers raise and people dispose, so also use it whenever someone asks to dismiss, silence, auto-resolve or auto-fix an alert.
---

# Stage 7 · Observe

Read [delivery-loop](../delivery-loop/SKILL.md) first for the shared rules and the helper script.

Observation closes the loop. What goes wrong in operation comes back as intake, becomes a story, and passes every gate again. Nothing is fixed in place.

## Two things are observed

| | The product | The delivery loop |
|---|---|---|
| Question | Is the system running, honest and within its rules? | Is the loop getting work done with few human inputs and no escapes? |
| Designed in | Doc 05: run log (C-12), monitor (C-13), alert queue (C-17), digest (L-6) | Here |
| Built by | ST-105, ST-115, ST-116, ST-209, ST-210, ST-403 to ST-406 | DL-12 |
| State today | Nothing runs. Not enabled. | Can start with the first sprint |

## The rule: watchers raise, people dispose

A watcher, an LLM or a session may raise an alert, attach evidence and suggest a cause. It may not acknowledge, resolve, dismiss or silence one. That is gate G-3 and belongs to the named Disposer (INV-027).

The one exception is already in the docs: a **pre-registered** kill criterion may retire a signal or a model at once, and the alert records what the rule did (doc 02 §3.3). The rule was fixed in advance by a person. No session adds or tunes one.

| A session may | A session may not |
|---|---|
| Read the run log, the audit report and the alert queue | Write to any of them |
| Summarise for a person (that is what L-6 does) | Decide that an alert is noise |
| Draft an intake record for a problem | Patch production, rerun a job with changed inputs, or edit data |
| Propose a new watcher or threshold as a story | Change a threshold (G-4) |

## From a problem to the backlog

```mermaid
flowchart LR
    W[Watcher or person<br/>sees a problem] --> AL[Alert raised<br/>C-17]
    AL --> D{Disposer<br/>G-3}
    D -->|needs a change| IN[Intake record<br/>Bug or Feedback<br/>channel Monitoring]
    D -->|no change| X[Resolved or dismissed,<br/>with the reason]
    IN --> ST[Story, through<br/>every stage again]
```

1. The alert stays open until the Disposer acts. The loop does not time it out.
2. If a change is needed, log an intake record with [dl-intake](../dl-intake/SKILL.md): `From` is the persona who felt it (often `Disposer` or `Operator`), `Channel` is `Monitoring`, `Type` is `Bug` or `Feedback`, and the notes name the alert.
3. The fix is a story. An urgent fix still takes a branch, checks and review by tier. It replaces something in the sprint; it does not skip stage 5.
4. A problem that shows a check was missing gets two stories: the fix, and the check that would have caught it.

## What must be visible (product)

These come from doc 05 §2.5 and doc 06. Do not add to the list here; a new measure is a story.

| Signal | Source | Story |
|---|---|---|
| Each pipeline ran for each trading day; gaps listed | Run log | ST-401 |
| Data anomalies, gaps, suspected restatements | Data-quality watchers | ST-116 |
| Feature drift, calibration, net excess return against the expected band | Drift and decay watchers | ST-403 |
| A new document contradicts an open recommendation | Thesis watch (L-5) | ST-404 |
| Hash chain intact; leak tests pass; cost caps hold; gold sets hold | Integrity monitor | ST-406 |
| Drafts = scored + pending | Completeness reconciliation | ST-210 |
| Spend per pipeline against the cap | Spend report | ST-005 |

The tool that carries these signals is not chosen. See [tools.md](../tool-picker/tools.md). Whatever is chosen is a carrier: the run log and the alert queue stay the record.

## Measuring the loop itself

Report these at each sprint close ([doc 08 §9](../../../docs/08-delivery-loop.md#9-measuring-the-loop)). They show whether "minimum inputs from operators" is being met without guards being skipped.

| Measure | Counts | Good direction |
|---|---|---|
| Human inputs per story | Confirmations, approvals, reviews, questions answered | Down, for Low and Medium only |
| Escapes | Problems found after `Done` | Zero |
| First-time pass rate | Changes that passed stage 5 without going back | Up |
| Rework | `In review` → `In progress` moves | Down |
| Cycle time | Days from `In sprint` to `Done` | Down |
| Blocked time | Days a story waited for a person | Down |
| Guard refusals | Times the helper or CI refused a move | Watched, not minimised |

Human inputs on High-tier stories are not a cost to drive down. Autonomy is earned: propose a lighter review for a kind of change only after it has a record of no escapes, and let the owner decide (it is a rule change).

Sources today: the transition log in state.md §3 and the workbook. There is no automatic collection yet (DL-12).

## Stop and ask when

- An alert has no named Disposer (open question Q-07).
- Someone asks for an alert to be closed, muted or auto-resolved.
- A fix seems too urgent for the gates.
- A measure suggests removing a human review.
