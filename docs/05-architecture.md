# 05 · Architecture

Status: Draft for review · Last updated: 2026-12-06 · Depends on: [01](01-epistemics.md)–[04](04-scope.md) · Stack choices: [adr/](adr/) (all Proposed)

## 1. Components and data flow

```mermaid
flowchart TB
    EXT[(External sources)] --> C01[C-01 Collectors]
    C01 --> C02[(C-02 Point-in-time store)]
    C01 --> C03[C-03 Extraction - LLM reads]
    C03 --> C02
    C04[(C-04 Trial registry)] --> C05[C-05 Signal engine]
    C02 --> C05
    C05 --> C06[C-06 Ranking]
    C06 --> C07[C-07 Risk layer]
    C07 --> C08[C-08 Drafting]
    C08 --> C09{C-09 Human approval gate}
    C09 --> C10[(C-10 Recommendation ledger)]
    C10 --> C11[C-11 Evaluation harness]
    C02 --> C11
    C04 --> C11
    C11 --> EV[(Evaluation store)]
    C10 --> C14[C-14 User surface]
    EV --> C14
    C12[(C-12 Run log + model registry)]
    C03 -. logs .-> C12
    C05 -. logs .-> C12
    C08 -. logs .-> C12
    C13[C-13 Monitor] -. audits .-> C02
    C13 -. audits .-> C10
    C13 -. audits .-> EV
    C13 -. audits .-> C12

    classDef gen fill:#eef,stroke:#446
    classDef eval fill:#efe,stroke:#464
    class C03,C05,C06,C07,C08 gen
    class C11,EV eval
```

Blue is generation. Green is evaluation. They share no code. The harness reads the ledger and the point-in-time store, and nothing else (INV-024).

| ID | Component | What it does | Serves invariants | Primitives |
|---|---|---|---|---|
| C-01 | Collectors | Fetch external artefacts. Store raw bytes by content hash with `retrieved_at`. | INV-010, 025 | PRIM-002 |
| C-02 | Point-in-time store | Holds observations with two clocks, the ID maps and universes. Insert-only. Every read takes `as_of`. | INV-010, 011 | PRIM-001, 003, 004, 005 |
| C-03 | Extraction layer | An LLM reads a source document and returns structured fields with source spans. It computes nothing. | INV-020, 023, 025 | PRIM-001, 002, 009 |
| C-04 | Trial registry | Registers hypotheses and the horizon set before any test. Append-only trial count. | INV-012 | PRIM-007 |
| C-05 | Signal engine | Deterministic code turns observations as of a time into signal values. | INV-003, 004, 010, 020 | PRIM-008 |
| C-06 | Ranking | Deterministic code turns signal values into candidates per universe and horizon. | INV-013, 020 | PRIM-005, 008 |
| C-07 | Risk layer | Computes risk measures and checks them against the active risk policy. A breach blocks the draft. | INV-005, 020 | PRIM-017, 018 |
| C-08 | Drafting | Builds claims and evidence links. An LLM may word a claim; numbers are inserted by code from computed fields. | INV-020, 023 | PRIM-011, 016 |
| C-09 | Approval gate | A named human approves or rejects each draft. | INV-022 | PRIM-015 |
| C-10 | Recommendation ledger | Append-only, hash-chained record of drafts, approvals, issues and supersessions. Rejects incomplete records. | INV-013, 021, 022, 023 | PRIM-011, 012, 016, 018 |
| C-11 | Evaluation harness | Separate code. Scores every matured recommendation, net of costs, against its benchmark. Refuses unregistered hypotheses and dates at or before a model's cutoff. | INV-001, 002, 012, 014, 024 | PRIM-006, 013, 014 |
| C-12 | Run log and model registry | Records each run's inputs, versions and raw LLM outputs. Holds model versions with cutoffs. | INV-014, 025 | PRIM-009, 010 |
| C-13 | Monitor | Scheduled audits: leak tests, hash chain, replay sample, completeness, signal decay and kill criteria. | INV-003, 004, 021, 024, 025 | reads all |
| C-14 | User surface | Read-only views built from the ledger and outcomes. | INV-026 | PRIM-012, 013 (read) |

### Path of one recommendation

```mermaid
sequenceDiagram
    participant S as Scheduler
    participant G as Generation (C-05 to C-08)
    participant P as PIT store
    participant H as Approver
    participant L as Ledger
    participant E as Harness
    S->>G: run(as_of, horizon, universe)
    G->>P: read as_of
    P-->>G: observations knowable by as_of
    G->>G: signals, ranking, risk assessment, claims
    G->>L: append Draft
    H->>L: approve or reject
    L-->>L: append Issued (terms frozen)
    Note over L,E: horizon passes
    E->>L: read Issued
    E->>P: read prices as of maturity
    E->>E: score net of costs vs benchmark
    E-->>E: write Outcome
```

