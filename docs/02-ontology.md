# 02 · Ontology: what exists

Status: Reviewed by owner 2026-12-06; changes recorded in [ADR-0001](adr/0001-review-outcomes-01-02.md) and [ADR-0008](adr/0008-ai-central-mlops.md) · Depends on: [01-epistemics.md](01-epistemics.md)

## 1. Base unit of record

**The Recommendation (PRIM-012) is the base unit of record.** Everything else exists to produce, justify or score one. It is the only thing the system asserts to the outside world, so it is what INV-013, INV-021 and INV-022 bind.

**The Observation (PRIM-001) is the base unit of input.** It is the smallest fact that can satisfy INV-010: a value with both its event time and the time we could first have known it.

The system is a path from Observations to Recommendations to Outcomes. Models sit on that path; humans hold its gates.

```mermaid
flowchart LR
    SD[Source Document] --> OB[Observation]
    OB --> SG[Signal: features and labels]
    SG --> MV[Model Version]
    MV --> SC[Signal: score]
    HY[Hypothesis] --> MV
    SC --> RC[Recommendation]
    RC --- CL[Claim]
    CL -. Evidence Link .-> OB
    RP[Risk Policy] --> RA[Risk Assessment]
    RA --> RC
    AC[Actor] -- approves --> RC
    AC -- promotes --> MV
    RC --> OC[Outcome]
    OC -. informs .-> HY
    AL[Alert] -. raised about .-> MV
    AL -. raised about .-> RC
    AC -- disposes --> AL
```

## 2. Primitives

Six were added to the kickoff candidates because 01 requires them: Cost Model, Actor, Claim, Risk Policy, Risk Assessment and Alert.

### 2.1 Definition and identity

| ID | Primitive | Definition | Identity rule (two are the same if…) |
|---|---|---|---|
| PRIM-001 | Observation | One fact about a subject, with event time and knowable time. | Same subject, field, event time, knowable time and source document. |
| PRIM-002 | Source Document | An external artefact as received, byte for byte. | Same content hash. |
| PRIM-003 | Issuer | A legal entity that issues securities. | Same internal issuer ID, mapped to legal identifiers valid over time. |
| PRIM-004 | Instrument | One tradable security of one issuer on one venue. | Same internal instrument ID. Tickers are attributes, not identity; they get reused. |
| PRIM-005 | Universe | A rule that yields the eligible instruments of one market as of a date. | Same rule version. |
| PRIM-006 | Benchmark | A rule that yields a reference return over a period. | Same rule version. |
| PRIM-007 | Hypothesis | A falsifiable claim about a signal or model, a horizon and a market, registered before it is tested. | Same registration ID. |
| PRIM-008 | Signal | A deterministic function from observations as of a time to a value per instrument. It may take other signals and a frozen model version as inputs. Features, labels and model scores are all signals. | Same code version, parameters and model version. |
| PRIM-009 | Model Version | A fixed model artefact with its training cutoff. Generative (an LLM we call) or predictive (a model we train). | Generative: same provider, model ID and version. Predictive: same artefact hash. |
| PRIM-010 | Run | One execution of a pipeline over a fixed input snapshot. A training run is a run. | Same run ID. |
| PRIM-011 | Evidence Link | A typed link from one claim to one observation. | Same claim and observation. |
| PRIM-012 | Recommendation | A dated statement about one instrument, with benchmark, horizon and cost model fixed at issue. | Same ledger ID. A correction is a new one that supersedes. |
| PRIM-013 | Outcome | The measured result of one recommendation at its horizon. | Same recommendation and evaluation version. |
| PRIM-014 | Cost Model | A versioned rule that yields the cost of a trade. | Same rule version. |
| PRIM-015 | Actor | A named human with a role. | Same actor ID. |
| PRIM-016 | Claim | One checkable statement inside a recommendation. | Same recommendation and position within it. |
| PRIM-017 | Risk Policy | A versioned rule that sets risk measures, their limits and the top-N cap. | Same rule version. |
| PRIM-018 | Risk Assessment | The computed risk measures of one recommendation, checked against one risk policy. | Same recommendation and risk policy version. |
| PRIM-019 | Alert | A condition raised by a watcher about a subject, awaiting a named human's disposition. | Same alert ID. |

