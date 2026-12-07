# 02 · Ontology: what exists

Status: Reviewed by owner 2026-12-06; changes recorded in [ADR-0001](adr/0001-review-outcomes-01-02.md) · Depends on: [01-epistemics.md](01-epistemics.md)

## 1. Base unit of record

**The Recommendation (PRIM-012) is the base unit of record.** Everything else exists to produce, justify or score one. It is the only thing the system asserts to the outside world, so it is what INV-013, INV-021 and INV-022 bind.

**The Observation (PRIM-001) is the base unit of input.** It is the smallest fact that can satisfy INV-010: a value with both its event time and the time we could first have known it.

The system is a path from Observations to Recommendations to Outcomes.

```mermaid
flowchart LR
    SD[Source Document] --> OB[Observation]
    OB --> SG[Signal]
    HY[Hypothesis] --> SG
    SG --> RC[Recommendation]
    RC --- CL[Claim]
    CL -. Evidence Link .-> OB
    RP[Risk Policy] --> RA[Risk Assessment]
    RA --> RC
    RC --> OC[Outcome]
    OB --> OC
    OC -. informs .-> HY
```

## 2. Primitives

Five were added to the kickoff candidates because 01 requires them: Cost Model, Actor, Claim, Risk Policy and Risk Assessment.

### 2.1 Definition and identity

| ID | Primitive | Definition | Identity rule (two are the same if…) |
|---|---|---|---|
| PRIM-001 | Observation | One fact about a subject, with event time and knowable time. | Same subject, field, event time, knowable time and source document. |
| PRIM-002 | Source Document | An external artefact as received, byte for byte. | Same content hash. |
| PRIM-003 | Issuer | A legal entity that issues securities. | Same internal issuer ID, mapped to legal identifiers valid over time. |
| PRIM-004 | Instrument | One tradable security of one issuer on one venue. | Same internal instrument ID. Tickers are attributes, not identity; they get reused. |
| PRIM-005 | Universe | A rule that yields the eligible instruments of one market as of a date. | Same rule version. |
| PRIM-006 | Benchmark | A rule that yields a reference return over a period. | Same rule version. |
| PRIM-007 | Hypothesis | A falsifiable claim about a signal, horizon and market, registered before it is tested. | Same registration ID. |
| PRIM-008 | Signal | A deterministic function from observations as of a time to a value per instrument. | Same code version and parameters. |
| PRIM-009 | Model Version | A fixed model artefact, with its training cutoff. | Same provider, model ID and version (or weights hash). |
| PRIM-010 | Run | One execution of a pipeline over a fixed input snapshot. | Same run ID. |
| PRIM-011 | Evidence Link | A typed link from one claim to one observation. | Same claim and observation. |
| PRIM-012 | Recommendation | A dated statement about one instrument, with benchmark, horizon and cost model fixed at issue. | Same ledger ID. A correction is a new one that supersedes. |
| PRIM-013 | Outcome | The measured result of one recommendation at its horizon. | Same recommendation and evaluation version. |
| PRIM-014 | Cost Model | A versioned rule that yields the cost of a trade. | Same rule version. |
| PRIM-015 | Actor | A named human with a role. | Same actor ID. |
| PRIM-016 | Claim | One checkable statement inside a recommendation. | Same recommendation and position within it. |
| PRIM-017 | Risk Policy | A versioned rule that sets risk measures and their limits. | Same rule version. |
| PRIM-018 | Risk Assessment | The computed risk measures of one recommendation, checked against one risk policy. | Same recommendation and risk policy version. |

### 2.2 Attributes, lifecycle, bindings

| ID | Required attributes | Lifecycle | Bound by | System of record |
|---|---|---|---|---|
| PRIM-001 | subject, field, value, unit, `event_at`, `knowable_at` (both UTC), source document | recorded → superseded (never deleted) | INV-003, 010, 023 | Point-in-time store |
| PRIM-002 | hash, origin, `published_at`, `retrieved_at` | retrieved → parsed | INV-010, 025 | External origin; our raw copy is the audit copy |
| PRIM-003 | legal name, identifiers with validity dates | active → merged / dissolved | INV-011 | External registries; internal ID map |
| PRIM-004 | issuer, venue, type, currency, tickers with validity dates, listing and delisting dates | listed → suspended → delisted | INV-011 | Exchanges; internal ID map |
| PRIM-005 | market, rule, version, effective date | proposed → active → retired | INV-011, 013 | Internal |
| PRIM-006 | market, rule, version, cost treatment | proposed → active → retired | INV-001, 013 | Index provider for levels; internal for the rule |
| PRIM-007 | statement, signal, horizon, market, test, threshold, `registered_at`, author | registered → tested → supported / rejected / retired | INV-004, 012 | Internal trial registry |
| PRIM-008 | hypothesis, code version, parameters, kill criterion | candidate → live → retired | INV-003, 004, 010, 020 | Internal |
| PRIM-009 | provider, model ID, version, training cutoff, purpose | registered → approved → retired | INV-014, 020, 025 | Internal model registry |
| PRIM-010 | pipeline, code version, model versions, input snapshot (`as_of`), start/end, raw LLM outputs | started → succeeded / failed | INV-010, 025 | Internal run log |
| PRIM-011 | claim, observation, relation type, source span | created (immutable) | INV-023 | Recommendation ledger |
| PRIM-012 | instrument, direction, `issued_at`, horizon (from the registered set), benchmark, cost model, universe, run, risk assessment, approver, version, supersedes | see §3 | INV-001, 013, 021, 022, 026 | Recommendation ledger |
| PRIM-013 | recommendation, `evaluated_at`, gross return, cost, benchmark return, net excess return, evaluation version | pending → scored | INV-001, 002, 014, 024, 026 | Evaluation store |
| PRIM-014 | market, rule, version, effective date | proposed → active → retired | INV-002, 013 | Internal |
| PRIM-015 | name, role, authority, registration (if any), validity dates | active → inactive | INV-022 | Internal access control |
| PRIM-016 | recommendation, text, kind (fact / computed / judgement), computed fields used | created (immutable) | INV-020, 023 | Recommendation ledger |
| PRIM-017 | measures, limits, version, effective date | proposed → active → retired | INV-005 | Internal |
| PRIM-018 | recommendation, risk policy version, measured values, result, `computed_at` | computed → passed / breached | INV-005, 020 | Recommendation ledger |

