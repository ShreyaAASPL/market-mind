# 01 · Epistemics: what we know

Status: Reviewed by owner 2026-12-06; changes recorded in [ADR-0001](adr/0001-review-outcomes-01-02.md) and [ADR-0008](adr/0008-ai-central-mlops.md) · Depends on: nothing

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
| INV-005 | A shareholder can lose the full amount invested. No recommendation removes that. | Equity is the residual claim: everyone else is paid first. | Every recommendation carries a risk assessment against limits fixed in advance. A breach blocks release. | Ledger rejects a release without a passing risk assessment. |

### 2.2 Of inference and measurement

| ID | Statement | Why it always holds | Design consequence | Enforcement / detection |
|---|---|---|---|---|
| INV-010 | A decision may use only what was knowable at that moment. | Causality: later facts cannot inform earlier choices. | Every fact stores event time and knowable time. Restatements add records; they never overwrite. | Queries take an `as_of` time. Leak tests fail the build if any input has `knowable_at > as_of`. |
| INV-011 | Selecting the sample on its outcome biases the estimate. | Conditioning on survival removes the failures from the average. | The universe is defined as of each date and includes names that later died or delisted. | Universe membership is point-in-time; test checks delisted instruments appear in historical universes. |
| INV-012 | At a fixed threshold, more hypotheses tried means more false discoveries. | Probability: chance alone passes some tests. | Every trial is registered before it runs, including failures. Each signal–horizon–market combination is its own trial. So is every training run, feature set and model setting. Thresholds rise with the trial count. | Harness scores only registered hypotheses; trial counter is append-only. |
| INV-013 | A claim can be tested only if its benchmark, horizon and cost assumption are fixed before the outcome. | Otherwise any outcome can be made to look right afterwards. | These three are required fields, frozen at issue. A user may choose a horizon only from a set registered in advance; each horizon is a separate recommendation. | Ledger rejects a recommendation missing any of them, or with a horizon outside the set. |
| INV-014 | A model cannot be evaluated on data it may have seen in training. | Skill and recall produce the same output; they cannot be told apart. | Each model version records its training cutoff. Evaluation uses only later dates. This binds the LLMs we call and the models we train. A label is knowable only once its horizon has matured. | Harness rejects any evaluation date ≤ model cutoff. LLM judgements on documents dated at or before that LLM's cutoff are flagged and excluded. |

### 2.3 Of this system (laws we impose)

These hold because we enforce them, not because nature does.

| ID | Statement | Why we impose it | Design consequence | Enforcement / detection |
|---|---|---|---|---|
| INV-020 | Generative models read; deterministic code computes. A frozen predictive model is deterministic code. No number in an output comes from a generative model's arithmetic. | A generative model's arithmetic is unverifiable and non-repeatable. A frozen model with fixed inputs gives the same score every time. | LLM steps emit structured extractions with source spans. Scores come from a versioned, frozen model artefact. All other numbers come from code. | Output schema: every number links to a computed field; lint rejects free-text numerals. A score is reproducible from artefact hash and inputs. |
| INV-021 | A recommendation is immutable, timestamped and versioned. | An editable record cannot be audited (INV-013). | Append-only ledger. Corrections are new records that supersede. | No update or delete rights on the ledger; hash chain verified on schedule. |
| INV-022 | Every recommendation has a named accountable human who approved it before release. | Accountability cannot rest with software. | Human approval gate before release. | Ledger rejects release without an approver identity and timestamp. |
| INV-023 | Every claim in a recommendation traces to recorded observations. | An untraceable claim cannot be checked (INV-010). | Evidence links are required. | Release blocked if any claim has zero evidence links. |
| INV-024 | Evaluation is independent of generation, and every issued recommendation is scored. | A generator that grades itself, or picks what gets graded, measures nothing (INV-011). | Separate harness, separate code path. No opt-out from scoring. | Harness reads only the ledger; reconciliation: issued count = scored + pending. |
| INV-025 | Every run can be replayed from recorded inputs and versions. | Without replay, an error cannot be located. | Runs log input snapshot, code version, model version and raw LLM outputs. | Scheduled replay of sampled runs; mismatch raises an incident. |
| INV-026 | We claim publicly only what the ledger supports. | Regulators penalise overstated AI and performance claims (F-010, F-011, F-017). | Any performance or capability statement cites ledger records. | Review checklist for public text; no claim without a ledger query. |
| INV-027 | A model has no authority. It cannot approve, issue, promote itself, or change a rule, threshold or policy. | Accountability and repeatability both fail if a model can change what it is judged by or what is released. | AI proposes. Rules fixed in advance and named humans dispose. Three human gates: promote a model, approve a recommendation, dispose of an alert. | No model process holds rights to write an approval, a promotion or a rule. Registry and ledger reject those writes without a named Actor. |

