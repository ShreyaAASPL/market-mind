# Open questions and self-review

Last updated: 2026-12-06. Covers docs 01 to 07 and ADR-0001 to 0007.

## 1. Decisions the owner needs to make

| ID | Decision | Where |
|---|---|---|
| Q-01 | Confirm our reading of "user can choose the horizon": a registered set, one recommendation per horizon, users filter. | ADR-0001 D3 |
| Q-02 | Confirm the horizon set (proposed: 1, 3, 6, 12 months). | OQ-009 |
| Q-03 | Confirm `buy` as the only direction in v0. | 04 S-02 |
| Q-04 | Confirm Risk as two primitives (policy and assessment), and the new INV-005. | ADR-0001 D2, D4 |
| Q-05 | Confirm the thresholds marked † (audit sample, 95 of 100, 20 readers, 80%, 200 fields, missed days). | 03 §4, 06 §1 |
| Q-06 | Accept or reject each stack ADR. | ADR-0002 to 0007 |
| Q-07 | Name the approver for the paper phase. | OQ-005 |
| Q-08 | Say who the "buyers" are. | OQ-012 |
| Q-09 | Regulatory posture per market. Blocks any release. | OQ-004 |
| Q-10 | Accept or reject the AI-central ML-Ops design, and confirm its four readings. If accepted, docs 01 to 07 and ADR-0004 to 0007 are revised. Until then they describe the earlier, AI-at-the-edge design. | ADR-0008 |

Other open questions are listed in [01 §5](01-epistemics.md#5-open-questions).

## 2. Unverified claims

Full texts were not read for any source. Search summaries of the source pages were used.

| ID | Claim | Gap | Next step |
|---|---|---|---|
| U-01 | F-008: SEBI research analyst circular of 8 Jan 2025 | Primary page not reached. Circular number conflicts (…/2025/004 vs /003). Later master circulars may supersede it. | Read the current master circular at source. |
| U-02 | F-009: status of SEBI AI/ML guidelines | Press reports only; their dates conflict. | Check sebi.gov.in for a circular after Nov 2026. |
| U-03 | F-001 to F-004 (arXiv papers) | Abstracts only. | Read each paper before relying on a number. |
| U-04 | F-005, F-007 | Secondary listings only. | Read the journal versions. |
| U-05 | 01 §1 Historical context | No sources. | Source it or cut it. |
| U-06 | F-011: SEC Marketing Rule | Not checked for later amendments. | Read the current eCFR text. |
| U-07 | F-013: SPIVA | US figure located. India figure not confirmed. | Read the SPIVA India scorecard. |
| U-08 | F-014, F-015: SEBI registration rules | Exact definitions not read. The consolidated regulations carry 2024 and 2026 amendments. | Read the current consolidated texts. |
| U-09 | F-017: PaRRVA | Circular located. The "verified-only after transition" date is from press. | Read the circular. |
| U-10 | F-018: finfluencer circulars | Commentary only. | Read both circulars. |
| U-11 | F-020: NSE data terms | Excerpts only. BSE and every US price source unread. | BL-003. |
| U-12 | F-022: model reference | A cached copy, not the live documentation. No training cutoffs. Pinning of behaviour unknown. | Read the provider's model page at registration. |
| U-13 | Option tables in ADR-0002 to 0004 and 0007 | Judgement from general knowledge, not sourced. | Owner review; challenge freely. |
| U-14 | F-016: *Lowe v. SEC* | Opinion located; pinpoint citations not checked. It concerned printed newsletters, not software. | Counsel. |

## 3. Contradictions and tensions

| ID | Issue | State |
|---|---|---|
| C-01 | INV-020 to INV-026 are invariants by our choice, not by nature. They fail the kickoff's strict test. | Kept and labelled as imposed. |
| C-02 | Replay (INV-025) against non-repeatable LLM output. | Resolved: replay from logged outputs (05 §2.2). |
| C-03 | Retail readers are a primary user, yet RB-1 forbids any release in v0. | Open. Retail users cannot be served until OQ-004 is decided. v0 serves buyers and the project only. |
| C-04 | "AI stock recommendation system" against ADR-0005, which lets the first signal family run with no LLM. | Open. Chosen to prove the harness at zero cost. The owner may prefer LLM extraction first. |
| C-05 | INV-022 wants an accountable human separate from the machine. With one person, the approver is also the builder (R-11). | Open. Stated in the evidence pack. |
| C-06 | "User can choose" the horizon against INV-013. | Resolved by ADR-0001 D3, pending Q-01. |
| C-07 | Kickoff asks for one commit per document. The first prompt asked for a single commit 0. | Commit 0 was bundled. Every later document has its own commit. |
| C-08 | The README calls the project market-mind; the remote repository is named hexdef. | Open. Cosmetic. |
| C-09 | A-008 (buyers value a forward record) against R-06 (the record is slow). | Open. If buyers will not wait, the plan needs a faster proof or a different pitch. |

## 4. Undefined or loose terms

| ID | Term | State |
|---|---|---|
| T-01 | Claim | Resolved: PRIM-016. |
| T-02 | Direction | Proposed `buy` only (Q-03). |
| T-03 | Risk measures and limits | The primitives exist. The actual measures and limits in the first Risk Policy are not defined. |
| T-04 | "Threshold" in SC-5 | Undefined until OQ-008 is answered. |
| T-05 | Evidence pack | Named in 03 and 04. Its contents are not listed. |
| T-06 | "Market" | India and US are named. The exact venues and share classes in each universe are not. |
| T-07 | Horizon length | Months are proposed. Calendar or trading days, and the maturity rule on a holiday, are not defined. |
| T-08 | Naive baseline | Three are named in BL-023. Their exact rules are not written. |

## 5. Untraced items

See [07 §5](07-traceability.md#5-flags-what-does-not-trace-cleanly), flags X-01 to X-08.

## 6. Diagrams

The Mermaid diagrams were written by hand and not rendered locally. Check them on GitHub.