### 2.2 Attributes, lifecycle, bindings

| ID | Required attributes | Lifecycle | Bound by | System of record |
|---|---|---|---|---|
| PRIM-001 | subject, field, value, unit, `event_at`, `knowable_at` (both UTC), source document; for LLM output: class (transcribed / judgement), model version, source span; bias flag | recorded → superseded (never deleted) | INV-003, 010, 023 | Point-in-time store |
| PRIM-002 | hash, origin, `published_at`, `retrieved_at` | retrieved → admitted → parsed | INV-010, 025 | External origin; our raw copy is the audit copy |
| PRIM-003 | legal name, identifiers with validity dates | active → merged / dissolved | INV-011 | External registries; internal ID map |
| PRIM-004 | issuer, venue, type, currency, tickers with validity dates, listing and delisting dates | listed → suspended → delisted | INV-011 | Exchanges; internal ID map |
| PRIM-005 | market, rule, version, effective date | proposed → active → retired | INV-011, 013 | Rule registry |
| PRIM-006 | market, rule, version, cost treatment | proposed → active → retired | INV-001, 013 | Index provider for levels; rule registry for the rule |
| PRIM-007 | statement, signal or model, horizon, market, test, threshold, `registered_at`, author | registered → tested → supported / rejected / retired | INV-004, 012 | Trial registry |
| PRIM-008 | hypothesis, code version, parameters, model version (if any), kill criterion | candidate → live → retired | INV-003, 004, 010, 020 | Internal |
| PRIM-009 | kind, training cutoff, purpose; generative: provider, model ID; predictive: artefact hash, training run, data snapshot, label definition, validation report, stage, promoter | generative: registered → approved → retired. Predictive: see §3.2 | INV-014, 020, 025, 027 | Model registry |
| PRIM-010 | pipeline, code version, model versions, input snapshot (`as_of`), seed, start/end, raw LLM outputs | started → succeeded / failed | INV-010, 025 | Run log |
| PRIM-011 | claim, observation, relation type, source span | created (immutable) | INV-023 | Recommendation ledger |
| PRIM-012 | instrument, direction, track (live / shadow), `issued_at`, horizon (from the registered set), benchmark, cost model, universe, run, model version, risk assessment, approver, version, supersedes | see §3.1 | INV-001, 013, 021, 022, 026 | Recommendation ledger |
| PRIM-013 | recommendation, `evaluated_at`, gross return, cost, benchmark return, net excess return, evaluation version | pending → scored | INV-001, 002, 014, 024, 026 | Evaluation store |
| PRIM-014 | market, rule, version, effective date | proposed → active → retired | INV-002, 013 | Rule registry |
| PRIM-015 | name, role (approver / promoter / disposer / admin), authority, registration (if any), validity dates | active → inactive | INV-022, 027 | Access control |
| PRIM-016 | recommendation, text, kind (fact / computed / judgement), computed fields used | created (immutable) | INV-020, 023 | Recommendation ledger |
| PRIM-017 | measures, limits, top-N cap, version, effective date | proposed → active → retired | INV-005 | Rule registry |
| PRIM-018 | recommendation, risk policy version, measured values, result, `computed_at` | computed → passed / breached | INV-005, 020 | Recommendation ledger |
| PRIM-019 | subject, watcher, kind, severity, evidence, `raised_at`, disposer, disposition, `disposed_at` | raised → acknowledged → resolved / dismissed | INV-004, 027 | Alert queue |

### 2.3 Relationships

