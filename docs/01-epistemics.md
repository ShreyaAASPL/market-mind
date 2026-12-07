# 01 · Epistemics: what we know

Status: Draft for review · Last updated: 2026-12-06 · Depends on: nothing

Every statement here carries one of four labels.

| Label | Meaning | Test |
|---|---|---|
| **Invariant** (INV) | True in any era, market or technology | If it could be false next year, it is not one |
| **Finding** (F) | Empirical, sourced, dated | May be overturned |
| **Assumption** (A) | Ours | Comes with the observation that refutes it |
| **Open question** (OQ) | Undecided | Names who decides |

```mermaid
flowchart LR
    M[Invariants of markets] --> S[Invariants of this system]
    I[Invariants of inference] --> S
    F[Findings] -. inform, never override .-> S
    S --> O[02 Ontology]
    A[Assumptions] --> P[03 Problem statement]
    OQ[Open questions] --> P
```

## 1. Historical context

These patterns recur across organised securities markets. They are background, not evidence; the dates are unverified this session (see [open-questions.md](open-questions.md), U-05).

- **Tradable claims attract forecasters.** Wherever shares have traded, people have sold opinions about them.
- **Track records are told by survivors.** Failed promoters, funds and companies leave the sample; the record that remains flatters.
- **Costs and intermediaries persist.** Every era has had brokerage, spreads and taxes. No era has had guaranteed returns.
- **Edges close.** A profitable rule that becomes known gets traded until it stops being profitable.
- **Regulation follows harm.** Disclosure and accountability rules arrive after losses from unaccountable advice.

The invariants below state why these patterns hold.

## 2. Invariants

### 2.1 Of markets

| ID | Statement | Why it always holds | Design consequence | Enforcement / detection |
|---|---|---|---|---|
| INV-001 | Before costs, all holders together earn the market return. After costs, the average active holder earns less. | Arithmetic: the market is the sum of its holders. | The benchmark is the default answer. A recommendation carries the burden of proof. | Every recommendation is scored against its benchmark, net of costs. |
| INV-002 | Costs are incurred with certainty and are never negative. Returns are uncertain. | Trading needs a counterparty and an intermediary; both are paid whatever the result. | All evaluation is net of a cost model fixed in advance. | Harness refuses to score without a cost model version. |
| INV-003 | Information gives an edge only against those who have not yet acted on it. | Once a price reflects a fact, trading on that fact earns nothing. | Record when each fact became knowable. Measure how fast each signal decays. | Per-signal decay monitor; alert when live performance leaves the pre-set band. |
| INV-004 | No historical relationship is guaranteed to persist. | Participants, rules and technology change, and participants adapt to what is known. | Every signal has a kill criterion set before launch. Forward results outrank backtests. | Kill criteria checked on schedule; breach retires the signal. |

### 2.2 Of inference and measurement

| ID | Statement | Why it always holds | Design consequence | Enforcement / detection |
|---|---|---|---|---|
| INV-010 | A decision may use only what was knowable at that moment. | Causality: later facts cannot inform earlier choices. | Every fact stores event time and knowable time. Restatements add records; they never overwrite. | Queries take an `as_of` time. Leak tests fail the build if any input has `knowable_at > as_of`. |
| INV-011 | Selecting the sample on its outcome biases the estimate. | Conditioning on survival removes the failures from the average. | The universe is defined as of each date and includes names that later died or delisted. | Universe membership is point-in-time; test checks delisted instruments appear in historical universes. |
| INV-012 | At a fixed threshold, more hypotheses tried means more false discoveries. | Probability: chance alone passes some tests. | Every trial is registered before it runs, including failures. Thresholds rise with the trial count. | Harness scores only registered hypotheses; trial counter is append-only. |
| INV-013 | A claim can be tested only if its benchmark, horizon and cost assumption are fixed before the outcome. | Otherwise any outcome can be made to look right afterwards. | These three are required fields, frozen at issue. | Ledger rejects a recommendation missing any of them. |
| INV-014 | A model cannot be evaluated on data it may have seen in training. | Skill and recall produce the same output; they cannot be told apart. | Each model version records its training cutoff. Evaluation uses only later dates. | Harness rejects any evaluation date ≤ model cutoff. |

