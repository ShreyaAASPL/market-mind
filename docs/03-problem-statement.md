# 03 · Problem statement

Status: Draft for review; revised for [ADR-0008](adr/0008-ai-central-mlops.md) · Last updated: 2026-12-06 · Depends on: [01](01-epistemics.md), [02](02-ontology.md)

## 1. The problem in one sentence

A stock recommendation today usually cannot be checked: its terms are not fixed, its evidence is not traceable, and its record is not complete. Adding AI makes this worse unless the AI itself can be checked.

```mermaid
flowchart LR
    subgraph Today
        T1[Terms set after the fact] --> X[Cannot be checked]
        T2[Evidence not traceable] --> X
        T3[Record shows only the wins] --> X
        T4[AI output that cannot be repeated] --> X
    end
    subgraph Delivered
        D1[Terms fixed at issue] --> Y[Can be checked by anyone]
        D2[Every claim linked to a source] --> Y
        D3[Every draft scored] --> Y
        D4[AI does the work; humans hold the gates] --> Y
    end
    X ==> Y
```

## 2. Who has the problem

| Who | What they do today | Why that fails |
|---|---|---|
| **Retail investors** in India and the US who pick individual stocks | Follow tips, social media, broker calls and chat tools. Trade often. | Sources rarely fix a benchmark, horizon or cost (INV-013). Records are selected (INV-011). Costs are ignored (INV-002; F-012). Many sources are unregistered (F-018). Most active stock picking trails the index after costs (INV-001; F-013). |
| **Registered analysts and advisers** who produce recommendations | Read filings by hand, so coverage is limited by reading time. Use general AI tools to go faster. | AI output carries numbers no one can verify (INV-020) and may reflect memory, not skill (F-001). They must disclose AI use and stay responsible for it (F-008). Performance claims need verification (F-017). Overstated AI claims are penalised (F-010). |
| **A buyer or operator** judging a recommendation system | Reads a backtest and a pitch. | Backtested edges shrink on longer periods, wider universes and after publication (F-002, F-005, F-006). A backtest inside a model's training data proves nothing (INV-014). They cannot see who or what decided (INV-027). |

- **Assumption:** these three share one need, a recommendation that can be audited (A-001, A-008).
- **Finding:** the cited evidence is mostly US-based; the India equivalents are not yet confirmed (F-013).

## 3. What we deliver

An ML-Ops system in which AI does the reading, scoring and watching, and every recommendation is still checkable.

| # | Property | Done by | From |
|---|---|---|---|
| 1 | Built only from data knowable at the time | AI ingestion into a point-in-time store | INV-010, 011 |
| 2 | Scored by a trained, frozen, versioned model | Predictive model | INV-020, 025 |
| 3 | Issued with benchmark, horizon and cost model fixed | Ledger | INV-013 |
| 4 | Traceable, claim by claim, to source observations | Code-computed attributions | INV-023 |
| 5 | Checked against a risk policy set in advance | Risk layer | INV-005 |
| 6 | Approved by a named human | Approver | INV-022 |
| 7 | Recorded in an append-only ledger | Ledger | INV-021 |
| 8 | Scored at its horizon by independent code, with no exceptions | Harness | INV-024 |
| 9 | Watched until it matures | AI monitors raising alerts to a human | INV-004, 027 |

No model approves, issues, promotes itself or changes a rule (INV-027).

For the idea stage, the deliverable is an **evidence pack** for buyers: these documents, the working system, and a forward paper record that anyone can audit.

## 4. Success criteria

Each can fail. Thresholds marked † are proposals for the owner to confirm.

| ID | Criterion | Measure | It fails if | From |
|---|---|---|---|---|
| SC-1 | Point-in-time integrity and replay | Leak tests on every build. Monthly replay of sampled runs, including one training run. | Any leak test fails, a deterministic replay differs, or a retrained model's validation result falls outside tolerance†. | INV-010, 025 |
| SC-2 | Complete record | Monthly reconciliation of ledger and outcomes. | Drafts ≠ scored + pending. | INV-024 |
| SC-3 | Traceable claims | Automated count of claims with at least one evidence link. Human audit of 100† random links per quarter. | Any claim has no link, or fewer than 95† of 100 links support their claim. | INV-023 |
| SC-4 | No generative arithmetic | Lint on every output. Score reproduction on a sample. | Any numeral is not bound to a computed field, or a score cannot be reproduced from its artefact and inputs. | INV-020 |
| SC-5 | Honest edge test | Forward paper record on dates after every model's cutoff, net of costs, against the benchmark and naive baselines, at a threshold registered beforehand. | No champion clears its registered threshold by the end of the paper phase. Then nothing is released, and we say so. | INV-001, 002, 012, 014 |
| SC-6 | Human gates hold | Ledger and registry check. | Any issued recommendation lacks a named approver or a passing risk assessment; any model reached shadow or champion without a named promoter; any rule changed without a named author. | INV-005, 022, 027 |
| SC-7 | Reader understanding | Test with at least 20† people per user type. After reading one recommendation they state its horizon, its benchmark, and that the full amount can be lost. | Fewer than 80%† get all three right. | INV-005, 013 |
| SC-8 | Each LLM task earns its place | A human-labelled gold set of at least 200† items per task, per model version. | The LLM does not beat a rule-based baseline on that task (A-003). | INV-020 |
| SC-9 | The model earns its place | Forward shadow and live records of each rung of the ladder. | The champion does not beat the linear rung and the naive baselines at the registered margin (A-009, A-010). | INV-001, 012 |
| SC-10 | Calibration | Predicted probability against realised frequency on scored ledger records. | The gap exceeds the registered tolerance†. Then no probability is shown to readers. | INV-026 |
| SC-11 | Alerts are disposed | Alert queue. | Any alert lacks a named disposition within 2† trading days. | INV-027 |
| SC-12 | The approver adds judgement | Approval rate; outcomes of rejected against approved drafts. | Approval rate is near 100%, or rejected drafts do no worse than approved ones (A-012). | INV-022 |

SC-1 to SC-4, SC-6 and SC-11 judge the system. SC-5, SC-9 and SC-10 judge the model. SC-12 judges the human gate. A system that passes while every model fails SC-5 is still a success of measurement, and a reason not to release.

## 5. Non-claims

| ID | We do not claim |
|---|---|
| NC-1 | Outperformance. No recommendation is promised to beat its benchmark. |
| NC-2 | Protection from loss (INV-005). |
| NC-3 | Personal advice. The system does not know any user's circumstances. |
| NC-4 | That a backtest or walk-forward result is performance. Only scored ledger records count (INV-026). |
| NC-5 | That an LLM predicts prices or picks stocks. LLMs read; a trained model scores; a human approves. |
| NC-6 | Registration. The project is not a registered analyst or adviser in any market (OQ-004). |
| NC-7 | Completeness of data. Coverage is limited to the registered universes. |
| NC-8 | Speed. This is not a trading or execution system. |
| NC-9 | That a score is a probability, until calibration is shown (SC-10). |
| NC-10 | Autonomy. Nothing is released or promoted without a named human. |