### 2.3 Relationships

```mermaid
erDiagram
    ISSUER ||--o{ INSTRUMENT : issues
    SOURCE_DOCUMENT ||--o{ OBSERVATION : yields
    INSTRUMENT ||--o{ OBSERVATION : "is subject of"
    ISSUER ||--o{ OBSERVATION : "is subject of"
    HYPOTHESIS ||--o{ SIGNAL : "is tested by"
    OBSERVATION }o--o{ SIGNAL : feeds
    UNIVERSE }o--o{ INSTRUMENT : "contains as of date"
    RUN }o--o{ MODEL_VERSION : uses
    RUN ||--o{ RECOMMENDATION : produces
    SIGNAL }o--o{ RECOMMENDATION : informs
    RECOMMENDATION }o--|| INSTRUMENT : concerns
    RECOMMENDATION }o--|| BENCHMARK : "is scored against"
    RECOMMENDATION }o--|| COST_MODEL : assumes
    RECOMMENDATION }o--|| UNIVERSE : "drawn from"
    RECOMMENDATION }o--|| ACTOR : "approved by"
    RECOMMENDATION ||--|{ CLAIM : states
    CLAIM ||--|{ EVIDENCE_LINK : "is supported by"
    EVIDENCE_LINK }o--|| OBSERVATION : cites
    RISK_POLICY ||--o{ RISK_ASSESSMENT : governs
    RECOMMENDATION ||--|| RISK_ASSESSMENT : "is checked by"
    RECOMMENDATION ||--o{ OUTCOME : "is scored as"
```

## 3. Recommendation lifecycle

```mermaid
stateDiagram-v2
    [*] --> Drafted : Run produces it
    Drafted --> Blocked : risk breach (INV-005)
    Drafted --> Rejected : approver declines
    Drafted --> Issued : risk passed and approver signs (INV-022)
    Issued --> Superseded : correction issued as new record
    Issued --> Matured : horizon reached
    Superseded --> Matured : still scored (INV-024)
    Matured --> Scored : Outcome recorded
    Blocked --> [*]
    Rejected --> [*]
    Scored --> [*]
```

State changes are new ledger entries. No entry is edited (INV-021). Blocked and rejected drafts stay in the ledger. Superseded recommendations are still scored.

## 4. Two clocks on every Observation

```mermaid
timeline
    title One quarterly earnings figure
    31 Mar : Quarter ends : event_at
    10 May : Company files result : knowable_at (version 1)
    02 Aug : Company restates : knowable_at (version 2, new record)
```

A query as of 1 June sees version 1 only. Version 2 never overwrites it (INV-010).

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
| Runs and model versions | **Run log and model registry (internal)** | Authoritative |
| Universe, benchmark, cost and risk rules | **Rule registry (internal)** | Authoritative; versioned |

Rule: for external facts the outside source is right and we record when we learned it. For our own assertions the ledger is right and nothing else may contradict it. Data carriers are not authorities.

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
    K2 --> K2d[Text extraction]
    J --> J1[Hypothesis]
    J --> J2[Signal]
    J --> J3[Recommendation]
    J3 --> J3a[Claim]
    J3 --> J3b[Evidence Link]
    J3 --> J3c[Risk Assessment]
    J --> J4[Outcome]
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
| Idea, thesis | Hypothesis |
| Backtest, experiment, job | Run |
| Trial | Hypothesis + Run |
| Call, pick, rating | Recommendation |
| Reason, statement | Claim |
| Citation, source span | Evidence Link |
| Return, hit, miss, track record | Outcome (track record = all Outcomes) |
| Index | Benchmark |
| Coverage list, watchlist | Universe |
| Slippage, fees, tax | Cost Model |
| Volatility, drawdown, liquidity, concentration | Measures in a Risk Assessment |
| Limit, threshold (for risk) | Risk Policy |
| LLM, model | Model Version |
| Analyst, approver, owner | Actor |
| Alpha | **Deleted.** Use "net excess return" (attribute of Outcome) |
| Prediction, forecast | **Deleted.** Use Signal (a value) or Recommendation (an assertion) |
| Portfolio, position, order | **Deleted.** Out of scope (doc 04) |
| Confidence | **Deleted** as free text. If needed, a computed attribute of Signal (INV-020) |
| Suitability, client profile | **Deleted.** The system is not personalised (doc 04) |
