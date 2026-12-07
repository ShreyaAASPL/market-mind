# ADR-0008 · AI at the centre: an ML-Ops design with human gates

Status: **Accepted** (owner, 2026-12-06; all four readings confirmed). Docs 01 to 07 and ADR-0002 to 0007 were revised to match, and ADR-0009 was added. The historical-data reasoning is in [ADR-0006](0006-data-sources.md).

## Context

Owner direction: this is an ML-Ops project. AI takes centre stage in collecting, monitoring and recommending. A classifier or multiple-regression model is wanted. Human determinism must not be diluted. Budget is not a constraint for now; baseline budgets come later.

Today's docs keep AI at the edge: two LLM reading steps, hand-written signals, rule-based monitoring, a cost cap of zero.

**Our reading of "human determinism"** (to confirm): two things. Humans decide (INV-022). The system is reproducible (INV-020, INV-025).

New findings, accessed 2026-12-06. They join doc 01 as F-023 to F-028 on acceptance.

| ID | Finding | Source | Level |
|---|---|---|---|
| F-023 | Across ML methods for predicting stock returns, trees and neural networks did best. The gain came from nonlinear interactions. All methods agreed on the main predictors: momentum, liquidity, volatility. | Gu, Kelly, Xiu, *Review of Financial Studies* 33(5), 2020. <https://www.nber.org/papers/w25398> | P (abstract) |
| F-024 | When labels span overlapping periods, ordinary cross-validation leaks the answer into training. Purging and an embargo between train and test address it. | López de Prado, *Advances in Financial Machine Learning*, 2018; summary: <https://en.wikipedia.org/wiki/Purged_cross-validation> | S |
| F-025 | GPT sentiment on news headlines was distorted by what the model knew about the named company. Anonymised headlines did better inside the model's training window. | Glasserman & Lin, arXiv:2309.17322, 2023. <https://arxiv.org/abs/2309.17322> | P (abstract) |
| F-026 | US bank model-risk guidance SR 11-7 was replaced in April 2026. Independent validation and effective challenge are reported to carry forward. Generative AI was set aside for separate treatment. Not binding on us; a design reference. | Commentary: <https://risktemplate.com/blog/2026-05-02-occ-fed-fdic-revised-model-risk-management-guidance-2026/> | S |
| F-027 | The SEC withdrew its proposed rule on predictive data analytics on 12 Jun 2025. Existing adviser duties still apply. | SEC rule page. <https://www.sec.gov/rules/2023/07/s7-12-23> | P |
| F-028 | SEBI's June 2025 consultation paper rests on five pillars: model governance, investor protection and disclosure, testing, fairness and bias, data privacy and cybersecurity. It asks for continuous monitoring and human oversight. | Commentary: <https://www.mondaq.com/india/new-technology/1642480/> | S |

## Options considered

| Option | For | Against |
|---|---|---|
| A. Keep AI at the edge (current docs) | Simple and safe. | Not the owner's direction. Nothing learns from data. |
| B. An LLM agent picks the stocks | The most "AI". | Unrepeatable. Memorisation cannot be told from skill (F-001). Weak forward results (F-002, F-003). Breaks INV-020 and INV-025. |
| **C. A trained predictive model at the centre; LLMs feed it and watch it; humans hold every gate** | AI does the work at scale. Scores are reproducible. Fits F-023 and F-028. | More parts. Far more trials. Needs history. |
| D. One deep model from raw text and prices to picks | Powerful in principle. | Opaque, data-hungry, and claims cannot be traced (INV-023). |

## Decision: option C

### D1. Principle: AI proposes. Rules and humans dispose.

```mermaid
flowchart LR
    subgraph AI ["AI does the work"]
        I[Ingest: read, extract, check] --> F[Features]
        F --> M[Predictive model scores and ranks]
        M --> X[Explain each score as claims]
        W[Watch: data, model, open recommendations]
    end
    subgraph Rules ["Rules fixed in advance"]
        R1[Span and schema checks]
        R2[Risk policy]
        R3[Kill criteria]
    end
    subgraph Humans ["Humans decide"]
        H1[Promote a model]
        H2[Approve a recommendation]
        H3[Dispose of an alert]
    end
    I --> R1
    X --> R2 --> H2 --> L[(Ledger)]
    W --> R3
    W --> H3
    M -. candidate version .-> H1
```

