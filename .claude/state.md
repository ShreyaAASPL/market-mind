# State

Last updated: 2026-12-07 · after prompt #14

This file says **where things stand**. [memory.md](memory.md) says what things are and where they live. The rules for moving between states are in §1. The current state is in §2. What moved, and when, is in §3.

The workbook is the record for stories and intake. This file is the record for everything else in the delivery loop. If this file and the workbook disagree, the workbook is right; correct this file.

The story state machine in §1.1 is the working copy of [doc 08 §4](../docs/08-delivery-loop.md#4-life-of-a-story). If the two disagree, the doc is right.

## 1. State machines

### 1.1 Story

```mermaid
stateDiagram-v2
    state "In sprint" as InSprint
    state "In progress" as InProgress
    state "In review" as InReview
    [*] --> Draft: T1 drafted from intake
    state Draft {
        state "Not ready" as NotReady
        [*] --> NotReady
        NotReady --> Ready: T2 owner confirms
        Ready --> NotReady: T3 redrafted
    }
    Draft --> InSprint: T4 owner approves the sprint
    InSprint --> InProgress: T5 work starts
    InProgress --> InReview: T6 change complete
    InReview --> Done: T7 checks and review pass
    InReview --> InProgress: T8 a check or review fails
    InProgress --> InSprint: T9 work stops
    InSprint --> Draft: T10 dropped from the sprint
    Draft --> Parked: T11
    InSprint --> Parked: T11
    InProgress --> Parked: T11
    Parked --> Draft: T12
    Draft --> Rejected: T13
    Done --> [*]
    Rejected --> [*]
```

Ready is not a status. It is a condition on a Draft story, computed by the `Ready check` column.

| # | From → To | Guard | Who may make it | Enforced by |
|---|---|---|---|---|
| T1 | – → Draft | Cites an intake record that exists. Required fields filled. | A session (dl-intake) | Helper script |
| T2 | Not ready → Ready | Epic, title, persona, need, reason, acceptance criteria, risk tier and source intake are filled, and `Confirmed by owner` = Yes | **The owner** | Formula. The helper refuses to set the confirmation. |
| T3 | Ready → Not ready | The contract was redrafted. The confirmation is cleared. | A session, with `-Reconfirm` | Helper script |
| T4 | Draft → In sprint | Ready, and in a sprint **the owner approved** | A session, after the approval | Helper checks Ready. The approval is recorded in §2.3. |
| T5 | In sprint → In progress | The preconditions of dl-code hold | A coding session | Skill |
| T6 | In progress → In review | The change is complete on its own branch | The coding session | Skill |
| T7 | In review → Done | Every check passes. Review by risk tier is done. | A validating session; **the owner** for Medium and High | Skill. CI, once it exists. |
| T8 | In review → In progress | A check or the review failed | A validating session | Skill |
| T9 | In progress → In sprint | Work stopped. Reason in `Notes`. | A session | Helper allows it |
| T10 | In sprint → Draft | Dropped from the sprint | **The owner** decides; a session records | Helper allows it |
| T11 | Draft, In sprint or In progress → Parked | Kept, but not now | **The owner** decides; a session records | Helper allows it |
| T12 | Parked → Draft | Taken up again | **The owner** decides; a session records | Helper allows it |
| T13 | Draft → Rejected | Will not be done. Reason in `Notes`. | **The owner** decides; a session records | Helper allows it |

- `Done` and `Rejected` are final. A changed need is a new intake record and a new story.
- A story's contract (epic, title, persona, need, reason, acceptance criteria, risk tier) is fixed once it leaves Draft.
- Any move not listed is refused by the helper script.
- "Skill" in the last column means no code enforces the guard yet. That is a known weakness until CI exists.

### 1.2 Component

A component's state is derived from its stories. It is never set by choice.

```mermaid
stateDiagram-v2
    state "In build" as InBuild
    [*] --> Planned: in doc 05, with a building story
    Planned --> InBuild: first building story is In progress
    InBuild --> Built: every building story is Done
    Built --> Verified: its phase gate is met (doc 06 §1)
    Verified --> Operating: runs on schedule in forward paper operation
    Operating --> Retired: removed by an ADR
```

Later work on a built component shows in the story's status. The component does not move back.

### 1.3 Other objects

| Object | States | Kept in | Who moves it |
|---|---|---|---|
| Intake record | New → Converted, No story, Duplicate, Parked or Rejected | Workbook, Disposition | A session triages. The owner decides Parked. Rejected cites a rule. |
| Epic | Open → Done, when every story is Done or Rejected | Workbook, by formula | Derived |
| Sprint | Proposed → Approved → Running → Closed | §2.3 | A session proposes. **The owner** approves. |
| Change | Branch → Pull request → Checked → Reviewed → Merged or Closed | git and GitHub | By risk tier (dl-validate) |
| ADR | Proposed → Accepted, Rejected or Superseded | The ADR's status line | **The owner** |
| Tool pick | Open → Proposed → Decided | tools.md | **The owner**, through an ADR |
| Loop stage | Not enabled → Enabled | §2.1 | Enabled when its preconditions hold and **the owner** says start |
| Recommendation, Model Version, Alert | Doc 02 §3 | The product's own records | The Approver, Promoter and Disposer (G-2, G-1, G-3). Never the delivery loop. |

## 2. Current state

### 2.1 Loop stages

| # | Stage | State | Why, or what is missing |
|---|---|---|---|
| 1 | Intake | **Enabled** | Started by the owner (prompt #8). Intake holds user voices only (prompt #13). No story is confirmed yet. One record waits for the owner (`IN-010`). |
| 2 | Backlog | Not enabled | Its preconditions hold, but the owner has started stage 1 only. Epics and dependencies were drafted with the storyboard. `Owner rank` and `Size` are empty. |
| 3 | Sprint | Not enabled | No story is Ready. ADR-0010 is Proposed (Q-13; DL-06). Epic order is undecided (DL-07). |
| 4 | Code | Not enabled | Documentation phase. The stack ADRs are Proposed (Q-06). Tools are not named (Q-14). No repository skeleton or CI (ST-101). |
| 5 | Validate | Not enabled | No CI. One check is built and runs by hand: the docs check. |
| 6 | Ship | Not enabled | Hosting is Proposed; provider and region are open (Q-12). No deployment pipeline (DL-11). |
| 7 | Observe | Not enabled | Nothing runs. Loop measures can start with the first sprint. |

### 2.2 Workbook

From `storyboard.ps1 -Action check` on 2026-12-07, after the wording fixes of prompt #14. The export in `storyboard/` was written from this state on the same day.

| | Count | Detail |
|---|---|---|
| Stories | 70 | 58 product (`ST-001` to `ST-505`), 12 delivery loop (`DL-01` to `DL-12`) |
| By status | Draft 70 | |
| Confirmed by the owner | 0 | |
| Ready | 0 | |
| Intake records | 32 | Converted 28, Rejected 3, New 1. All emulated. None is a prompt from the owner. |
| Epics | 11 | `EP-00` to `EP-10`. No owner rank. |
| Faults | None | |

Who speaks in intake: Retail reader 10, Analyst or adviser 9, Promoter 1, Disposer 1, Buyer 9, Auditor 2.

Waiting for the owner in intake: `IN-010` (a reader asks to be told when to sell) is `New`. Proposed: Parked, because sell and avoid come after v0 (04 §4; Q-03). Parking is the owner's decision.

Every story cites a user voice. The delivery-loop stories cite `IN-019`, `IN-028`, `IN-030` and `IN-032`: a user who wants a request recorded as said, a buyer reading the documents, a buyer asking how a change gets made, and an auditor tracing a fault to a change.

### 2.3 Sprints

None. No sprint has been proposed.

| Sprint | Dates | Goal | Stories | Approved by, on | State |
|---|---|---|---|---|---|
| – | – | – | – | – | – |

### 2.4 Decisions

| ADR | Subject | Status |
|---|---|---|
| 0001 | Review outcomes for docs 01 and 02 | Accepted |
| 0002 | Language: Python | Proposed |
| 0003 | Storage: PostgreSQL | Proposed |
| 0004 | Orchestration | Proposed |
| 0005 | Model provider | Proposed |
| 0006 | Data sources | Proposed |
| 0007 | Hosting | Proposed |
| 0008 | AI at the centre, with human gates | Accepted |
| 0009 | ML tooling | Proposed |
| 0010 | Delivery loop, storyboard as tracker, session harness | Proposed |
| 0011 | Pull request review and merge protection for `main` | Proposed |

Docs 08 (delivery loop) and 09 (engineering conventions) are Proposed under ADR-0010.

Owner decisions that hold a stage shut:

| Decision | Holds |
|---|---|
| Q-06 Accept or reject each stack ADR | Stage 4 |
| Q-07 Name the approver, promoter and disposer | High-tier stories that pass a product gate |
| Q-11 Caps and phase budgets | Any spend |
| Q-12 Cloud provider and region | Stage 6 |
| Q-13 Accept or reject ADR-0010 (stories DL-05, DL-06) | Stage 3 and later. Until then risk tiers are proposals and the owner reviews every change. |
| Q-14 Name the test runner, linter, formatter, type checker, import checker and secret scan | Stage 4 (ST-101) |
| Q-15 May a real user's words be published | The first commit that would carry them |
| Q-16 Accept or reject ADR-0011; machine account for sessions | Enabling the ruleset and Copilot review. Pushing `.github/` starts the `checks` workflow. |

### 2.5 Components

All eighteen are **Planned**. No building story has started.

| Component | State | Built by |
|---|---|---|
| C-01 Collectors | Planned | ST-107, ST-108, ST-109 |
| C-02 Point-in-time store | Planned | ST-102, ST-103, ST-104, ST-110 |
| C-03 AI ingestion | Planned | ST-111, ST-112, ST-113, ST-114 |
| C-04 Trial registry | Planned | ST-206 |
| C-05 Feature and label builder | Planned | ST-301, ST-302 |
| C-06 Scoring and ranking | Planned | ST-306 |
| C-07 Risk layer | Planned | ST-202, ST-307 |
| C-08 Drafting | Planned | ST-308 |
| C-09 Approval gate | Planned | ST-310 |
| C-10 Recommendation ledger | Planned | ST-201 |
| C-11 Evaluation harness | Planned | ST-203, ST-204, ST-205, ST-207, ST-208 |
| C-12 Run log and model registry | Planned | ST-105 |
| C-13 Monitor | Planned | ST-116, ST-209, ST-210, ST-403, ST-404, ST-405, ST-406 |
| C-14 User surface | Planned | ST-409, ST-502, ST-503, ST-505 |
| C-15 Training pipeline | Planned | ST-303, ST-304, ST-305, ST-407 |
| C-16 Promotion gate | Planned | ST-309 |
| C-17 Alert queue | Planned | ST-115 |
| C-18 Data admission | Planned | ST-106 |

The component-to-story map is doc 07 §3, with `BL` read as `ST`.

### 2.6 Human gates

| Gate | Role | Named person |
|---|---|---|
| G-1 Promote a model | Promoter | Not named (Q-07) |
| G-2 Approve a recommendation | Approver | Not named (Q-07) |
| G-3 Dispose of an alert | Disposer | Not named (Q-07) |
| G-4 Change a rule | Owner | The project owner |
| Confirm a story; approve a sprint | Owner | The project owner |

One person holds every role today (risk R-11, flag X-01).

### 2.7 Pending writes

Writes that could not be made because the workbook was open in Excel. Apply them first, in order, when it is closed. Remove a row once it is applied.

The workbook is not on the machine used on 2026-12-08, so this waits for the machine that holds it.

| # | Since | What | How |
|---|---|---|---|
| 1 | 2026-12-08 | Draft story for ADR-0011 under `EP-00`: "As the owner, I want every change to `main` to pass required checks, a Copilot review and my approval, so that nothing merges unread." Acceptance: a direct push to `main` is refused; a pull request with a failing `docs-check` cannot merge; a Copilot review is requested on open and on each push; Copilot's review does not count as an approval. Risk tier High. Depends on DL-10. Source intake: IN-030, IN-032. | `-Action add -Sheet Stories`, `Epic ID` = `EP-00` (gets the next `DL-nn`); then `-Action export` |

`.claude/pending/` still holds a superseded spec from before prompt #13. It is git-ignored and safe to delete. Its script refuses to run on the migrated workbook. Do not replay it. A session was refused permission to delete the folder; the owner can remove it.

### 2.8 Repository

| | |
|---|---|
| Remote | `bc0de0/market-mind` on GitHub, public. Renamed from `hexdef` on 2026-12-06 (prompt #12). |
| Open point | The prompt said to keep it in the `hexdef` organisation. It is on a personal account and was never in that organisation. A transfer is the owner's call and has not been made (Q-17). |
| Protection of `main` | None today. Proposed in ADR-0011; files drafted in `.github/` on 2026-12-08, not committed. |
| Committed and pushed | Everything through prompt #14, on 2026-12-07, at the owner's request: docs 08 and 09, ADR-0010, the harness in `.claude/`, and the storyboard export. |
| Never committed | `storyboard.xlsx`, `.env`, `.claude/pending/`, `data/` |
| Licence | MIT |

### 2.9 Known gaps

| # | Gap | Covered by |
|---|---|---|
| 1 | ADR-0010 is Proposed. The loop, the risk tiers, the tracker and doc 09 rest on it. OQ-006 in doc 01 stays open until it is accepted. | Q-13; DL-05, DL-06 |
| 2 | Review-slot weights and the branch naming rule are proposals with no measurements behind them | Q-13; T-14 |
| 3 | Guards T5 to T8 are held by skills, not by code | ST-101, DL-09, DL-10 |
| 4 | No rule of doc 09 has an automated check except E-93 and E-97 (the docs check). The tools are not named. | Q-14; ST-101; flag X-12 |
| 5 | The Mermaid parse runs from a temporary script. It is not in the repository. | tools.md §4 |
| 6 | Every intake record is emulated. No real user has been asked. The owner will pass on real users' words as they arrive (prompt #13). | OQ-012; ST-504; U-22 |
| 7 | The prompt log and the storyboard export are public. A real user's words would be published by either. | Q-15. Proposed: the log entry points to the intake ID in place of the quoted words, and the owner approves each record before it is exported. |
| 8 | The helper accepts an intake record whose `From` is Owner or Operator, if it names a basis. The docs check now reports such a record after the fact. | A proposed guard in `storyboard.ps1`. High tier; the owner decides. |
| 9 | One person holds every role. Independent review means a separate session, not a second person. | R-11; C-05 |
| 10 | The export needs Windows and Excel, and one machine holds the working copy. | ADR-0010, Consequences |

### 2.10 Harness

What a session loads, and from where. A change to any of it is High tier ([rules/harness.md](rules/harness.md)).

| Part | Files |
|---|---|
| Standing rules and prompt log | `CLAUDE.md` |
| State and memory | `.claude/state.md`, `.claude/memory.md` |
| Skills (9) | `delivery-loop`, `dl-intake`, `dl-backlog`, `dl-sprint`, `dl-code`, `dl-validate`, `dl-ship`, `dl-observe`, `tool-picker` |
| Rules by path (7) | `docs`, `python`, `data`, `tests`, `storyboard`, `harness`, and `git` (always loaded) |
| Scripts (2) | `skills/delivery-loop/scripts/storyboard.ps1`; `skills/dl-validate/scripts/check_docs.py` |
| Tool registry | `skills/tool-picker/tools.md` |

Last run of the docs check: 2026-12-07, no findings. Last parse of the Mermaid blocks: 2026-12-07, 35 diagrams, none failed.

## 3. Transition log

Append only. Newest last. One line per move, with who made it and the evidence.

| Date | Object | From → To | By | Evidence |
|---|---|---|---|---|
| 2026-12-06 | Loop stage 1, Intake | Not enabled → Enabled | Owner, prompt #8 | CLAUDE.md prompt log |
| 2026-12-06 | Stories `ST-001` to `ST-505` (58) and `DL-01` to `DL-12` | – → Draft (T1) | Session | `check`: 70 stories, no faults |
| 2026-12-06 | Remote repository | Named `hexdef` → named `market-mind` | Session, at the owner's request (prompt #12) | `gh repo view` |
| 2026-12-07 | Skills, tools.md, memory.md, state.md | – → first version | Session, prompt #9 | Files in `.claude/` |
| 2026-12-07 | Intake records `IN-001` to `IN-008` (the owner's prompts) | Replaced by `IN-001` to `IN-032`, emulated user voices. The prompts stay in the CLAUDE.md prompt log. | Session, at the owner's request (prompt #13) | `check`: 32 intake records, 70 stories, no faults |
| 2026-12-07 | Stories `DL-01`, `DL-02` | Draft → Draft, redrafted. Neither was confirmed. | Session, prompt #13 | Workbook, Stories sheet |
| 2026-12-07 | `Source intake` of all 70 stories and 11 epics | Owner prompts → user voices | Session, prompt #13 | `check`: no story without a source |
| 2026-12-07 | Intake record `IN-010` | – → New. Waits for the owner (proposed: Parked). | Session, prompt #13 | Workbook, Intake sheet |
| 2026-12-07 | Pending write 1 | Waiting → Applied, with a revised spec | Session, prompt #13 | §2.7 |
| 2026-12-07 | ADR-0010 | – → Proposed | Session, at the owner's request (prompt #14) | `docs/adr/0010-delivery-loop-and-storyboard.md` |
| 2026-12-07 | Docs 08 and 09 | – → Proposed under ADR-0010 | Session, prompt #14 | `docs/08-delivery-loop.md`, `docs/09-engineering-conventions.md` |
| 2026-12-07 | Tension C-08 (remote name) | Open → Resolved | Session, prompt #14 | `docs/open-questions.md` |
| 2026-12-07 | Storyboard export | – → first export, 6 CSV files | Session, at the owner's request (prompt #14) | `storyboard/`; `export`: 32 intake, 11 epics, 70 stories |
| 2026-12-07 | Story `DL-05` | Draft → Draft, redrafted for the export. It was not confirmed. | Session, prompt #14 | Workbook, Stories sheet |
| 2026-12-07 | Workbook wording: Guide (5 cells), Personas (1), `EP-00` scope, notes on `DL-05`, `DL-06`, `DL-08` to `DL-12` | "Not in the docs", "ignored by git" → points to doc 08 and ADR-0010 | Session, prompt #14. Guide and Personas by a one-off script, tried on a copy first. | `check`: no faults |
| 2026-12-07 | Helper script | Gained the `export` action. No guard changed. | Session, prompt #14 | `storyboard.ps1` |
| 2026-12-07 | Docs check; rule files | – → first version | Session, prompt #14 | `check_docs.py`: no findings; `.claude/rules/` |
| 2026-12-07 | Repository | Local only since prompt #6 → pushed to `origin/main` | Session, at the owner's request (prompt #14) | `git log origin/main` |
| 2026-12-08 | `dev-nm` | Fast-forwarded to `origin/main` (`98aba21`) | Session, at the owner's request (prompt #17) | `git log` |
| 2026-12-08 | ADR-0011; `.github/` files | – → Proposed; drafted, not committed | Session, at the owner's request (prompts #19, #20) | `docs/adr/0011-pr-review-and-merge-protection.md` |
