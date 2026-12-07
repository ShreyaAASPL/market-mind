# ADR-0001 · Review outcomes for 01 and 02

Status: **Accepted** (owner review, 2026-12-06). D3 to D5 are our reading of the owner's answers; they are listed for confirmation in [open-questions.md](../open-questions.md).

## Context

The owner reviewed docs 01 and 02 and answered the blank inputs. Docs 01 and 02 change only through an ADR.

| Input | Owner's answer |
|---|---|
| Market | India and US |
| Primary user | Retail investors, and advisers/analysts |
| Horizon | Variable; the user can choose |
| Regulatory posture | Undecided |
| Team and roles | Idea stage; to be submitted to buyers later |
| Constraints | No budget now; decided later |
| Cost Model and Actor as primitives | Yes, for now |
| Claim and Risk as primitives | Yes |

## Options considered

| Decision | Options | Chosen because |
|---|---|---|
| Shape of Risk | (a) attributes on Recommendation; (b) one primitive; (c) a rule plus a record | (c). It matches Cost Model (rule) and Outcome (record). The rule can be versioned and fixed in advance. |
| "User can choose" the horizon | (a) free-form per user; (b) one fixed horizon; (c) a registered set | (c). Free-form breaks INV-013, inflates trials (INV-012), and makes output per-user, which is personalisation. |
| Basis for a risk layer | (a) derive from existing invariants; (b) add an invariant | (b). Nothing in 01 supported it. |

## Decision

| ID | Decision |
|---|---|
| D1 | Cost Model (PRIM-014) and Actor (PRIM-015) are confirmed. |
| D2 | Add Claim (PRIM-016), Risk Policy (PRIM-017) and Risk Assessment (PRIM-018). An Evidence Link now joins a Claim to an Observation. |
| D3 | Horizons come from a set registered in advance. One recommendation per instrument and horizon. A user "chooses" by filtering, not by requesting a custom output. Each signal–horizon–market combination is its own trial. INV-012 and INV-013 design consequences are amended to say so. |
| D4 | Add INV-005: a shareholder can lose the full amount invested. |
| D5 | Two markets: Instrument gains a currency; all times are stored in UTC; universes and benchmarks are per market. |
| D6 | 01 records the answers (OQ-001 to OQ-006), adds assumptions A-006 to A-008, and adds findings F-012 to F-021. |

## Consequences

- 17 invariants and 18 primitives.
- Horizons × markets multiply the trial count, so evidence thresholds rise (INV-012).
- No per-user recommendations. The system stays non-personalised, which doc 04 relies on.
- The risk layer required in doc 05 now has a basis.
- Docs 03 to 07 may rely on these changes.
