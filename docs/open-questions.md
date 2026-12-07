# Open questions and self-review

Last updated: 2026-12-06. Covers docs 01 to 07 and ADR-0001 to 0009, after the AI-central revision (ADR-0008).

## 1. Decisions the owner needs to make

| ID | Decision | Where | State |
|---|---|---|---|
| Q-01 | Confirm "user can choose the horizon" means a registered set, one recommendation per horizon, users filter. | ADR-0001 D3 | Open |
| Q-02 | Confirm the horizon set (proposed: 1, 3, 6, 12 months). | OQ-009 | Open |
| Q-03 | Confirm `buy` as the only direction in v0. | 04 S-02 | Open |
| Q-04 | Confirm Risk as two primitives, and INV-005. | ADR-0001 D2, D4 | Open |
| Q-05 | Confirm the thresholds marked † (audit sample, 95 of 100, 20 readers, 80%, 200 gold items, missed days, 2-day alert disposal). | 03 §4, 06 §1 | Open |
| Q-06 | Accept or reject each stack ADR. 0004 to 0007 were revised; 0009 is new. | ADR-0002 to 0007, 0009 | Open |
| Q-07 | Name the approver, promoter and disposer for the paper phase. | OQ-005 | Open |
| Q-08 | Say who the "buyers" are. It decides whether a trained model can be handed over. | OQ-012 | Open |
| Q-09 | Regulatory posture per market. Blocks any release. | OQ-004 | Open |
| Q-10 | Accept the AI-central ML-Ops design. | ADR-0008 | **Accepted**, all four readings confirmed |
| Q-11 | Set the top-N cap, retraining cadence, calibration tolerance and phase budgets. | OQ-014 | Open |
| Q-12 | Choose cloud provider and region. | OQ-013 | Open |

