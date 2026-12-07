# 03 · Problem statement

Status: Draft for review · Last updated: 2026-12-06 · Depends on: [01](01-epistemics.md), [02](02-ontology.md)

## 1. The problem in one sentence

A stock recommendation today usually cannot be checked: its terms are not fixed, its evidence is not traceable, and its record is not complete.

```mermaid
flowchart LR
    subgraph Today
        T1[Terms set after the fact] --> X[Cannot be checked]
        T2[Evidence not traceable] --> X
        T3[Record shows only the wins] --> X
    end
    subgraph Delivered
        D1[Terms fixed at issue] --> Y[Can be checked by anyone]
        D2[Every claim linked to a source] --> Y
        D3[Every recommendation scored] --> Y
    end
    X ==> Y
```

## 2. Who has the problem

| Who | What they do today | Why that fails |
|---|---|---|
| **Retail investors** in India and the US who pick individual stocks | Follow tips, social media, broker calls and chat tools. Trade often. | Sources rarely fix a benchmark, horizon or cost (INV-013). Records are selected (INV-011). Costs are ignored (INV-002; F-012). Many sources are unregistered (F-018). Most active stock picking trails the index after costs (INV-001; F-013). |
| **Registered analysts and advisers** who produce recommendations | Read filings by hand. Use general AI tools to go faster. | AI output carries numbers no one can verify (INV-020) and may reflect memory, not skill (F-001). They must disclose AI use and stay responsible for it (F-008). Performance claims need verification (F-017). Overstated AI claims are penalised (F-010). |
| **A buyer or operator** judging a recommendation system | Reads a backtest and a pitch. | Backtested edges shrink on longer periods, wider universes and after publication (F-002, F-005, F-006). A backtest inside a model's training data proves nothing (INV-014). |

- **Assumption:** these three share one need, a recommendation that can be audited (A-001, A-008).
- **Finding:** the cited evidence is mostly US-based; the India equivalents are not yet confirmed (F-013).

## 3. What we deliver

A system in which every recommendation is:

1. built only from data knowable at the time (INV-010, INV-011);
2. issued with benchmark, horizon and cost model fixed (INV-013);
3. traceable, claim by claim, to source observations (INV-023);
4. checked against a risk policy set in advance (INV-005);
5. approved by a named human (INV-022);
6. recorded in an append-only ledger (INV-021);
7. scored at its horizon by independent code, with no exceptions (INV-024).

For the idea stage, the deliverable is an **evidence pack** for buyers: these documents, the working ledger and harness, and a forward paper record that anyone can audit.

## 4. Success criteria

Each can fail. Thresholds marked † are proposals for the owner to confirm.

| ID | Criterion | Measure | It fails if | From |
|---|---|---|---|---|
| SC-1 | Point-in-time integrity | Leak tests on every build. Replay of a monthly sample of runs. | Any leak test fails, or any deterministic replay differs. | INV-010, 025 |
| SC-2 | Complete record | Monthly reconciliation of ledger and outcomes. | Issued ≠ scored + pending. | INV-024 |
| SC-3 | Traceable claims | Automated count of claims with at least one evidence link. Human audit of 100† random links per quarter. | Any claim has no link, or fewer than 95† of 100 links support their claim. | INV-023 |
| SC-4 | No model arithmetic | Lint on every output. | Any numeral is not bound to a computed field. | INV-020 |
| SC-5 | Honest edge test | Forward paper record on dates after the model cutoff, net of costs, against the benchmark and naive baselines, at a threshold registered beforehand. | No signal family clears its registered threshold by the end of the paper phase. Then nothing is released, and we say so. | INV-001, 002, 012, 014 |
| SC-6 | Human and risk gate | Ledger check. | Any issued recommendation lacks a named approver or a passing risk assessment. | INV-005, 022 |
| SC-7 | Reader understanding | Test with at least 20† people per user type. After reading one recommendation they state its horizon, its benchmark, and that the full amount can be lost. | Fewer than 80%† get all three right. | INV-005, 013 |
| SC-8 | Extraction earns its place | Labelled sample of at least 200† fields: LLM extraction against a rule-based baseline. | The LLM does not beat the baseline (A-003). | INV-020 |

SC-1 to SC-4 and SC-6 judge the system. SC-5 judges a signal. A system that passes while every signal fails SC-5 is still a success of measurement, and a reason not to release.

## 5. Non-claims

| ID | We do not claim |
|---|---|
| NC-1 | Outperformance. No recommendation is promised to beat its benchmark. |
| NC-2 | Protection from loss (INV-005). |
| NC-3 | Personal advice. The system does not know any user's circumstances. |
| NC-4 | That a backtest is performance. Only scored ledger records count (INV-026). |
| NC-5 | That the AI predicts prices. Models read documents; code computes (INV-020). |
| NC-6 | Registration. The project is not a registered analyst or adviser in any market (OQ-004). |
| NC-7 | Completeness of data. Coverage is limited to the registered universes. |
| NC-8 | Speed. This is not a trading or execution system. |
