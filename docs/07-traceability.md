# 07 · Traceability

Status: Draft for review · Last updated: 2026-12-06 · Depends on: [01](01-epistemics.md)–[06](06-project-plan.md)

```mermaid
flowchart LR
    INV[Invariant<br/>doc 01] --> PRIM[Primitive<br/>doc 02]
    PRIM --> C[Component<br/>doc 05]
    C --> BL[Backlog item<br/>doc 06]
    SC[Success criterion<br/>doc 03] --> BL
```

## 1. Invariant → primitives → components → backlog

Primitives come from the "Bound by" column of doc 02. Components come from the component table of doc 05.

| Invariant | Primitives | Components | Backlog |
|---|---|---|---|
| INV-001 Market arithmetic | PRIM-006, 012, 013 | C-11 | BL-021, 022, 023 |
| INV-002 Costs are certain | PRIM-013, 014 | C-11 | BL-021, 022 |
| INV-003 Edge fades as it spreads | PRIM-001, 008 | C-05, C-13 | BL-031, 041 |
| INV-004 Nothing is guaranteed to persist | PRIM-007, 008 | C-05, C-13 | BL-031, 041 |
| INV-005 Full loss is possible | PRIM-017, 018 | C-07 | BL-021, 033 |
| INV-010 Point-in-time | PRIM-001, 002, 008, 010 | C-01, C-02, C-05 | BL-011, 014, 016 |
| INV-011 No selection on outcome | PRIM-003, 004, 005 | C-02 | BL-012, 015 |
| INV-012 Every trial counts | PRIM-007 | C-04, C-11 | BL-024 |
| INV-013 Terms fixed in advance | PRIM-005, 006, 012, 014 | C-06, C-10 | BL-020, 032 |
| INV-014 No evaluation inside training data | PRIM-009, 013 | C-11, C-12 | BL-017, 025 |
| INV-020 Models read; code computes | PRIM-008, 009, 016, 018 | C-03, C-05, C-06, C-07, C-08 | BL-030, 033, 034 |
| INV-021 Immutable record | PRIM-012 | C-10, C-13 | BL-020, 041 |
| INV-022 Accountable human | PRIM-012, 015 | C-09, C-10 | BL-020, 035 |
| INV-023 Every claim traces | PRIM-001, 011, 016 | C-03, C-08, C-10 | BL-030, 034 |
| INV-024 Independent, complete scoring | PRIM-013 | C-11, C-13 | BL-022, 027 |
| INV-025 Replay | PRIM-002, 009, 010 | C-01, C-03, C-12, C-13 | BL-013, 017, 026 |
| INV-026 Claim only what the ledger supports | PRIM-012, 013 | C-14 | BL-042, 053 |

Every invariant reaches at least one primitive, component and backlog item.

## 2. Primitive coverage

| Primitive | Components | | Primitive | Components |
|---|---|---|---|---|
| PRIM-001 Observation | C-02, C-03 | | PRIM-010 Run | C-12 |
| PRIM-002 Source Document | C-01, C-03 | | PRIM-011 Evidence Link | C-08, C-10 |
| PRIM-003 Issuer | C-02 | | PRIM-012 Recommendation | C-10, C-14 |
| PRIM-004 Instrument | C-02 | | PRIM-013 Outcome | C-11, C-14 |
| PRIM-005 Universe | C-02, C-06 | | PRIM-014 Cost Model | C-11 |
| PRIM-006 Benchmark | C-11 | | PRIM-015 Actor | C-09 |
| PRIM-007 Hypothesis | C-04 | | PRIM-016 Claim | C-08, C-10 |
| PRIM-008 Signal | C-05, C-06 | | PRIM-017 Risk Policy | C-07 |
| PRIM-009 Model Version | C-03, C-12 | | PRIM-018 Risk Assessment | C-07, C-10 |

Every primitive has a component.

## 3. Component → backlog

| Component | Backlog | | Component | Backlog |
|---|---|---|---|---|
| C-01 Collectors | BL-013, 014 | | C-08 Drafting | BL-034 |
| C-02 PIT store | BL-011, 012, 015, 016 | | C-09 Approval gate | BL-035 |
| C-03 Extraction | BL-030 | | C-10 Ledger | BL-020 |
| C-04 Trial registry | BL-024 | | C-11 Harness | BL-021, 022, 023, 025 |
| C-05 Signal engine | BL-031 | | C-12 Run log, model registry | BL-017 |
| C-06 Ranking | BL-032 | | C-13 Monitor | BL-026, 027, 041 |
| C-07 Risk layer | BL-021, 033 | | C-14 User surface | BL-042, 050, 051, 053 |

Every component has a backlog item.

## 4. Success criterion → backlog

| Criterion | Backlog |
|---|---|
| SC-1 Point-in-time integrity | BL-016, 026 |
| SC-2 Complete record | BL-027 |
| SC-3 Traceable claims | BL-034 (automated part) |
| SC-4 No model arithmetic | BL-034 |
| SC-5 Honest edge test | BL-023, 040, 042 |
| SC-6 Human and risk gate | BL-020, 033, 035 |
| SC-7 Reader understanding | BL-052 |
| SC-8 Extraction earns its place | BL-030 |

## 5. Flags: what does not trace cleanly

| ID | Item | Problem | Proposed fix |
|---|---|---|---|
| X-01 | SC-3 human audit of 100 links per quarter | No backlog item runs it. | Add a recurring audit task in P4. |
| X-02 | PRIM-015 Actor | Has a component but no person to fill it (OQ-005). | Owner names the paper-phase approver. |
| X-03 | INV-026 | Enforced by a manual checklist (BL-053), not by code. The weakest enforcement in the set. | Generate public text from ledger queries where possible. |
| X-04 | BL-001, 002, 003, 010, 054 | Process items. They trace to no invariant. | Accepted; they enable the rest. |
| X-05 | BL-040 Scheduled operation | Traces to SC-5 only, not to a component. | Accepted; it is operation, not a part. |
| X-06 | Boundary rules RB-1 to RB-5 (doc 04) | Only RB-4 has a backlog item (BL-053). RB-1 to RB-3 and RB-5 are not tested anywhere. | Add checks: no outbound release path in v0; no profile fields in any schema; disclosure text present on every surface. |
| X-07 | Horizon set | Held in the trial registry (doc 02 §5) but is not a primitive. | Decide in review: keep as a registry attribute or promote. |
| X-08 | A-001 to A-008 | Only A-003 has a test (SC-8, BL-030). The others have refutation conditions but no task that looks for them. | Add a review of assumptions to each phase exit. |
