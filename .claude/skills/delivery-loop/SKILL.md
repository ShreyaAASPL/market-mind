---
name: delivery-loop
description: Entry point for the market-mind delivery loop, the gated path from a user's need to running software (intake, backlog, sprint, code, validate, ship, observe). Use this skill at the start of every session, and whenever a request touches storyboard.xlsx, intake records, user stories, epics, sprints, story status, readiness, "what is next" or "where do we stand", or when it is unclear which stage a request belongs to. It routes to the stage skills (dl-intake to dl-observe) and to tool-picker, and it holds the shared rules and the only safe way to read or write the workbook.
---

# Delivery loop

**AI proposes. Rules fixed in advance and named humans dispose.**

The loop is a state machine, not a swarm of agents. A story moves one step at a time. Every step has a guard. Some guards are code. Some are a named person. A session does the work of a step. It never opens a guard.

> Status: the loop is defined in [doc 08](../../../docs/08-delivery-loop.md) and proposed by [ADR-0010](../../../docs/adr/0010-delivery-loop-and-storyboard.md). The owner has not accepted the ADR yet (Q-13; story DL-06). These skills carry out doc 08. Where a skill conflicts with a doc, the doc wins. Stop and say so.

## Start of a session

1. Append the user's prompt to the prompt log in [CLAUDE.md](../../../CLAUDE.md).
2. Read [state.md](../../state.md): where things stand, and what is waiting.
3. Read [memory.md](../../memory.md): what each object is called, where it lives, and what earlier sessions learned.
4. Run the workbook check (below). If its counts differ from state.md, the workbook is right. Correct state.md.
5. Find the stage in the routing table. Open that skill.

The rule files in [`.claude/rules/`](../../rules/) load by themselves when a session touches a matching file. They summarise [doc 09](../../../docs/09-engineering-conventions.md). Read the doc itself before a change of any size.

## Stages

| # | Stage | Skill | Takes | Gives | Needs a person to |
|---|---|---|---|---|---|
| 1 | Intake | [dl-intake](../dl-intake/SKILL.md) | A user's need | An intake record; draft stories | Confirm each story |
| 2 | Backlog | [dl-backlog](../dl-backlog/SKILL.md) | Stories | Epics in order; dependencies; sizes | Rank epics; park or reject |
| 3 | Sprint | [dl-sprint](../dl-sprint/SKILL.md) | Ready stories | A sprint proposal | Approve the sprint |
| 4 | Code | [dl-code](../dl-code/SKILL.md) | A story In sprint | One change on its own branch | Nothing routine |
| 5 | Validate | [dl-validate](../dl-validate/SKILL.md) | A change | Check results; a review | Review, by risk tier |
| 6 | Ship | [dl-ship](../dl-ship/SKILL.md) | A validated change | A release | Approve, by risk tier |
| 7 | Observe | [dl-observe](../dl-observe/SKILL.md) | Running software | Alerts; new intake | Dispose of alerts |

State.md §2.1 says which stages are enabled today. A stage that is not enabled has preconditions that are not met. Its skill lists them. Do not improvise the stage; report what is missing.

## Routing

| The request is about | Go to |
|---|---|
| A user's need, a complaint, feedback, a feature idea; emulating a user; drafting or redrafting a story | dl-intake |
| Epics, order, dependencies, splitting, sizing, parking | dl-backlog |
| What goes in the next sprint; capacity | dl-sprint |
| Writing code or tests for a story | dl-code |
| Checks, review, "is it done" | dl-validate |
| Deploying, releasing, pushing | dl-ship |
| Alerts, failures, monitoring, how the loop itself performs | dl-observe |
| Which tool to use; adding or replacing a tool | [tool-picker](../tool-picker/SKILL.md) |
| A doc or an ADR | [rules/docs.md](../../rules/docs.md), CLAUDE.md and CONTRIBUTING.md. Docs are not stories. Run the docs check after the edit. |
| How code, tests or SQL must be written | [Doc 09](../../../docs/09-engineering-conventions.md). The rule files summarise it. |
| These skills, the rule files, the scripts, or the rules in state.md | High tier. See [rules/harness.md](../../rules/harness.md). Propose; the owner decides. |

## Shared rules

Each rule has a reason. If a rule seems to block good work, the fix is a decision by the owner, not a workaround.

| # | Rule | Why |
|---|---|---|
| 1 | The owner's prompts go to the CLAUDE.md prompt log. They are never intake. | Intake is the voice of the people we build for. Instructions about how to build are not user needs. |
| 2 | Only the owner sets `Confirmed by owner` and `Owner rank`. | They are the human guard on stage 1 and 2. A session that sets them has approved its own work. |
| 3 | Write the workbook only through the helper script. Never save it with openpyxl or pandas. | Excel stores the drop-downs in a form those libraries drop on save. The helper also enforces the state machine. |
| 4 | Never rebuild the workbook. Never commit the workbook file or a copy of it. Its rows reach the repository only through the helper's export, and the export is never edited by hand. | The owner's entries would be lost. The export is the one public copy, so it must be exactly what the workbook holds. |
| 5 | A status moves only along the transitions in state.md. If a guard is not met, stop. | A skipped guard is invisible later. The record must be able to say who let each thing through. |
| 6 | Risk tier comes from what a change touches, not from who asks or how small it looks. When unsure, take the higher tier. | One line in the ledger or a threshold can do more harm than a thousand lines of report code. |
| 7 | The author of a change does not write its acceptance tests, review it or deploy it. | Code and tests written together share the same misreading. |
| 8 | Use only tools that [tools.md](../tool-picker/tools.md) lists as Decided or In use. A new tool starts as a Proposed ADR. | No sign-up, data pull or spend happens before the owner accepts the ADR. |
| 9 | Commit and push only when the owner asks. One commit per document. | Pushing is public. |
| 10 | Cite only IDs that exist. Never invent one. | Traceability is the product. A dangling ID breaks it silently. |
| 11 | Before you stop, make state.md true and add what moved to its transition log. | The next session starts from that file, not from this conversation. |
| 12 | Store nothing personal or confidential in the workbook: no name, employer, contact detail or finances. | The export is public. |
| 13 | After any write to the workbook, run the export. After any change to a doc, a skill, a rule or the export, run the docs check. | A stale export or a dangling ID is a false record. |

