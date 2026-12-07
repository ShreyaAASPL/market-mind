# 06 · Project plan

Status: Draft for review · Last updated: 2026-12-06 · Depends on: [01](01-epistemics.md)–[05](05-architecture.md)

No dates are given. There is no team or budget yet (OQ-005, OQ-006). Phases are ordered by dependency and end on a test.

## 1. Phases

```mermaid
flowchart LR
    P0[P0 Docs] --> P1[P1 Data and PIT store]
    P1 --> P2[P2 Harness and baselines]
    P2 --> P3[P3 First signal family]
    P3 --> P4[P4 Forward paper trading]
    P4 --> G{"OQ-004 decided?<br/>SC-5 passed?"}
    G -- yes --> P5[P5 User surface]
    G -- no --> STOP[Report result. No release.]
```

| Phase | Goal | Exit criteria (all testable) |
|---|---|---|
| P0 Docs | Agreed foundations | Owner has approved or rejected each doc and ADR. Every item in open-questions.md is closed or has an owner. |
| P1 Data and PIT store | Facts with two clocks | Leak test passes in CI. An update on an observation is refused. A historical universe contains a later-delisted instrument. A rerun of any collector writes nothing new. |
| P2 Harness and baselines | Honest scoring before any signal | Harness has no import of generation code. Naive baselines flow through ledger and harness. A random-pick baseline scores a net excess return near minus its cost. Issued = scored + pending. |
| P3 First signal family | One registered hypothesis, end to end | Hypothesis registered before its first run. Draft blocked on a risk breach. Draft without an approver refused. Every claim has an evidence link. Numeral lint passes. |
| P4 Forward paper trading | A forward record | Daily operation in both markets for the longest registered horizon plus one month. Missed collection days ≤ 2† per market per quarter. Monthly audit report clean. SC-5 evaluated and reported, pass or fail. |
| P5 User surface | Readable, bounded release | OQ-004 decided. Registered Actor per market. Counsel review done. SC-7 passed. Public-claims checklist passed. |

† Proposed; owner confirms.

## 2. Backlog

Each row becomes one issue. "Deps" lists backlog IDs.

### P0 Docs

| ID | Title | Description | Acceptance check | Deps |
|---|---|---|---|---|
| BL-001 | Owner review of docs and ADRs | Approve, reject or amend docs 01–07 and ADR-0002 to 0007. | Each ADR status is Accepted or Rejected. | – |
| BL-002 | Close unverified claims | Read each item in open-questions.md "Unverified claims" at its primary source. | Each item is confirmed with a quote and date, or the claim is removed. | – |
| BL-003 | Read data licence terms | Read terms for NSE, BSE and each candidate US price source. | ADR-0006 lists each source with terms, access date and a yes/no. | – |

### P1 Data and PIT store

| ID | Title | Description | Acceptance check | Deps |
|---|---|---|---|---|
| BL-010 | Repository skeleton and CI | Two packages, tests, lint, type check. | CI is green on an empty change and red on a failing test. | BL-001 |
| BL-011 | Observation and Source Document schema | Tables with `event_at`, `knowable_at`; insert-only. | A test that updates or deletes an observation is refused by the database. | BL-010 |
| BL-012 | Issuer and Instrument ID map | Internal IDs; tickers with validity dates. | A reused ticker resolves to two instruments on two dates. | BL-011 |
| BL-013 | Collector: US filings | Fetch from EDGAR within its access rules; store raw by hash. | Rerun adds no rows. Request rate stays under the limit in a test. | BL-011 |
| BL-014 | Collector: prices and corporate actions | Both markets, from sources approved in ADR-0006. | Every row has a real `knowable_at`. Rerun adds no rows. A simulated late run is recorded as late. | BL-003, BL-012 |
| BL-015 | Point-in-time universe builder | Membership as of any date, including names delisted later. | A past-date universe includes an instrument that has since delisted. | BL-012, BL-014 |
| BL-016 | `as_of` reads and leak test | Every read takes `as_of`. | A test inserts a later-knowable fact; an earlier `as_of` read excludes it; CI fails if it leaks. | BL-011 |
| BL-017 | Run log and model registry | Record run inputs and versions; model versions with cutoffs. | A run row holds snapshot hash and code version. A model without a cutoff is refused. | BL-010 |

### P2 Harness and baselines

| ID | Title | Description | Acceptance check | Deps |
|---|---|---|---|---|
| BL-020 | Recommendation ledger | Append-only, hash-chained; required fields enforced. | Insert without benchmark, horizon, cost model, risk assessment or approver is refused. Update is refused. Chain verifies; a tampered row is detected. | BL-011 |
| BL-021 | Rule registry: benchmark, cost model, risk policy | Versioned rules per market. Starts with a default risk policy so baselines can pass the ledger. | A rule change creates a new version; old recommendations keep the old one. | BL-010 |
| BL-022 | Evaluation harness | Separate package; reads ledger and PIT store only. | Import check passes. A fixture ledger scores to known values, net of costs. | BL-016, BL-020, BL-021 |
| BL-023 | Naive baselines | Random pick, benchmark itself, equal weight; through the full path, with the default risk policy and a named approver. | Baselines appear in the ledger and are scored. Random pick ≈ minus cost, within a stated tolerance. | BL-015, BL-022 |
| BL-024 | Trial registry and threshold policy | Register hypotheses and the horizon set; count trials. | Harness refuses an unregistered hypothesis. The counter cannot be decreased. | BL-010 |
| BL-025 | Cutoff guard | Refuse evaluation at or before a model's cutoff. | A test with such a date is refused. | BL-017, BL-022 |
| BL-026 | Replay audit | Replay a sample of runs from recorded inputs. | A replay matches; a deliberately altered input is detected. | BL-017 |
| BL-027 | Completeness reconciliation | Compare issued, scored and pending counts. | A fixture with a missing outcome raises an alert. | BL-022 |