| Stage | AI is central by… | AI never… | Decided by |
|---|---|---|---|
| Collect | Reading every document. Extracting facts and events. Matching names to issuers. Spotting bad data. | Overwrites a fact, or supplies a number absent from the source. | Code checks each extraction against its source span. A human audits a sample. |
| Recommend | Scoring and ranking every instrument with a trained model. Explaining each score. | Approves, issues, or changes its own target, features or threshold. | The risk policy, then a named approver. |
| Monitor | Watching data, model and every open recommendation. Raising alerts. | Retires, promotes or supersedes on its own judgement. | Pre-registered kill rules act automatically. Everything else needs a named human. |
| Learn | Retraining on schedule. Proposing challengers. | Promotes itself. | Independent validation, then a named human. |

New invariant, **INV-027: a model has no authority.** It cannot approve, issue, promote itself, or change a rule, threshold or policy.

### D2. Two kinds of model

| Kind | Example | Repeatable? | Role |
|---|---|---|---|
| Generative | An LLM | No | Reads, classifies, drafts, flags. Its output is a logged observation or an advisory alert. |
| Predictive | A trained classifier or regression with frozen weights | Yes: same artefact and inputs give the same score | Scores and ranks. It is a Signal. |

INV-020 is reworded: **generative models read; deterministic code computes. A frozen predictive model is deterministic code.** No number in an output comes from a generative model's arithmetic.

### D3. Collecting

- LLM extraction becomes the main path for unstructured sources in both markets. Structured feeds are still parsed by code.
- Tasks: field extraction with a source span, event classification into fixed categories, matching names to issuers, document triage.
- Two classes of LLM output, treated differently:

| Class | Test | Use over history |
|---|---|---|
| Transcribed fact | The value appears verbatim in the cited span. Code verifies it. | Allowed. |
| Judgement (tone, event type, materiality) | Categorical, from a fixed schema. Entity names masked where the task allows (F-025). | Counts for training and evaluation only on documents dated after the LLM's cutoff (INV-014, F-001). |

- ML data-quality checks flag outliers, gaps and suspected restatements as alerts. They never edit data.
- Each task has a human-labelled gold set. Accuracy is measured per model version.

### D4. Recommending: a model ladder

- **Unit:** one instrument, one date, one horizon, one market.
- **Label:** did it beat its benchmark, net of the cost model, over the horizon? This is exactly what a `buy` asserts. Second label: by how much.

| Rung | Model | Purpose |
|---|---|---|
| 0 | Naive baselines (BL-023) | The floor. |
| 1 | Regularised linear models: logistic regression for yes/no, multiple regression for size | Transparent. Any ML must beat this forward. |
| 2 | Gradient-boosted tree classifier, calibrated | Proposed first champion candidate (F-023). |
| 3 | One multi-output model across horizons; neural models | Only if rung 2 is beaten on forward data. |

- A classifier leads because its label matches the claim, its probabilities can be checked for calibration, and it is less swayed by extreme returns. The regression runs beside it as a challenger and supplies size.
- Path: score → rank within the universe → top-N cap from the risk policy → risk check → draft → approver.
- Each score is explained by attributions computed by code. They become Claims, each linked to the Observations behind the feature (INV-023).
- A probability is shown to readers only after calibration is shown on scored ledger records (INV-026). Until then, a rank bucket.
- An LLM is never the predictor.

### D5. Monitoring

| Watcher | Kind | Watches | Result |
|---|---|---|---|
| Data drift | Statistical | Feature distributions against training | Alert |
| Model decay | Statistical | Calibration and net excess return against the expected band | Automatic retirement if a pre-registered kill criterion is met; otherwise an alert |
| Ingestion quality | ML and LLM | Anomalies; extraction accuracy on the gold set | Alert; quarantine of a batch is rule-based |
| Thesis watch | LLM | New documents on instruments with open recommendations: does one contradict a claim's evidence? | Alert to the approver, who may supersede |
| Operations digest | LLM | Daily audit report and run log | A summary for humans. No authority. |

An Alert becomes a primitive (PRIM-019): raised → acknowledged → resolved or dismissed, with a named human.

### D6. Model lifecycle and the human gates