Other open questions are listed in [01 §5](01-epistemics.md#5-open-questions).

## 2. Unverified claims

Full texts were not read for any source. Search summaries of the source pages were used.

| ID | Claim | Gap | Next step |
|---|---|---|---|
| U-01 | F-008: SEBI research analyst circular of 8 Jan 2025 | Primary page not reached. Circular number conflicts. Later master circulars may supersede it. | Read the current master circular. |
| U-02 | F-009, F-028: SEBI AI/ML guidelines | Press and law-firm commentary only. Final status unknown. | Check sebi.gov.in. |
| U-03 | F-001 to F-004, F-025 (arXiv papers) | Abstracts only. | Read each paper before relying on a number. |
| U-04 | F-005, F-007 | Secondary listings only. | Read the journal versions. |
| U-05 | 01 §1 Historical context | No sources. | Source it or cut it. |
| U-06 | F-011: SEC Marketing Rule | Not checked for later amendments. | Read the current eCFR text. |
| U-07 | F-013: SPIVA | India figure not confirmed. | Read the SPIVA India scorecard. |
| U-08 | F-014, F-015: SEBI registration rules | Exact definitions not read; amended in 2024 and 2026. | Read the consolidated texts. |
| U-09 | F-017: PaRRVA | The "verified-only" date is from press. | Read the circular. |
| U-10 | F-018: finfluencer circulars | Commentary only. | Read both circulars. |
| U-11 | F-020, F-035, F-036: data licence terms | Excerpts only. No full licence was read. BSE and US price sources unread. | BL-003. |
| U-12 | F-022: LLM reference | A cached copy, not the live documentation. No training cutoffs. Pinning of behaviour unknown. | Read the provider's model page at registration. |
| U-13 | Option tables in ADR-0002 to 0004, 0007 and 0009 | Judgement from general knowledge, not sourced. | Owner review; challenge freely. |
| U-14 | F-016: *Lowe v. SEC* | It concerned printed newsletters, not software. | Counsel. |
| U-15 | F-023: ML for stock returns | Abstract only. US data; nothing confirmed for India. | Read the paper; look for Indian evidence. |
| U-16 | F-024: purged cross-validation | A summary page, not the book. | Read the source. |
| U-17 | F-026: US model-risk guidance | Commentary only; dates conflict across sources. It is bank guidance, not binding on us. | Read the issued guidance if we rely on it. |
| U-18 | F-029 to F-031: delisting bias, restated fundamentals, long-horizon evidence | Abstracts and a library page. | Read the papers. |
| U-19 | F-033, F-034: history databases | Library descriptions. Dead-name handling in the Indian database is unverified. | BL-004 admission tests. |
| U-20 | ADR-0006 §3 independent-period table | Our own arithmetic. It ignores the information in the cross-section, so it understates evidence; by how much is not estimated. | A proper power analysis in P2. |
| U-21 | Repeatable training of tree models | Assumed achievable with the right settings; not tested. | Verify at build (ADR-0009). |

## 3. Contradictions and tensions

| ID | Issue | State |
|---|---|---|
| C-01 | INV-020 to INV-027 are invariants by our choice, not by nature. | Kept and labelled as imposed. |
| C-02 | Replay (INV-025) against non-repeatable LLM output. | Resolved: replay from logged outputs. |
| C-03 | Retail readers are a primary user, yet RB-1 forbids any release in v0. | Open. v0 serves buyers and the project only. |
| C-04 | "AI system" against a design that kept AI at the edge. | Resolved by ADR-0008. |
| C-05 | Three human gates, one human (R-11). | Open. The gates are real in code but not yet independent in people. |
| C-06 | "User can choose" the horizon against INV-013. | Resolved by ADR-0001 D3, pending Q-01. |
| C-07 | One commit per document against a single commit 0. | Commit 0 was bundled. Every later document has its own commit. |
| C-08 | The README calls the project market-mind; the remote repository is named hexdef. | Open. Cosmetic. |
| C-09 | A-008 (buyers value a forward record) against R-06 (the record is slow). | Open. |
| C-10 | "AI central" against INV-027 (no model has authority). | Held deliberately. AI does the work; it decides nothing. If the owner wants a model to act without a human, INV-027 and INV-022 must change by ADR. |
| C-11 | History is needed to train, yet history proves nothing (ADR-0006 §1). | Held deliberately. History selects; the forward record proves. |
| C-12 | A human approver shown a model score may simply agree (R-10). | Open. Measured by SC-12; not prevented. |
| C-13 | Budget is "no constraint" yet baselines come later. | Open. Spend is logged from day one so the baseline rests on data (R-15). |
| C-14 | The independent harness and the label builder share one returns library. | Open. Flagged X-04 with a proposed cross-check. |
| C-15 | Kickoff rule "no vendor sign-ups, no data pulls" against a plan that now needs a vendor. | Respected so far. Nothing is signed or pulled until ADR-0006 is accepted and licences are read. |

## 4. Undefined or loose terms

| ID | Term | State |
|---|---|---|
| T-01 | Claim | Resolved: PRIM-016. |
| T-02 | Direction | Proposed `buy` only (Q-03). |
| T-03 | Risk measures and limits | The primitives exist. The first Risk Policy's measures, limits and top-N cap are not defined. |
| T-04 | "Threshold" and "margin" in SC-5 and SC-9; kill criteria | Undefined until OQ-008 is answered. |
| T-05 | Evidence pack | Named in 03 and 04. Its contents are not listed. |
| T-06 | "Market" | The exact venues and share classes in each universe are not named. |
| T-07 | Horizon length | Calendar or trading days, and the maturity rule on a holiday, are not defined. |
| T-08 | Naive baseline | Three are named. Their exact rules are not written. |
| T-09 | Feature set | Families are named (price, fundamental, LLM judgement). No feature is specified. |
| T-10 | Event categories for LLM judgements | "A fixed schema" is required; the schema is not written. |
| T-11 | "Tolerance" for reproducible training and for calibration | Required to be registered in advance; not valued. |
| T-12 | "Conservative" cost for old periods and for missing final returns | Named in ADR-0006; not valued. |

## 5. Untraced items

See [07 §6](07-traceability.md#6-flags-what-does-not-trace-cleanly), flags X-01 to X-10.

## 6. Diagrams

All 22 Mermaid diagrams parse without error under Mermaid 11 (checked 2026-12-06). Their layout was not viewed, and GitHub may run a different version. Check them on GitHub.