### 2.4 Disposition of the seeds

| Seed | Result | Where |
|---|---|---|
| Point-in-time | Accepted | INV-010 |
| Benchmark, horizon, cost fixed in advance | Accepted | INV-013 |
| Every trial counts | Accepted | INV-012 |
| Dead and delisted in the universe | Refined: a case of outcome selection | INV-011 |
| Costs are certain; returns are not | Refined: the *size* of a cost can vary; that it is incurred and non-negative does not | INV-002 |
| Public information loses value as it spreads | Refined: the invariant is the direction. The *rate* is a finding | INV-003, F-005 |
| LLMs read; code computes | Refined (ADR-0008): generative models read. A frozen predictive model counts as deterministic code | INV-020 |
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

### 3.1 Added after review

Accessed 2026-12-06. Same levels as above.

| ID | Finding | Source (date) | Level | Used by |
|---|---|---|---|---|
| F-012 | Of 66,465 US households at a discount broker in 1991–1996, those that traded most earned 11.4% a year while the market returned 17.9%. The authors attribute the gap to trading costs and frequency. Later work disputes how general this is. | Barber & Odean, *Journal of Finance* 55(2), 2000. <https://econpapers.repec.org/RePEc:bla:jfinan:v:55:y:2000:i:2:p:773-806> | P | INV-002; doc 03 |
| F-013 | US: 79% of active large-cap equity funds underperformed the S&P 500 in 2025, and 89% over five years. The matching India figure was not confirmed. | SPIVA US Year-End 2025. <https://www.spglobal.com/spdji/en/spiva/article/spiva-us-year-end-2025/> | P | INV-001; doc 03 |
| F-014 | India: no person may act as, or hold itself out as, a research analyst without SEBI registration, unless exempt. In force since 1 Dec 2014. | SEBI press release on the Research Analysts Regulations, 2014. <https://www.sebi.gov.in/media/press-releases/nov-2014/commencement-of-sebi-research-analysts-regulations-2014_28475.html> | P | doc 04 |
| F-015 | India: acting as, or holding out as, an investment adviser needs SEBI registration. Advice counts when given for consideration. Exact definitions not read at source. | SEBI (Investment Advisers) Regulations, 2013. <https://www.sebi.gov.in/media/press-releases/may-2013/sebi-investment-advisers-regulations-2013_24819.html> | S | doc 04 |
| F-016 | US: the Advisers Act definition of "investment adviser" is broad but excludes the publisher of a bona fide publication of general and regular circulation. In *Lowe v. SEC* (1985) the Court applied this to impersonal, disinterested, regularly published newsletters. | 15 U.S.C. § 80b-2(a)(11); *Lowe v. SEC*, 472 U.S. 181. <https://www.law.cornell.edu/supremecourt/text/472/181> | P | doc 04 |
| F-017 | India: SEBI's Past Risk and Return Verification Agency (PaRRVA) began service on 4 May 2026 for investment advisers, research analysts and algo providers. Press reports say only verified metrics may be communicated after a transition period. | SEBI circular, 29 Apr 2026. <https://www.sebi.gov.in/legal/circulars/apr-2026/operationalisation-of-past-risk-and-return-verification-agency-parrva-_101185.html> | P (transition date: S) | INV-026; doc 04 |
| F-018 | India: SEBI-regulated entities may not associate with unregistered persons who give securities advice or make return claims (circulars of Oct 2024 and 29 Jan 2025). | Commentary: <https://www.mondaq.com/india/securities/1580788/> | S | doc 04 |
| F-019 | US: SEC EDGAR limits each user to 10 requests per second and asks automated clients to declare a User-Agent. | SEC, "Accessing EDGAR Data". <https://www.sec.gov/os/accessing-edgar-data> | P | ADR-0006 |
| F-020 | India: NSE controls use and redistribution of its market data, charges for commercial use, and bars scraping of its data portal without consent. Terms for the public daily archives in our use case are not confirmed. | NSE Data Policy. <https://www.nseindia.com/market-data/nse-data-policy> | P (excerpts) | ADR-0006 |
| F-021 | Standard GitHub-hosted Actions runners are free for public repositories. | GitHub Docs, Actions billing. <https://docs.github.com/en/billing/concepts/product-billing/github-actions> | P | ADR-0007 |
| F-022 | The current default Claude model is `claude-opus-5-5`, listed at USD 4 / 20 per million input / output tokens. Current model IDs carry no dated snapshot suffix. Batch processing is listed at half price. Training cutoffs were not stated in the reference checked. | Claude API reference bundled with Claude Code (cached 2026-11-03). Not checked against the live documentation. | S | ADR-0005 |