### 2.3 Of this system (laws we impose)

These hold because we enforce them, not because nature does.

| ID | Statement | Why we impose it | Design consequence | Enforcement / detection |
|---|---|---|---|---|
| INV-020 | Language models read; deterministic code computes. No number in an output comes from model arithmetic. | Model arithmetic is unverifiable and non-repeatable. | LLM steps emit structured extractions with source spans. All numbers come from code. | Output schema: every number links to a computed field; lint rejects free-text numerals. |
| INV-021 | A recommendation is immutable, timestamped and versioned. | An editable record cannot be audited (INV-013). | Append-only ledger. Corrections are new records that supersede. | No update or delete rights on the ledger; hash chain verified on schedule. |
| INV-022 | Every recommendation has a named accountable human who approved it before release. | Accountability cannot rest with software. | Human approval gate before release. | Ledger rejects release without an approver identity and timestamp. |
| INV-023 | Every claim in a recommendation traces to recorded observations. | An untraceable claim cannot be checked (INV-010). | Evidence links are required. | Release blocked if any claim has zero evidence links. |
| INV-024 | Evaluation is independent of generation, and every issued recommendation is scored. | A generator that grades itself, or picks what gets graded, measures nothing (INV-011). | Separate harness, separate code path. No opt-out from scoring. | Harness reads only the ledger; reconciliation: issued count = scored + pending. |
| INV-025 | Every run can be replayed from recorded inputs and versions. | Without replay, an error cannot be located. | Runs log input snapshot, code version, model version and raw LLM outputs. | Scheduled replay of sampled runs; mismatch raises an incident. |
| INV-026 | We claim publicly only what the ledger supports. | Regulators penalise overstated AI and performance claims (F-010, F-011). | Any performance or capability statement cites ledger records. | Review checklist for public text; no claim without a ledger query. |

### 2.4 Disposition of the seeds

| Seed | Result | Where |
|---|---|---|
| Point-in-time | Accepted | INV-010 |
| Benchmark, horizon, cost fixed in advance | Accepted | INV-013 |
| Every trial counts | Accepted | INV-012 |
| Dead and delisted in the universe | Refined: a case of outcome selection | INV-011 |
| Costs are certain; returns are not | Refined: the *size* of a cost can vary; that it is incurred and non-negative does not | INV-002 |
| Public information loses value as it spreads | Refined: the invariant is the direction. The *rate* is a finding | INV-003, F-005 |
| LLMs read; code computes | Accepted as a system law | INV-020 |
| No evaluation inside training data | Accepted | INV-014, F-001 |
| Immutable, timestamped, versioned, accountable human | Split in two | INV-021, INV-022 |

## 3. Findings

All accessed 2026-12-06. "Level" says how far each was checked: **P** = primary source page located; **S** = secondary sources only. Full texts were not read; see [open-questions.md](open-questions.md).

