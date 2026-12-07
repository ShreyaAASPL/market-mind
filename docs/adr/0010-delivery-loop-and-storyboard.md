# ADR-0010 · Delivery: a gated loop, the storyboard as tracker, and a session harness

Status: **Proposed** · Date: 2026-12-07 · Each decision below says whether the owner has already decided it. The owner's words are in the prompt log of [CLAUDE.md](../../CLAUDE.md), prompts 7 to 14.

## Context

The docs say what to build. They do not say how work moves from a user's need to running software, or where that work is tracked.

- The owner wants one path from user story to production with the fewest routine human inputs (prompt 7).
- One person holds every role, and AI coding sessions do the work (OQ-005, R-11). Doc 06 §4 asks for a test, traces and a second reviewer for every item.
- The tracker is undecided. OQ-006 leaves the PM tool to an ADR, and doc 06 §5 proposed GitHub Issues.
- INV-027 gives a model no authority over the product. Nothing yet says the same for a session that writes the code.
- **Finding F-026:** independent validation and effective challenge are the core of model-risk practice. We use it as a design reference for code as well.

## Options considered

| Decision | Options | Chosen because |
|---|---|---|
| How work is controlled | (a) Ad hoc sessions. (b) An unattended chain of sessions from story to production. (c) A state machine with a guard on every step, some held by code and some by a named person. | (c). Option (a) leaves no record of who let what through. Option (b) gives a session authority, which is the failure INV-027 exists to prevent. |
| Where work is tracked | (a) GitHub Issues. (b) A hosted project tool. (c) An Excel workbook, exported as text into the repository. | (c), by the owner. No vendor, works offline, and owner-only fields stay on the owner's machine. The export gives history and review. |
| Where rules for sessions live | (a) CLAUDE.md alone. (b) CLAUDE.md for standing rules, plus one skill per stage, path rules, a state file and a memory file. | (b), by the owner. One file cannot carry seven stages without being skimmed. |

These are judgements, not sourced findings.

## Decision

| ID | Decision | State |
|---|---|---|
| D1 | Delivery is a loop of seven stages: intake, backlog, sprint, code, validate, ship, observe. A story moves one step at a time and every step has a guard. [Doc 08](../08-delivery-loop.md) defines them. | Proposed |
| D2 | A session proposes and does the work. It never opens a guard. The owner confirms each story, ranks epics, approves each sprint and reviews by risk tier. | Proposed |
| D3 | A change has a risk tier, set by what it touches. **High:** a human gate, a rule or threshold, the ledger, evaluation, access control, a licence, a public claim, docs 01 or 02, CI settings, or `.claude/`. **Medium:** new behaviour or a schema. **Low:** read-only reports and manual checks. Review follows the tier (doc 08 §5). | Proposed |
| D4 | The author of a change does not write its acceptance tests, review it or deploy it. | Proposed |
| D5 | The storyboard workbook is the system of record for intake, epics and stories. Doc 06 §2 stays the public definition of each product backlog item. One story mirrors one item. | Decided by the owner (prompt 8) |
| D6 | The workbook file is not committed. Its rows are exported as CSV into `storyboard/` and committed. | Decided by the owner (prompt 14). It replaces "keep it internal" from prompt 8. |
| D7 | Intake holds what users say. An emulated record is marked as emulated and names its basis in the docs. The owner's instructions to a session are not intake. | Decided by the owner (prompts 10 and 13) |
| D8 | The session harness lives in `.claude/`: one skill per stage, a tool picker, path rules, a state file and a memory file. CLAUDE.md holds the standing rules and the prompt log. | Decided by the owner (prompts 9 and 14) |
| D9 | The loop moves code. It does not promote a model, approve a recommendation, dispose of an alert or change a rule. Gates G-1 to G-4 are unchanged. | Proposed |
| D10 | Delivery terms (intake record, persona, epic, story, sprint, change, release) are defined in doc 08. They are not primitives and never appear in a product record. Doc 02 is unchanged. | Proposed |
| D11 | Engineering conventions live in [doc 09](../09-engineering-conventions.md). They bind code once the stack ADR each one relies on is accepted. | Proposed |

## Consequences

- **On acceptance:** doc 01 records the PM tool as answered under OQ-006. That is the only change to 01 or 02. Docs 06, 08 and 09 drop "proposed" for these parts.
- **The export is public.** Nothing personal or confidential belongs in the workbook. A real user's words are published when exported, so no name, employer, contact detail or finances are stored, and nothing said in confidence is logged.
- **One machine holds the working copy.** The export is its only other copy. It is refreshed after every write.
- **Writing needs Excel on Windows.** A contributor without it can read the export and cannot write the workbook. The CSV export is the way out if the tool is replaced.
- **GitHub Issues become a channel into intake.** They are not the tracker.
- **Some guards are held by text, not code.** Until CI exists (BL-101), the moves into and out of coding and review are enforced only by the skills.
- **Independence is weaker than it looks.** A separate session is not a second person (R-11). The owner's review of High-tier changes is the only human check.

## What does not change

The invariants. The ontology. The four gates. Docs govern code. 01 and 02 change only through an accepted ADR.
