# Memory

Object map and durable facts for the delivery loop.

This file says **what things are and where they live**. [state.md](state.md) says **where they stand**. Read both at the start of a session ([delivery-loop](skills/delivery-loop/SKILL.md)).

## Rules for this file

| Rule | Why |
|---|---|
| One fact per row, with its date and its source | A stale fact can be found and removed |
| No secrets, no personal data, no paths from one machine | The repository is public |
| No counts and no statuses | They change. They belong in state.md. |
| Do not repeat the docs. Point to them. | Two copies drift apart |
| Delete a fact that proves wrong | A wrong memory is worse than none |

## 1. Object map

### 1.1 Delivery objects

| Object | ID | Lives in | Made by | Its state is kept in |
|---|---|---|---|---|
| Owner prompt | `#n` | CLAUDE.md, "Prompt log" | Every session, first thing | – |
| Persona | Name | Workbook, sheet Personas | Owner | – |
| Intake record | `IN-nnn` | Workbook, sheet Intake | dl-intake | Column Disposition |
| Epic | `EP-nn` | Workbook, sheet Epics | Owner, with a session | Formulas on the sheet |
| Product story | `ST-nnn` | Workbook, sheet Stories | dl-intake | Columns Status and Ready check |
| Delivery-loop story | `DL-nn` | Workbook, sheet Stories, epic EP-00 | dl-intake | Same |
| Sprint | `SP-nn` | state.md §2.3. No sheet yet (DL-08). | dl-sprint; approved by the owner | state.md §2.3 |
| Change | Branch `story/<ID>-<name>`, one pull request | git and GitHub | dl-code | GitHub |
| Release | Not defined yet (DL-11) | – | dl-ship | – |
| Decision | `ADR-nnnn` | `docs/adr/` | A session proposes; the owner accepts | The ADR's status line |
| Tool pick | A row | `skills/tool-picker/tools.md` | tool-picker | The row's status |
| Loop stage | 1 to 7 | `skills/dl-*/SKILL.md` | – | state.md §2.1 |
| Component state | `C-nn` | state.md §2.5 | Derived from stories | state.md §2.5 |
| Storyboard export | One CSV file per sheet | `storyboard/` | The helper's `export` action, after every write | git |
| Rule file | Name | `.claude/rules/` | A session, when the owner asks | – |