```mermaid
stateDiagram-v2
    [*] --> Registered : training run recorded as a trial
    Registered --> Validated : independent harness, walk-forward
    Registered --> Retired : fails validation
    Validated --> Shadow : human promotes
    Shadow --> Champion : forward record clears threshold, human promotes
    Shadow --> Retired
    Champion --> Retired : kill criterion or human
```

- **Shadow:** the model's picks are written to the ledger as shadow drafts. They are never issued and always scored.
- Scheduled retraining creates a new Registered version. It is never promoted automatically.
- One champion per market and horizon.
- Three human gates: promote a model, approve a recommendation, dispose of an alert.
- The human gate is measured too. Rejected drafts are scored in shadow, so we learn whether the approver adds value.

### D7. Leakage rules for our own models

| Rule | From |
|---|---|
| A label is knowable only when its horizon has matured. Training at date T uses only labels matured by T. | INV-010 |
| Splits are by time, with a gap of at least one horizon between training and validation. | INV-010, F-024 |
| A model's training cutoff is the latest date of any data used to fit or tune it. No evaluation at or before it. | INV-014 |
| Every training run, feature set and setting is a registered trial. | INV-012 |
| The harness computes validation results. Training code does not grade itself. | INV-024 |
| Features are built by the same code for training and serving, always through `as_of`. | INV-010 |
| Walk-forward results on history select models. They are never shown as performance. The forward ledger is the only proof. | INV-026, RB-4, SC-5 |
| Training is seeded and runs on a recorded data snapshot. The artefact hash is stored. | INV-025 |

### D8. Budget and stack

Cost caps stay as a mechanism. The owner sets them per phase instead of zero, and spend is logged per run so baseline budgets can be set from measured use.

| ADR | Change to propose on acceptance |
|---|---|
| 0004 Orchestration | Adopt an orchestrator: training, backfills and scheduled retraining justify it. |
| 0005 Model provider | LLM steps on. Batch processing for backfilled extraction. |
| 0006 Data | A licensed point-in-time vendor with delisted names for both markets. A trained model needs history. Forward collection continues. |
| 0007 Hosting | An always-on managed host. |
| New 0009 | ML library, experiment tracking and model registry. |

## Changes to the docs if accepted

| Doc | Change |
|---|---|
| 01 | Reword INV-020. Extend INV-012 and INV-014 consequences. Add INV-027. Add F-023 to F-028. Add assumptions: the tree model beats the linear rung forward; a human can review the top-N at the planned cadence. |
| 02 | Model Version gains kind, artefact hash, training snapshot, stage and promoter. A Signal may take signals and a model as input. Add Alert (PRIM-019). Glossary: feature, label, training set, experiment, drift, champion, challenger, shadow. |
| 03 | Add criteria: the model beats the linear rung forward; calibration holds; alerts are disposed in time. SC-8 extends to every LLM task. |
| 04 | In scope: the predictive model and AI monitoring. Non-goal made explicit: an LLM that picks stocks. |
| 05 | Add feature and label builder, training pipeline, validation gate, shadow mode, alert queue. Expand ingestion, model registry and monitor. |
| 06 | Re-cut phases and backlog. New risks: overfitting, trial growth, approval bottleneck, vendor dependence. |
| 07 | Re-trace. |

## Consequences

- AI reads, scores and watches at a scale no person can. Every number stays reproducible and every release stays human.
- The trial count rises sharply. The evidence bar rises with it, and the forward record must run longer (INV-012).
- History is now required, so there is a vendor dependence and a cost.
- Approval can become the bottleneck. The top-N cap bounds it; the approver's value is measured.
- Judgement features have short usable history. Early models will lean on price and fundamental features.
- There is more to operate.

## What does not change

Invariants 001 to 014 and 021 to 026. The append-only ledger. The independent harness. Paper-only v0. No release before the posture decision. The non-claims.

## Confirmed by the owner (2026-12-06)

1. "Human determinism" means humans decide and the system is reproducible.
2. "Multi-regression" means multiple regression: many inputs, one target. A multi-output model across horizons comes later (rung 3).
3. A human approves each issued recommendation. No batch approval.
4. The classifier is the first champion candidate, with the regression as challenger.

## Notes on what changed during revision

- Findings F-029 to F-036 on historical data were added to doc 01 alongside F-023 to F-028.
- Every draft is now scored, whatever its fate (doc 02 §3), not only rejected ones.
- The backlog was renumbered by phase (doc 06). References to BL-0xx in this ADR's body are to the earlier numbering.