```mermaid
erDiagram
    ISSUER ||--o{ INSTRUMENT : issues
    SOURCE_DOCUMENT ||--o{ OBSERVATION : yields
    INSTRUMENT ||--o{ OBSERVATION : "is subject of"
    ISSUER ||--o{ OBSERVATION : "is subject of"
    OBSERVATION }o--o{ SIGNAL : feeds
    HYPOTHESIS ||--o{ SIGNAL : "is tested by"
    HYPOTHESIS ||--o{ MODEL_VERSION : "is tested by"
    RUN ||--o| MODEL_VERSION : trains
    MODEL_VERSION ||--o{ SIGNAL : scores
    ACTOR ||--o{ MODEL_VERSION : promotes
    UNIVERSE }o--o{ INSTRUMENT : "contains as of date"
    RUN ||--o{ RECOMMENDATION : produces
    MODEL_VERSION ||--o{ RECOMMENDATION : "scored for"
    RECOMMENDATION }o--|| INSTRUMENT : concerns
    RECOMMENDATION }o--|| BENCHMARK : "is scored against"
    RECOMMENDATION }o--|| COST_MODEL : assumes
    RECOMMENDATION }o--|| UNIVERSE : "drawn from"
    RECOMMENDATION }o--o| ACTOR : "approved by"
    RECOMMENDATION ||--|{ CLAIM : states
    CLAIM ||--|{ EVIDENCE_LINK : "is supported by"
    EVIDENCE_LINK }o--|| OBSERVATION : cites
    RISK_POLICY ||--o{ RISK_ASSESSMENT : governs
    RECOMMENDATION ||--|| RISK_ASSESSMENT : "is checked by"
    RECOMMENDATION ||--o{ OUTCOME : "is scored as"
    ACTOR ||--o{ ALERT : disposes
```

## 3. Lifecycles

### 3.1 Recommendation

```mermaid
stateDiagram-v2
    [*] --> Drafted : Run produces it
    Drafted --> Blocked : risk breach (INV-005)
    Drafted --> Rejected : approver declines
    Drafted --> Shadow : from a model not yet champion
    Drafted --> Issued : risk passed and approver signs (INV-022)
    Issued --> Superseded : correction issued as new record
    Issued --> Matured : horizon reached
    Superseded --> Matured
    Blocked --> Matured
    Rejected --> Matured
    Shadow --> Matured
    Matured --> Scored : Outcome recorded
    Scored --> [*]
```

- State changes are new ledger entries. No entry is edited (INV-021).
- **Every draft is scored, whatever its fate** (INV-024). Only Issued ones form the record shown to readers.
- Scoring blocked, rejected and shadow drafts shows whether the risk policy, the approver and each model add value.

### 3.2 Predictive Model Version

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

- One champion per market and horizon.
- Retraining creates a new Registered version. Nothing is promoted automatically (INV-027).

### 3.3 Alert

Raised → acknowledged → resolved or dismissed. Each step names an Actor. A pre-registered kill criterion may retire a signal or model at once; the alert then records what the rule did.

## 4. Two clocks on every Observation

```mermaid
timeline
    title One quarterly earnings figure
    31 Mar : Quarter ends : event_at
    10 May : Company files result : knowable_at (version 1)
    02 Aug : Company restates : knowable_at (version 2, new record)
```

A query as of 1 June sees version 1 only. Version 2 never overwrites it (INV-010).

The same holds for labels. Whether a stock beat its benchmark over six months from 1 January is knowable on 1 July, not before. A model trained in March may not use it (INV-010, INV-014).

## 5. Systems of record

| Fact | Authoritative source | Our role |
|---|---|---|
| Prices, volumes, listing and delisting | Exchange | Copy with `knowable_at`; never edit |
| Filings and disclosures | Regulator or exchange filing system | Store raw document and hash |
| Corporate actions | Exchange / depository | Copy; adjustments computed by code, raw values kept |
| Issuer identity | Legal registries | Maintain the internal ID map |
| Benchmark levels | Index provider | Copy |
| Recommendations, claims, evidence links, risk assessments, approvals | **Recommendation ledger (internal)** | Authoritative; append-only |
| Outcomes | **Evaluation store (internal)** | Authoritative; written only by the harness |
| Hypotheses, trial count, horizon set | **Trial registry (internal)** | Authoritative; append-only |
| Runs, model versions, stages, promotions | **Run log and model registry (internal)** | Authoritative |
| Universe, benchmark, cost and risk rules | **Rule registry (internal)** | Authoritative; versioned |
| Alerts and dispositions | **Alert queue (internal)** | Authoritative; append-only |