### 3.2 Added with ADR-0008: machine learning and historical data

Accessed 2026-12-06. Same levels as above.

| ID | Finding | Source (date) | Level | Used by |
|---|---|---|---|---|
| F-023 | Across ML methods for predicting stock returns, trees and neural networks did best. The gain came from nonlinear interactions. All methods agreed on the main predictors: momentum, liquidity, volatility. | Gu, Kelly, Xiu, *Review of Financial Studies* 33(5), 2020. <https://www.nber.org/papers/w25398> | P (abstract) | ADR-0008, 0009 |
| F-024 | When labels span overlapping periods, ordinary cross-validation leaks the answer into training. Purging and an embargo between train and test address it. | López de Prado, *Advances in Financial Machine Learning*, 2018; summary: <https://en.wikipedia.org/wiki/Purged_cross-validation> | S | INV-014; doc 05 |
| F-025 | GPT sentiment on news headlines was distorted by what the model knew about the named company. Anonymised headlines did better inside the model's training window. | Glasserman & Lin, arXiv:2309.17322, 2023. <https://arxiv.org/abs/2309.17322> | P (abstract) | INV-014; doc 05 |
| F-026 | US bank model-risk guidance SR 11-7 was replaced in April 2026. Independent validation and effective challenge are reported to carry forward. Not binding on us; a design reference. | Commentary: <https://risktemplate.com/blog/2026-05-02-occ-fed-fdic-revised-model-risk-management-guidance-2026/> | S | INV-024, 027 |
| F-027 | The SEC withdrew its proposed rule on predictive data analytics on 12 Jun 2025. Existing adviser duties still apply. | SEC rule page. <https://www.sec.gov/rules/2023/07/s7-12-23> | P | doc 04 |
| F-028 | SEBI's June 2025 consultation paper rests on five pillars: model governance, investor protection and disclosure, testing, fairness and bias, data privacy and cybersecurity. It asks for continuous monitoring and human oversight. | Commentary: <https://www.mondaq.com/india/new-technology/1642480/> | S | INV-027; doc 04 |
| F-029 | In the standard US research database, correct final returns were missing for most stocks delisted for negative reasons since 1962. The omitted returns were large, so returns computed without them were biased upward. | Shumway, *Journal of Finance* 52(1), 1997. <https://ideas.repec.org/a/bla/jfinan/v52y1997i1p327-40.html> | P (abstract) | INV-011; ADR-0006 |
| F-030 | Standard fundamentals files are overwritten with restated values. "Point-in-time" products keep each vintage. A vendor's date stamp can differ from the public filing date. Vendor claims of "no look-ahead" are not independent audits. | UNC research tools on Compustat Snapshot. <https://kenanflaglerresearchtools.web.unc.edu/research-resource/compustat-snapshot/> | S | INV-010; ADR-0006 |
| F-031 | Overlapping long-horizon returns hold little independent information. Long-horizon tests effectively have small samples. | Boudoukh, Richardson, Whitelaw, *Review of Financial Studies* 21(4), 2008. <https://www.nber.org/papers/w11841> | P (abstract) | INV-012; ADR-0006 |
| F-032 | The SEC publishes free quarterly data sets extracted from XBRL financial statements, from 2009. Whether they carry the filing acceptance time was not confirmed. | SEC, Financial Statement Data Sets. <https://www.sec.gov/data/financial-statement-data-sets> | P | ADR-0006 |
| F-033 | The standard US research database covers NYSE from end-1925 and Nasdaq from December 1972, and includes inactive companies. Final (delisting) returns are not always present. | Harvard Business School library on CRSP. <https://www.library.hbs.edu/find/databases/center-for-research-in-security-prices-crsp> | S | ADR-0006 |
| F-034 | A widely used Indian company database holds time series from about 1990. How it handles firms that exited was not independently verified. | Library guides on CMIE Prowess. <https://library.iimcal.ac.in/cmie-prowessdx/> | S | ADR-0006 |
| F-035 | Exchanges are writing ML and AI use into market-data licences. Training a model on the data may need explicit permission, and derived data is licensed separately. | Nasdaq Data AI Policy. <https://nasdaqtrader.com/content/AdministrationSupport/AgreementsData/Data_AI_Policy.pdf>; CME notice, June 2026. <https://www.cmegroup.com/market-data/files/market-data-license-agreement-updates-june-2026.pdf> | P (excerpts) | ADR-0006 |
| F-036 | NSE sells end-of-day and historical data through its data arm. Coverage of corporate actions and delisted securities was not confirmed. | NSE Data & Analytics. <https://www.nseindia.com/market-data/eod-historical-data-subscription> | P (excerpts) | ADR-0006 |