### P3 First signal family

| ID | Title | Description | Acceptance check | Deps |
|---|---|---|---|---|
| BL-030 | Extraction layer | Schema-constrained LLM extraction with source spans, logging and cost cap. | Every extracted field has a span that exists in the document. With the cap at zero no call is made. SC-8 is measured and reported. | BL-013, BL-017 |
| BL-031 | Signal engine and first hypothesis | One registered hypothesis and signal with a kill criterion. | Registration predates the first run. Same inputs give the same values. | BL-016, BL-024 |
| BL-032 | Ranking | Candidates per universe and horizon. | Output is identical on rerun. Horizons outside the set are refused. | BL-015, BL-031 |
| BL-033 | Risk policy and assessment | Compute measures; check limits; block on breach. | A draft that breaches a limit is recorded as blocked and cannot be issued. | BL-020, BL-032 |
| BL-034 | Drafting: claims and evidence links | Build claims; verify links; numeral lint. | A claim with no link blocks the draft. A link to a fact knowable after `as_of` is refused. A free-text numeral fails lint. | BL-030, BL-032 |
| BL-035 | Approval gate | Command-line approve/reject by a named actor. | An unapproved draft cannot be issued. The approval is in the ledger with actor and time. | BL-020, BL-034 |

### P4 Forward paper trading

| ID | Title | Description | Acceptance check | Deps |
|---|---|---|---|---|
| BL-040 | Scheduled daily operation | All pipelines on schedule, both markets. | Run log shows each pipeline per trading day; gaps are listed. | BL-023, BL-035 |
| BL-041 | Monitor | Signal decay, kill criteria, hash chain, cost cap alerts. | A simulated breach of a kill criterion retires the signal. A tampered chain raises an alert. | BL-026, BL-027, BL-040 |
| BL-042 | Paper record report | Generated from ledger and outcomes only. | Every figure in the report traces to a ledger or outcome row. | BL-040 |

### P5 User surface

| ID | Title | Description | Acceptance check | Deps |
|---|---|---|---|---|
| BL-050 | Retail view | Read-only, non-personalised, with disclosures. | Shows terms, risk, evidence and the full record, including losses. Collects no financial profile. | BL-054 |
| BL-051 | Analyst workbench | Approval and evidence review in a browser. | An approval made here matches BL-035 in the ledger. | BL-054 |
| BL-052 | Reader understanding test | Run SC-7. | Result reported against the 80% threshold. | BL-050 |
| BL-053 | Public-claims checklist and evidence pack | Checklist for any public text; pack for buyers. | Every claim in the pack cites a ledger query. | BL-042 |
| BL-054 | Posture decision and counsel review | Decide OQ-004 per market; name the registered Actor. | Written decision; counsel sign-off recorded. | BL-042 |

## 3. Risk register

| ID | Risk | Likelihood | Impact | Response |
|---|---|---|---|---|
| R-01 | No signal clears SC-5 | High (F-002, F-005) | The product has no edge to show | Planned for: the result is reported and nothing is released. The audit system remains the deliverable. |
| R-02 | Free data cannot meet INV-010 and INV-011 | Medium | Phases 1 and 4 stall | BL-003 first. Forward collection as the fallback. Budget for a vendor is the escalation. |
| R-03 | Data licence bars our use (F-020) | Medium | No India prices | Read terms before building. Ask the exchange. |
| R-04 | Regulatory posture stays undecided | High | No release, ever | v0 is designed to be useful without release (evidence pack). |
| R-05 | No registered operator appears (A-006) | Medium | Same as R-04 | Test with buyers early (OQ-012). |
| R-06 | Forward record takes too long (A-005) | High | Slow proof | Start collection as early as possible. Shorter horizons mature first. |
| R-07 | Collection gaps on a single machine | Medium | Weaker record | Record gaps honestly. Move hosts if the tolerance is exceeded (ADR-0007). |
| R-08 | Model memorisation leaks into results | Medium (F-001) | False edge | Cutoff guard (BL-025). Forward-only evaluation. |
| R-09 | Rules change (F-009, F-017) | Medium | Rework of surfaces and claims | Recheck findings at each phase exit. |
| R-10 | Hidden extra trials | Medium | Inflated results | Registry before run (BL-024). No re-rolling of model output. |
| R-11 | One person holds every role | High now (OQ-005) | The approval gate is weak | Stated openly in the evidence pack. A second person before any release. |

## 4. Definition of done

A backlog item is done when:

1. its acceptance check is an automated test that passes in CI, or a recorded manual check where a test is impossible;
2. it names the invariants and primitives it touches;
3. it uses only terms from doc 02;
4. no invariant test regresses;
5. docs are updated in the same change, and doc 07 still traces;
6. a second person has reviewed it, once there is one (R-11).

## 5. How docs change

```mermaid
flowchart LR
    N[Need for change] --> Q{Which doc?}
    Q -- 01 or 02 --> A[Write an ADR]
    A --> O[Owner accepts]
    O --> E[Edit 01 or 02]
    E --> D[Re-derive later docs]
    Q -- 03 to 07 --> PR[Pull request]
    PR --> D
    D --> T[Update 07 traceability]
```

- 01 and 02 change only through an accepted ADR.
- A change to a doc requires a check of every doc after it.
- Stack ADRs stay Proposed until the owner accepts them.
- The backlog lives here until a PM tool is chosen (OQ-006). GitHub Issues is the proposed default.
