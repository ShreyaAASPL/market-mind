# Open questions and self-review

Last updated: 2026-12-06. Covers docs 01 and 02.

## Blank inputs (block doc 03)

See OQ-001 to OQ-006 in [01-epistemics.md](01-epistemics.md#5-open-questions): market, primary user, horizon, regulatory posture, team and roles, constraints.

## Unverified claims

| ID | Claim | Gap | Next step |
|---|---|---|---|
| U-01 | F-008: SEBI RA circular of 8 Jan 2025 | Primary page on sebi.gov.in not reached. Circular number conflicts across sources (…/2025/004 vs /003). Later master circulars may supersede it. | Read the circular and current master circular at source. |
| U-02 | F-009: status of SEBI AI/ML guidelines | Press reports only; dates across reports are inconsistent. | Check sebi.gov.in for any circular after Nov 2026. |
| U-03 | F-001 to F-004 (arXiv papers) | Abstracts located at source; full text, tables and methods not read. | Read each paper before relying on any number. |
| U-04 | F-005, F-007 | Confirmed through secondary listings only. | Read the journal versions. |
| U-05 | 01 §1 Historical context | Written without sources this session. | Source it or cut it. |
| U-06 | F-011: SEC Marketing Rule | Not checked for amendments after the sources' dates. | Read current eCFR text. |

## Contradictions and tensions

| ID | Issue |
|---|---|
| C-01 | INV-020 to INV-026 are "invariants" by our choice, not by nature. They fit the kickoff's third group but not its strict test ("could be false next year"). Kept, and labelled as imposed. |
| C-02 | INV-025 (replay) and LLM steps: LLM output is not repeatable. Resolved by replaying from logged raw outputs, not by re-calling the model. Confirm in doc 05. |
| C-03 | Kickoff asks for one commit per document; the session prompt asked for a single initial commit. The single commit was used. |

## Undefined or deferred terms

| ID | Term | Status |
|---|---|---|
| T-01 | "Claim" (inside a Recommendation, target of an Evidence Link) | Used in PRIM-011 but not a primitive. Decide: attribute or primitive. |
| T-02 | "Direction" of a Recommendation | Allowed values depend on user and regulator (OQ-002, OQ-004). |
| T-03 | "Risk" | The kickoff requires a risk layer in doc 05; no primitive yet supports it. Likely needs an addition to 02. |
| T-04 | Portfolio, position, order | Deleted from the glossary pending OQ-002. |

## Untraced items

Traceability matrix is doc 07 (not yet written). Known now: PRIM-015 Actor has no lifecycle owner until OQ-005 is answered.