## 2. Orchestration

Two kinds of step, kept apart.

### 2.1 Scheduled deterministic pipelines

| ID | Pipeline | When | Output | Idempotency key |
|---|---|---|---|---|
| P-1 | Collect | After each market's close | Source documents | Content hash |
| P-2 | Parse structured data | After P-1 | Observations | Document hash + parser version |
| P-3 | Build universe | Daily | Universe membership as of date | Rule version + `as_of` |
| P-4 | Compute signals | Daily | Signal values | Signal version + `as_of` + snapshot hash |
| P-5 | Rank, risk-check, draft | On each horizon's schedule | Drafts in the ledger | Run inputs hash |
| P-6 | Score outcomes | Daily | Outcomes | Recommendation + evaluation version |
| P-7 | Audit | Daily and monthly | Integrity report | Date |

Same key, same result: a rerun writes nothing new. A late or failed collection is recorded as late; `knowable_at` is the real retrieval time, never the intended one.

### 2.2 LLM steps

| ID | Step | Input | Output | Called from |
|---|---|---|---|---|
| L-1 | Extract | One source document or section | Fields matching a schema, each with a source span | After P-1 |
| L-2 | Word a claim | Computed fields and their evidence | Claim text with placeholders for numbers | P-5 |

There is no agent loop in v0. Each step is a single schema-constrained call, ordered by code.

| Concern | Rule |
|---|---|
| Authority | The model has no tools and no write access. Code validates its output and writes. |
| Untrusted input | Source documents may contain instructions. They are data. Output is accepted only if it fits the schema and its spans exist in the document. |
| Evidence | Code verifies every proposed link: the span exists, the observation exists, and `knowable_at ≤ as_of`. |
| Numbers | The model never emits a figure into an output. Code fills placeholders (INV-020). |
| Retries | Only on transport errors or schema-invalid output. At most two. Every attempt is logged. A valid output is never re-rolled; that would be an unregistered trial (INV-012). |
| Replay | From logged raw outputs. The model is not called again, since its output is not repeatable (INV-025). |
| Cutoff | A model version without a recorded training cutoff cannot be used (INV-014). |
| Cost | A per-run and per-day cap in configuration. Default is zero. Reaching the cap stops the step. |

### 2.3 What gets logged

| Event | Logged |
|---|---|
| Every run | Run ID, pipeline, code version, `as_of`, input snapshot hash, start, end, status |
| Every LLM call | Model version, full prompt and its hash, raw output, token counts, cost, latency, attempt number |
| Every ledger write | Entry, actor, time, previous hash, new hash |
| Every approval | Actor, decision, time, draft hash |
| Every audit | Check, result, sample, discrepancies |

## 3. Two markets

| Aspect | Rule |
|---|---|
| Time | Stored in UTC. Each venue has its own trading calendar. |
| Currency | Per instrument. No conversion; returns are local against a local benchmark. |
| Universe, benchmark, cost model | One set per market. |
| Schedules | Each market's pipelines run after its own close. |

## 4. Security and access control

```mermaid
flowchart LR
    subgraph Generation
        GEN[C-03 to C-08]
    end
    subgraph Records
        PIT[(PIT store)]
        LED[(Ledger)]
        EVS[(Evaluation store)]
    end
    subgraph Evaluation
        HAR[C-11 Harness]
    end
    GEN -- read --> PIT
    GEN -- insert drafts only --> LED
    HAR -- read --> PIT
    HAR -- read --> LED
    HAR -- insert --> EVS
    APP[Approver] -- insert approval --> LED
    UI[C-14 Surface] -- read --> LED
    UI -- read --> EVS
```

Generation has no path to the evaluation store. The harness has no path to generation code.

| Role | May | May not |
|---|---|---|
| Collector | Insert source documents and observations | Update or delete anything |
| Generation | Read the PIT store; insert drafts | Write approvals, issues or outcomes |
| Approver (human) | Insert approve/reject for a draft | Edit a draft; approve their own change to code in the same act |
| Harness | Read ledger and PIT store; insert outcomes | Read or import generation code; write to the ledger |
| Surface | Read ledger and outcomes | Write anything |
| Admin | Manage roles and rules through versioned changes | Update or delete ledger entries. No role can. |

Rules:

- Append-only is enforced by database permissions, not by convention (INV-021).
- The ledger hash chain is checked by C-13, and its head is published outside the database so tampering is evident.
- Secrets live in the environment, never in the repository.
- Only public documents are sent to a model provider. v0 holds no personal data.
- Licensed data is never committed or redistributed (F-020).
- Every access to the ledger is logged.