| ID | Finding | Source (date) | Level | Supports |
|---|---|---|---|---|
| F-001 | LLMs recall exact pre-cutoff values of economic and market data. Instructions to ignore later data do not stop this. Pre-cutoff forecasting skill is therefore not identified. | Lopez-Lira, Tang, Zhu, "The Memorization Problem" (Apr 2025; v2 Dec 2025). <https://arxiv.org/abs/2504.14765> | P | INV-014 |
| F-002 | Reported advantages of LLM investing strategies weaken substantially over about two decades and 100+ symbols. They were too cautious in bull markets and too aggressive in bear markets. | Li, Kim, Cucuringu, Ma, FINSABER (May 2025; v5). <https://arxiv.org/abs/2505.07078> | P | INV-011, INV-012 |
| F-003 | Strong scores on static financial Q&A do not reliably carry over to trading decisions. Profit figures not verified. | StockBench (Oct 2025; v2 Mar 2026). <https://arxiv.org/abs/2510.02209> | P | INV-004 |
| F-004 | Authors report that traditional factors lose predictive power over time and that constrained LLM factor search decays less. Self-reported; not independently replicated to our knowledge. | Tang et al., AlphaAgent (Feb 2025; v2 Jun 2025). <https://arxiv.org/abs/2502.16789> | P | INV-003 |
| F-005 | Across 97 published predictors, portfolio returns were 26% lower out of sample and 58% lower after publication. | McLean & Pontiff, *Journal of Finance* 71(1), 2016. DOI 10.1111/jofi.12365 | S | INV-003, INV-012 |
| F-006 | Given the number of factors already tested, a new factor should clear a t-statistic above 3.0, not 2.0. | Harvey, Liu, Zhu, *Review of Financial Studies* 29(1), 2016. <https://www.nber.org/papers/w20592> | P | INV-012 |
| F-007 | Samples truncated by survival show performance persistence that is not real. | Brown, Goetzmann, Ibbotson, Ross, *Review of Financial Studies* 5(4), 1992. | S | INV-011 |
| F-008 | India: SEBI's "Guidelines for Research Analysts" circular of 8 Jan 2025 requires an RA to disclose to clients the extent of AI tool use. The RA stays responsible for the output. Circular number unconfirmed (…/CIR/2025/004 vs /003). | SEBI circular, 8 Jan 2025; commentary: <https://www.mondaq.com/india/securities/1574012/> | S | INV-022, INV-026 |
| F-009 | India: SEBI published a consultation paper on responsible AI/ML use on 20 Jun 2025. As of late Nov 2026, press reports say final guidelines are expected but not issued; themes are disclosure, accountability and human-in-the-loop. | <https://www.medianama.com/2026/11/223-sebi-ai-disclosure-human-oversight-rules/> | S | INV-022 |
| F-010 | US: on 18 Mar 2024 the SEC settled with Delphia (USD 225,000) and Global Predictions (USD 175,000) for false statements about their AI use, including Marketing Rule violations. | SEC press release 2024-36. <https://www.sec.gov/newsroom/press-releases/2024-36> | P | INV-026 |
| F-011 | US: SEC Rule 206(4)-1 allows hypothetical performance in adviser marketing only with policies matching it to the audience and with disclosure of criteria, assumptions, risks and limits. | 17 CFR 275.206(4)-1. <https://www.ecfr.gov/current/title-17/chapter-II/part-275/section-275.206(4)-1> | P | INV-013, INV-026 |

## 4. Assumptions

| ID | Assumption | Refuted if |
|---|---|---|
| A-001 | Benchmark-relative return over a fixed horizon is a useful measure of recommendation quality for our user. | User research shows they act on a different horizon or goal. |
| A-002 | Point-in-time data of adequate quality is obtainable for the chosen market within budget. | A vendor audit finds restated values without the original vintage and timestamp. |
| A-003 | LLMs extract facts from filings and news more accurately than rule-based parsers. | On a labelled sample, LLM extraction does not beat the baseline. |
| A-004 | A small team can run the approval gate at the planned volume. | Approval delay exceeds the measured half-life of the signals. |
| A-005 | Forward (post-cutoff) evaluation yields enough samples to judge a signal in tolerable time. | A power analysis shows the wait exceeds the team's runway. |

## 5. Open questions

| ID | Question | Who decides |
|---|---|---|
| OQ-001 | Market(s): India, US or both? | Project owner |
| OQ-002 | Primary user: retail, registered analysts/advisers, or own capital? | Project owner |
| OQ-003 | Recommendation horizon? | Project owner |
| OQ-004 | Regulatory posture: registered entity, partner, or undecided? | Project owner, with counsel |
| OQ-005 | Team and roles; who may be the accountable human (INV-022)? | Project owner |
| OQ-006 | Constraints: cloud, budget, languages, PM tool? | Project owner |
| OQ-007 | How do we establish a model's true training cutoff when the vendor's stated date is vague (INV-014)? | Tech lead |
| OQ-008 | How are thresholds adjusted for trial count (INV-012): fixed hurdle, or a formal correction? | Tech lead |