## 4. Assumptions

| ID | Assumption | Refuted if |
|---|---|---|
| A-001 | Benchmark-relative return over a fixed horizon is a useful measure of recommendation quality for our user. | User research shows they act on a different horizon or goal. |
| A-002 | Point-in-time history with dead names is obtainable for both markets, on terms that allow model training. | No source passes the admission tests of ADR-0006, or the licence bars training (F-035). |
| A-003 | LLMs extract facts from filings and news more accurately than rule-based parsers. | On a labelled sample, LLM extraction does not beat the baseline. |
| A-004 | A small team can run the approval gate on the top-N per market and horizon at the planned cadence. | Approval delay exceeds the measured half-life of the signals. |
| A-005 | Forward (post-cutoff) evaluation yields enough samples to judge a signal in tolerable time. | A power analysis shows the wait exceeds the team's runway. |
| A-006 | Whoever operates the system for real users will be, or will partner with, a registered entity in each market. We build a tool for that operator. | Buyers want direct, unregistered distribution to retail users. |
| A-007 | A small registered set of horizons serves users who want to "choose" a horizon. | Users need horizons outside the set often enough to matter. |
| A-008 | A buyer values an auditable forward record more than a backtest. | Buyer conversations ask for backtested returns first and discount the forward record. |
| A-009 | A model trained on history ranks usefully on forward data. | No rung of the model ladder clears its registered threshold on the forward record. |
| A-010 | The nonlinear model adds enough over the linear one to justify its opacity. | The tree model does not beat the linear rung forward by the registered margin. |
| A-011 | LLM judgements add predictive value beyond prices and fundamentals. | A model without them does as well on documents dated after the LLM's cutoff. |
| A-012 | An approver shown a model score still exercises independent judgement. | Approval rate is near 100%, or rejected drafts do no worse than approved ones. |

## 5. Open questions

| ID | Question | Status | Who decides |
|---|---|---|---|
| OQ-001 | Market(s)? | **Answered:** India and US | Owner |
| OQ-002 | Primary user? | **Answered:** retail investors, and advisers/analysts | Owner |
| OQ-003 | Recommendation horizon? | **Answered:** user-chosen. Read as "from a registered set" (ADR-0001, D3) | Owner |
| OQ-004 | Regulatory posture? | **Open.** Blocks any external release (doc 04) | Owner, with counsel |
| OQ-005 | Team and roles; who is the accountable human (INV-022)? | **Open.** Idea stage; no team. Proposed: the owner approves during paper trading | Owner |
| OQ-006 | Constraints? | **Partly answered:** budget is not a constraint for now; baseline budgets are set later. Language answered by ADR-0002 and the PM tool by ADR-0010 (both Accepted 2026-12-07). Cloud and region still open (Q-12) | Owner |
| OQ-007 | How do we establish a model's training cutoff when the stated date is vague (INV-014)? | Open | Tech lead |
| OQ-008 | How are thresholds adjusted for trial count (INV-012)? | Open | Tech lead |
| OQ-009 | Which horizons are in the registered set? Proposed: 1, 3, 6 and 12 months | Open | Owner |
| OQ-010 | Which source supplies history and daily data for each market? Chosen by admission test (ADR-0006) | Open | Tech lead |
| OQ-011 | Do the data licences allow collection, model training, derived data, and transfer to a buyer (F-020, F-035)? | Open | Owner, with counsel |
| OQ-012 | Who are the "buyers": acquirers of the system, licensees, or registered entities who will operate it? Tests A-006 | Open | Owner |
| OQ-013 | Which cloud provider and region? May depend on the operator's regulator | Open | Owner |
| OQ-014 | Retraining cadence, top-N cap, and the baseline budget per phase | Open | Owner |