### Five different acts

The loop does only the first. The other four are product gates with their own named person (doc 05 §1.4).

| Act | Who | Where it is defined |
|---|---|---|
| Deploy code | The pipeline, after review by tier | dl-ship |
| Promote a model version | Promoter (G-1) | doc 05, C-16 |
| Approve a recommendation | Approver (G-2) | doc 05, C-09 |
| Dispose of an alert | Disposer (G-3) | doc 05, C-17 |
| Change a rule or threshold | Owner (G-4) | doc 05 §1.4 |

Shipping code that contains a new model does not make that model Shadow or Champion. Shipping a rule file does not make the rule active.

### Risk tiers

From [doc 08 §5](../../../docs/08-delivery-loop.md#5-risk-tiers-and-review). They are proposals until the owner accepts ADR-0010. Until then the owner reviews every change.

| Tier | A change is this tier when it touches | Review |
|---|---|---|
| High | A human gate, a rule or threshold, the ledger, evaluation, access control, a licence, a public claim, docs 01 or 02, CI settings, or `.claude/` | Checks pass. An independent session reviews. The owner reads the change itself. No automatic merge. |
| Medium | New behaviour or a schema | Checks pass. An independent session reviews. The owner approves from the review summary. |
| Low | Read-only reports and manual checks. No write path. | Checks pass. The owner sees it in the sprint summary. |

## The workbook

`storyboard.xlsx` in the repository root is the system of record for intake, epics and stories ([doc 08 §8](../../../docs/08-delivery-loop.md#8-the-storyboard)).

| Copy | Where | Committed | Changed by |
|---|---|---|---|
| The workbook | `storyboard.xlsx`, on the owner's machine | Never. Git ignores it. | The helper script; the owner, in Excel |
| The export | [`storyboard/*.csv`](../../../storyboard/README.md) | Yes. It is public. | The helper's `export` action only |

| Sheet | Holds | A session may write |
|---|---|---|
| Guide | How the workbook works | Nothing |
| Intake | One row per user need (`IN-nnn`) | New rows; Disposition; What it became; Basis and notes |
| Epics | Outcomes (`EP-nn`) | Text columns, by `set`. Not `Owner rank`. A new epic is done with the owner. |
| Stories | One row per story (`ST-nnn`, `DL-nn`) | New rows; any column except `Confirmed by owner` and the formulas |
| Board | Counts by epic, phase and status | Nothing. Formulas only. |
| Personas | Who speaks in intake and who stories are for | Nothing, without the owner |
| Lists | Values behind the drop-downs | Nothing, without the owner |

### Helper script

Run from the repository root. Excel must be installed. The script starts its own hidden Excel and leaves the owner's Excel alone.

```
powershell -NoProfile -ExecutionPolicy Bypass -File .claude/skills/delivery-loop/scripts/storyboard.ps1 -Action <read|add|set|check|export> ...
```

| Action | Use | Example arguments |
|---|---|---|
| `check` | Recalculate. Print counts and faults. | `-Action check` |
| `read` | Print rows as JSON. Works while the workbook is open; shows the last saved version. | `-Action read -Sheet Stories -Columns "Story ID,Title,Status,Ready check" -Where "Epic ID=EP-00"` |
| `add` | Append one row to Intake or Stories from a UTF-8 JSON file whose keys are column headers. | `-Action add -Sheet Intake -JsonPath <file>` |
| `set` | Change one cell of one row. | `-Action set -Sheet Stories -Id DL-03 -Column Status -Value Parked` |
| `export` | Write each sheet as a CSV file into `storyboard/`. The workbook is not changed. Works while the workbook is open; exports the last saved version. | `-Action export` |

`set` and `add` do not reach the Guide, Personas or Lists sheets. A change there is made with the owner.

`add` gives the next `IN-nnn`, or the next `DL-nn` when `Epic ID` is `EP-00`. A product story must carry its own `ST-nnn`, which is its backlog number in doc 06. Write the JSON file to a temporary folder, not to the repository.

| Exit code | Meaning | Do |
|---|---|---|
| 0 | Done | Carry on |
| 1 | Refused, with the reason | Read the reason. It names a rule. Do not look for another way in. |
| 2 | The workbook is open in Excel. Nothing changed. | See below |
| 3 | `check` found faults | List them to the owner. Fix only what a session may write. |

### When the workbook is open in Excel

1. Do not write by any other route. Do not close the owner's Excel.
2. Keep reading with `read` and `check` if that helps.
3. Record what you meant to write under "Pending writes" in state.md, exactly enough to replay it.
4. Ask the owner to save and close the workbook. Apply the pending writes first thing when it is free.

## End of a session

- state.md §2 matches the workbook and the repository.
- Every status that moved has a line in the transition log (state.md §3).
- If the workbook changed, the export was run and `storyboard/` shows the change.
- If a doc, a skill, a rule or the export changed, the docs check passes:
  `python .claude/skills/dl-validate/scripts/check_docs.py`
- A durable fact learned today is in memory.md, with its date and source.
- Nothing is committed or pushed unless the owner asked.