The workbook is `storyboard.xlsx` in the repository root. The file is never committed. Its rows are exported to `storyboard/` as CSV, and that export is committed and public (prompt #14; ADR-0010 D6).

The delivery terms are defined in doc 08 §2. They are not primitives.

### 1.2 Product objects

Defined by the docs. Never define one here.

| ID | What it is | Defined in |
|---|---|---|
| `INV-nnn` | Invariant | 01 |
| `F-nnn` | Finding | 01 |
| `A-nnn` | Assumption | 01 |
| `OQ-nnn` | Open question | 01 §5 |
| `PRIM-nnn` | Primitive | 02 §2 |
| `SC-n` | Success criterion | 03 §4 |
| `NC-n` | Non-claim | 03 §5 |
| `S-nn` | Scope item | 04 §1 |
| `RB-n` | Boundary rule | 04 §5 |
| `C-nn` | Component | 05 §1.3 |
| `G-n` | Human gate | 05 §1.4 |
| `P-n` | Pipeline | 05 §2.1 |
| `L-n` | LLM step | 05 §2.2 |
| `BL-nnn` | Backlog item | 06 §2 |
| `R-nn` | Risk | 06 §3 |
| `X-nn` | Traceability flag | 07 §6 |
| `E-nn` | Engineering rule | 09 §2 to §12 |
| `H-n` | History requirement | ADR-0006 |
| `Q-nn` | Decision the owner needs to make | open-questions §1 |
| `U-nn` | Unverified claim | open-questions §2 |
| `C-nn` | Contradiction or tension | open-questions §3 |
| `T-nn` | Loose term | open-questions §4 |

Two traps:

- `C-nn` is a component in doc 05 and a tension in open-questions.md. Say which.
- `P1` is a phase (doc 06 §1). `P-1` is a pipeline (doc 05 §2.1).
- `D1`, `D2` and so on are decisions inside one ADR. Always name the ADR: "ADR-0010 D6".

The docs check knows the home of every ID in this table and reports a citation that does not resolve.

Lifecycles of the product's own records (Recommendation, Model Version, Alert) are in doc 02 §3. The delivery loop does not move them.

### 1.3 How the objects link

```mermaid
flowchart LR
    IN[Intake record<br/>IN-nnn] --> ST[Story<br/>ST-nnn or DL-nn]
    ST --> EP[Epic<br/>EP-nn]
    ST -. same number .- BL[Backlog item<br/>BL-nnn]
    BL --> C[Component<br/>C-nn]
    C --> PRIM[Primitive<br/>PRIM-nnn]
    PRIM --> INV[Invariant<br/>INV-nnn]
    SC[Success criterion] --> BL
    RB[Boundary rule] --> BL
    ST --> SP[Sprint<br/>SP-nn]
    ST --> CH[Change<br/>one branch]
```

- `ST-104` is `BL-104`. A product story's number is its backlog number.
- The links from backlog item to invariant are in doc 07. Read them there; do not rebuild them.
- A delivery-loop story has no backlog item and no component.

### 1.4 Where to look

| To find | Look in |
|---|---|
| What the product must always or never do | 01 (INV), 04 §5 (RB), 03 §5 (NC) |
| What a word means | 02 §7 |
| Who the users are | 03 §2; workbook, Personas |
| What is in v0 | 04 |
| What a component does and who may write where | 05 §1.3, §4 |
| What to build and when it is done | 06 §2, §4 |
| How a need becomes running software; risk tiers; who reviews what | 08 |
| How to write code, tests, SQL and docs; git rules | 09; summaries in `.claude/rules/` |
| The state of a story or an intake record | The workbook; or `storyboard/*.csv` without Excel |
| What is undecided | open-questions.md; state.md §2.4 |
| Which tool | skills/tool-picker/tools.md |
| Whether the docs still hold together | `python .claude/skills/dl-validate/scripts/check_docs.py` |

## 2. Persistent memory

### 2.1 What the owner has said that the docs do not record yet

| Date | The owner said | Source | Follow-up |
|---|---|---|---|
| 2026-12-06 | Wants one loop from user story to production with the fewest inputs from operators. The gated state machine was proposed in reply. The owner has not formally decided the design. | Prompt #7 | Written up as doc 08 and ADR-0010. Its status is in state.md §2.4. Q-13; DL-06. |
| 2026-12-06 | Build the loop one step at a time, starting with intake and user stories | Prompt #8 | – |
| 2026-12-06 | Excel is the internal system of record. Keep it git-ignored. | Prompt #8 | ADR-0010 D5. Changed in part by prompt #14: the file stays out of git, the rows do not. |
| 2026-12-06 | The skills, a tool picker, memory.md and state.md live in `.claude/` | Prompt #9 | No story. It is an instruction about how to build, not a user's need (prompt #13). |
| 2026-12-06 | Intake must emulate a real user we build for. The owner's prompts are not intake. | Prompt #10 | DL-01 |
| 2026-12-06 | The remote repository is named market-mind | Prompt #12 | Tension C-08 closed on 2026-12-07 |
| 2026-12-07 | The storyboard is the client's story end to end: intake, epics and stories. Nothing in it comes from the owner's prompts to a session. | Prompt #13 | dl-intake, "What counts as intake" |
| 2026-12-07 | Real users' inputs will be pasted into the session word for word, to be added to intake as they arrive. The emulated records are only the starting set. | Prompt #13 | dl-intake, "When the owner passes on a real user's words" |
| 2026-12-07 | The docs are to be production grade. The harness is to carry rules of coding and conventions, with well-kept skills. | Prompt #14 | Doc 09; `.claude/rules/`; the docs check |
| 2026-12-07 | Push the workbook in a git-friendly format | Prompt #14 | The CSV export in `storyboard/`; ADR-0010 D6. The rows are now public. |
| 2026-12-07 | Contribution rules and git rules will be added later by the owner | Prompt #14 | They go into doc 09 §12 and CONTRIBUTING.md first, then `rules/git.md` |
| 2026-12-07 | The licence is MIT | Prompt #14 | `LICENSE`. It was MIT since commit 0; nothing changed. |

### 2.2 Working environment

| Fact | Detail |
|---|---|
| System | Windows 11. Windows PowerShell 5.1 and Git Bash. |
| Excel | Installed. The helper script drives it. |
| Not installed | LibreOffice; pdftoppm |
| Python | 3.12, with openpyxl. Use it to read the workbook only. |
| Node | 24. Mermaid blocks can be parsed with the `mermaid` package. |
| GitHub | `gh` is available |

### 2.3 Lessons

| Date | Lesson | What to do |
|---|---|---|
| 2026-12-06 | While the owner has the workbook open, it is locked. Reads show the last saved version. | Do not write another way. Use "Pending writes" in state.md. |
| 2026-12-06 | Once Excel has saved the workbook, openpyxl drops its drop-down lists on save. | Write only through the helper script. |
| 2026-12-06 | A script that starts Excel can be handed the owner's running Excel. | The helper checks for open workbooks and backs out without quitting. Keep that check. |
| 2026-12-06 | From PowerShell, setting a cell to text and then to a number fails with a cast error. | Set values through the helper's `Set-Value2`. |
| 2026-12-06 | The helper script must stay ASCII for PowerShell 5.1. | Build special characters at run time. |
| 2026-12-06 | Adding an epic changes formulas on two sheets. | Do it with the owner, in Excel. |
| 2026-12-06 | A product story cannot be added without a backlog item in doc 06. | Change doc 06 first, with its own commit and a pass over doc 07. |
| 2026-12-06 | Claude Code already has commands named ship, loop, run, init, simplify, code-review and schedule. | Stage skills use the prefix `dl-`. |
| 2026-12-06 | CLAUDE.md once stated a rule more strongly than the docs did. | Quote the docs' strength. Do not sharpen a rule in a summary. |
| 2026-12-06 | Emulated intake is our assumption about users, not evidence. | Say so wherever it is used. Real input replaces it. |
| 2026-12-07 | An "Operator" intake record that restated the owner's prompts was still the owner's prompts. The owner rejected it (prompt #13). | Never voice an instruction through a persona. Name the user the work serves and the doc that supports it, or log no story. |
| 2026-12-07 | A one-off script that writes many rows must be tried on a copy outside the repository first, and the workbook backed up. | Copy to a temporary folder, run, run `check` with `-Path`, then run on the workbook. |
| 2026-12-07 | "Not in the docs yet" was written into the workbook, four skills, state.md, memory.md and tools.md. When the gap closed, every copy was stale. | State a status once, in state.md or the doc that owns it. Elsewhere, point to it. |
| 2026-12-07 | A check that passes has proved nothing until it has been seen to fail. The first docs check missed three planted faults. | After changing a check, plant faults in a copy outside the repository and confirm each one is reported. |
| 2026-12-07 | An Accepted ADR cites a backlog ID from an older numbering. The docs check flags it. | Do not edit an accepted record to quiet a check. Record the exception in the script, with its reason. |
| 2026-12-07 | The helper's `set` and `add` do not reach the Guide, Personas or Lists sheets. | A wording fix there is a one-off script that replaces one exact known text, tried on a copy, and reported to the owner. |

### 2.4 How the owner likes to work

The session's reading of the prompts. The owner may correct any of it.

| Observed | Seen in |
|---|---|
| Concise, plain language, tables and diagrams | Prompt #1 |
| Simple first; one stage at a time | Prompt #8 |
| Commits and pushes are asked for by name | Prompts #1, #4, #6, #14 |
| Quality is asked for in plain terms ("pristine", "prod grade"). It is met with something that can be checked, not with adjectives. | Prompt #14 |
| Decisions stay with people; AI is central but proposes | Prompts #5, #7 |