Rule: for external facts the outside source is right and we record when we learned it. For our own assertions the ledger is right and nothing else may contradict it. Data vendors and tracking tools are carriers, not authorities.

## 6. Taxonomy

```mermaid
flowchart TD
    R[Things that exist] --> W[World]
    R --> K[Knowledge]
    R --> J[Judgement]
    R --> G[Governance]
    W --> W1[Issuer]
    W --> W2[Instrument]
    K --> K1[Source Document]
    K --> K2[Observation]
    K2 --> K2a[Price]
    K2 --> K2b[Fundamental]
    K2 --> K2c[Corporate action]
    K2 --> K2d[Transcribed fact]
    K2 --> K2e[LLM judgement]
    J --> J1[Hypothesis]
    J --> J2[Signal]
    J2 --> J2a[Feature]
    J2 --> J2b[Label]
    J2 --> J2c[Model score]
    J --> J3[Recommendation]
    J3 --> J3a[Claim]
    J3 --> J3b[Evidence Link]
    J3 --> J3c[Risk Assessment]
    J --> J4[Outcome]
    J --> J5[Alert]
    G --> G1[Universe]
    G --> G2[Benchmark]
    G --> G3[Cost Model]
    G --> G4[Risk Policy]
    G --> G5[Model Version]
    G --> G6[Run]
    G --> G7[Actor]
```

## 7. Glossary

Every term maps to a primitive. Terms that do not are deleted.

| Term | Maps to |
|---|---|
| Stock, share, security | Instrument |
| Company | Issuer |
| Ticker, symbol | Attribute of Instrument (not identity) |
| Price, fundamental, corporate action, news item | Observation (by type) |
| Filing, article, transcript | Source Document |
| Restatement | New Observation that supersedes |
| Factor, feature | Signal |
| Label, target | Signal computed at maturity; knowable only then |
| Score, probability, rank | Signal produced by a Model Version |
| Training set, feature matrix | Input snapshot of a training Run |
| Experiment, training run | Hypothesis + Run (a trial) |
| Model, classifier, regression, LLM | Model Version (by kind) |
| Champion, challenger, shadow | Stages of a Model Version; track of a Recommendation |
| Model card, validation report | Attribute of Model Version |
| Drift, decay, anomaly, thesis break | Kinds of Alert |
| Idea, thesis | Hypothesis |
| Backtest, walk-forward | Run (never an Outcome) |
| Call, pick, rating | Recommendation |
| Reason, statement, attribution | Claim |
| Citation, source span | Evidence Link |
| Return, hit, miss, track record | Outcome (track record = Outcomes of issued Recommendations) |
| Index | Benchmark |
| Coverage list, watchlist | Universe |
| Slippage, fees, tax | Cost Model |
| Volatility, drawdown, liquidity, concentration | Measures in a Risk Assessment |
| Limit, threshold (for risk), top-N cap | Risk Policy |
| Analyst, approver, promoter, owner | Actor |
| Alpha | **Deleted.** Use "net excess return" (attribute of Outcome) |
| Prediction, forecast | **Deleted.** Use Signal (a value) or Recommendation (an assertion) |
| Portfolio, position, order | **Deleted.** Out of scope (doc 04) |
| Confidence | **Deleted** as free text. A calibrated probability is a Signal, shown only once calibration is demonstrated (INV-026) |
| Suitability, client profile | **Deleted.** The system is not personalised (doc 04) |
| Agent, autonomous | **Deleted.** No model has authority (INV-027) |
