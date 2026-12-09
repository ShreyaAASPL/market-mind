# CLAUDE.md

Standing instructions for AI coding sessions in this repository.

## Before anything else

1. Read `/docs` in order (see [README.md](README.md)) before writing code.
2. If a task conflicts with a doc, stop and say so. Fix the doc first, through an ADR if it is 01 or 02.
3. Append the user's prompt to the **Prompt log** at the bottom of this file. Do this for every prompt.
4. After changing a doc, a skill, a rule or a storyboard file, run `python .claude/skills/dl-validate/scripts/check_docs.py`. Fix every finding.

## Standing rules (from docs/01-epistemics.md)

| Rule | Invariant |
|---|---|
| A shareholder can lose everything. No draft is issued without a passing risk assessment. | INV-005 |
| Use only data knowable at the decision time. Every query takes `as_of`. | INV-010 |
| Never overwrite an observation. Restatements are new records. | INV-010 |
| Universes are point-in-time and include dead and delisted names. | INV-011 |
| Register a hypothesis before testing it. Every trial counts. Never re-roll a valid model output. | INV-012 |
| No recommendation without benchmark, horizon and cost model fixed at issue. Horizons come from the registered set. | INV-013 |
| Never evaluate a model on dates at or before its training cutoff. This binds LLMs and trained models. A label is knowable only once its horizon has matured. | INV-014 |
| All evaluation is net of costs and against a benchmark. | INV-001, INV-002 |
| Generative models read; code computes. A frozen, versioned predictive model counts as code. No number in an output comes from a generative model's arithmetic. | INV-020 |
| The ledger is append-only. No update, no delete. | INV-021 |
| No release without a named human approver. | INV-022 |
| Every claim links to observations. | INV-023 |
| Evaluation code never imports generation code. Every draft is scored, whatever its fate. | INV-024 |
| Every run logs inputs, versions and raw LLM outputs so it can be replayed. | INV-025 |
| Claim only what the ledger supports. No performance promises. | INV-026 |
| A model has no authority. It cannot approve, issue, promote itself, or change a rule, threshold or policy. | INV-027 |

## AI rules (from docs/adr/0008 and docs/05-architecture.md)

AI proposes. Rules fixed in advance and named humans dispose.

- Build no agent loop. An LLM step is one call with a fixed prompt, a fixed schema and no tools.
- An LLM transcribes facts (checked against the source span) or gives a categorical judgement. It never picks a stock and never writes a number that is not copied from a source.
- An LLM judgement is a valid feature only for documents dated after that LLM's training cutoff.
- Every training run, feature set and model setting is a registered trial.
- Split by time, with a gap of at least one horizon between training and validation. Never use a random split.
- A valid LLM output is never re-rolled. Retry only on a transport error or schema-invalid output, at most twice.
- A model moves stage only through the promotion gate, by a named human. No code path promotes a model.
- Four gates need a named human: promote a model (G-1), approve a recommendation (G-2), dispose of an alert (G-3), change a rule (G-4).
- Returns and labels come from the one shared returns library that the evaluation package owns.

## Boundary rules (from docs/04-scope.md)

- v0 is paper only. Build no path that sends a recommendation outside the project (RB-1, RB-2).
- No personalisation. Add no field that stores a user's financial profile (RB-3).
- Never present a backtest as performance (RB-4).
- Train no model on a dataset whose licence is not recorded as permitting it (RB-6).
- Never commit licensed data, or a model artefact trained on it.
- Out of scope: execution, portfolios, derivatives, shorting, intraday, other asset classes.

## Stack (all Proposed; see docs/adr)

| Choice | Decision | ADR |
|---|---|---|
| Language | Python; three packages: generation, evaluation, shared returns library | 0002 |
| Storage | PostgreSQL; documents and model artefacts as content-addressed objects | 0003 |
| Orchestration | A workflow orchestrator running idempotent jobs; no agent loop | 0004 |
| LLM provider | Claude behind one interface; spend caps set by the owner per phase | 0005 |
| Data | Licensed point-in-time history plus forward collection; no pull until terms are read | 0006 |
| Hosting | An always-on managed host; GitHub for code and CI | 0007 |
| ML tooling | Standard libraries; our own trial and model registry is the record | 0009 |

ADR-0008 (AI at the centre, with human gates) is Accepted. Do not sign up for a vendor, pull data or spend on model calls until the matching stack ADR is Accepted.

## Engineering conventions (from docs/09-engineering-conventions.md)

- Doc 09 is the rulebook for code, tests, SQL, docs, git and threat boundaries. Its rules carry IDs (`E-nn`), and each names the check that guards it.
- `.claude/rules/` holds short summaries of doc 09. They load when a session touches a matching file; `git.md` and `security.md` load in every session. If a summary and the doc disagree, the doc is right.
- The tools (test runner, linter, formatter, type checker, import checker, secret scan, commit hooks) are not named yet. Do not pick one; use the `tool-picker` skill.
- There is no application code yet. Do not write any until the `dl-code` skill's preconditions hold.

## Ground rules (from docs/09-engineering-conventions.md §1.1)

Set by the owner on 2026-12-07 (prompt #16). They bind every session and every contributor.

| Code | Git |
|---|---|
| Small units that do one thing, each with a unit test (E-18, E-67) | `main` is the production branch (E-105) |
| Convention over configuration (E-07) | `main` is protected. Never commit or push to it. (E-106) |
| Secrets live in `.env` and the vault only, and are never displayed (E-75, E-76) | A branch is `feature/`, `bugfix/` or `release/` (E-101) |
| Lint, format and docstrings are clean before a commit (E-12, E-19) | A pushed branch gets a pull request at once (E-107) |
| Cross a boundary only through an interface and a schema (E-08, E-09) | Merge commits only. Never rewrite pushed history. (E-102, E-109) |
| Shift left: check early, locally, before CI (E-68, E-69) | Every pull request links an issue (E-108) |
| Name the trust boundary; do the STRIDE pass (E-110 to E-114) | Commit, push, open or merge only when the owner asks (E-104) |

## Repo conventions

- Docs live in `/docs`, numbered in reading order. ADRs live in `/docs/adr/NNNN-title.md`, status *Proposed* until the owner approves.
- 01 and 02 change only through an accepted ADR. After any doc change, check every later doc and update 07.
- One commit per document.
- Label statements: Invariant, Finding, Assumption, Open question. Cite findings with URL and access date.
- Use the vocabulary in `docs/02-ontology.md`. Do not introduce a term that does not map to a primitive.
- Plain language, short sentences, tables, Mermaid diagrams. Be concise.
- Commit prefixes: `docs`, `feat`, `fix`, `test`, `chore`, `adr`.
- Never commit `.env` or secrets, and never print one. Keep `.env.example` in step with any new variable.
- Put unresolved items in `docs/open-questions.md`.

## Delivery loop (from docs/08-delivery-loop.md)

The loop is defined in doc 08 and decided by ADR-0010, which the owner accepted on 2026-12-07. The skills in `.claude/` carry it out. Where a skill conflicts with a doc, the doc wins.

- Start from the `delivery-loop` skill. It routes to one skill per stage: `dl-intake`, `dl-backlog`, `dl-sprint`, `dl-code`, `dl-validate`, `dl-ship`, `dl-observe`.
- Read `.claude/state.md` (where things stand) and `.claude/memory.md` (what things are and where they live) at the start of a session. Leave `state.md` true at the end.
- Pick tools with the `tool-picker` skill. Its registry is `.claude/skills/tool-picker/tools.md`.
- The CSV files in `storyboard/` are the record for intake, epics and stories (ADR-0015, prompt #31). Edit them directly, by pull request. The docs check guards them.
- `storyboard.xlsx` is optional and never a source. It is committed as a snapshot at the owner's choice (prompt #32), so it can be stale; the CSV files win. The helper's `export` refuses to overwrite the CSV files without `-ForceOverwrite`.
- Store nothing personal or confidential in the storyboard files. They are public.
- Only the owner sets `Confirmed by owner` and `Owner rank`.
- Intake is the voice of the users we build for. The owner's prompts go to the prompt log below, never to intake.
- A session proposes and does the work. It does not accept an ADR, confirm a story, approve a sprint or review its own change.
- A change to this file or to `.claude/` is High tier. Make one only when the owner asks.
- Commit, push, open a pull request or an issue, and merge only when the owner asks. Never commit on `main`.

## Prompt log

Newest last. Verbatim, with date.

### 2026-12-06 · #1

> read the kickoff.md in current repo and build docmentation accordingly in a dir called /docs in root with web search where required, with mermaid style diagrams for easy to understand context, be concise not verbose include a readme, contributing and a open source licence in root and include a claude.md file for now that logs all prompts from here on, include a gitignore a env and a example env file for now with gitkeep init git and create a empty repo (public) on remote and push everything (commit 0) to remote

### 2026-12-06 · #2

> use bc0de0/hexdef as the remote dir for the public repo

### 2026-12-06 · #3

> answers:
> #1 both #2 retail investors and advisers/analysts both #3 variable user can choose  # 4 undecided yet #5 this is idea stage we will submit to buyers later #6 no budget now, will decide later #7 yes for now #8 yes

### 2026-12-06 · #4

> push

### 2026-12-06 · #5

> certain changes are propiosed - this is a ML-Ops project with AI centerstage in collecting (ingestion) and monitoring, recommending (a classifier or multi-regression model would be nice to have), propose the best move forward without  diluting the human determinism, budget is no constraint for now we will fix baseline budgets later. the idea is to mmake AI central to the recommender system

### 2026-12-06 · #6

> yes to all 4, accept and revise the docs plus historical data resoned too then push

### 2026-12-06 · #7

> we want to create a full process loop that takes us from user story to production with minimum inputs to the system. At the very least we need the following processes to be encapsulated -
> Input comes from stakeholders -- encoded to backlog (via stories and epics) --- define sprints --- coded --- code will be validated 	(testing) -- shipped to production (orchestration) --- maintainability / observability, we want to define a automation process that takes user stories till prodiction with minimum inputs from operators, what system design should we use no code only thinking

### 2026-12-06 · #8

> to keep things simple we begin with the step #1 - intake and user stories, we are going to use excel as our system of record internally - keep it gitignored and build the  full storyboard using the understanding so far in project root

### 2026-12-06 · #9

> create a .claude dir include all the skill files necessary for this process including a tool picker (for processes like orchestration and observability and coding), a memory.md (for object mapping and perrsistant memory) and a state.md for current state for objects and components. the state.md can be a state machine

### 2026-12-06 · #10

> in the storyboard dont use my prompts as intake - intake should emulate a real user we are working for or trying to build for

### 2026-12-06 · #11

> give me the link to the remote again

### 2026-12-06 · #12

> change the project repo name on remote to market-mind and keep it in the hexdef org

### 2026-12-07 · #13

> lets make this project awesome - for now begin with the storyboard xls file - see it is showing input or intake as my prompts - that is wrong, we need inputs as real users will give inputs, give us that to begin with then we will keep adding to the inputs here verbatim for you to keep adding makes sense? if yes make that change and ensure it is client story end to end and not the claude inputs i am giving

### 2026-12-07 · #14

> now ensure docs are prestine make it prod grade, and the dev harness with rules of coding and conventions to following with well maintained skill files in .claude, ensure the readme is professional and the contributing is through - later we will add contributing rules and git rules to this and make the licence MIT then push everything including the workbook in a git friendly format

### 2026-12-07 · #15

> based on the storuyboard xls, we want to begin our sprints -

Interrupted by the owner before any work. Continued in #16.

### 2026-12-07 · #16

> to begin we first define our  ground rules -
>
> Ground rules for coding -
>
> 1. Small atomic units of code only (enables unit tests)
> 2. convention over configuration
> 3. environment variables, keys, secrets in env and vault secrets only / never display in output or terminal
> 4. Linting, Formatting and commenting as a prod grade source code
> 5. Abstractions, Interfaces / contracts / Schemas as hard guardrails
> 6. Left shift thinking built in
> 7. clear definition of threat boundaries / stride based methods built into codebase
>
> Git rules -
>
> 1. Main branch is the production branch
> 2. Main branch is protected / no direct commits to main
> 3. create branching and commit rules for devs and contributors
> 4. When a new branch is created on remote - raising a PR is compulsory
> 5. Always log and maintain merge history
> 6. Always have feature, release, bugs as branch taxonomy
> 7. Link PRs to Issues
>
> encode this ground rules in appropriate files like skill files and contributing files and ensure the project wide memory has full understanding of the rules. then stop

### 2026-12-07 · #17

> we want to begin the sprints based on the storyboard xls file - assuming EP-00 and EP-01 is done, how do we plan EP-02?

### 2026-12-07 · #18

> main is not protected, and squash and rebase merges are allowed (Q-17). I can switch the settings on when you ask.
> The remote branch dev-nm has no pull request and is none of the three kinds.
> This change sits uncommitted on main. Under your rules it needs an issue, a feature/ branch and a pull request. fix this then push to main

### 2026-12-07 · #19

> how should we start development suggestions only no code

### 2026-12-07 · #20

> Start with the guardrails, not the product. [The owner pasted the eight-step plan from the answer to prompt 19: accept the ADRs the first sprint needs; name the tools in one ADR (Q-14); confirm the branch model (Q-16) and review the threat-boundary table (U-24); confirm ST-101 in Excel; sprint 1 is ST-101 alone; sprint 2 is ST-105 and ST-211; then point-in-time data; then the evaluation harness. Two more suggestions: read the data licence terms now (BL-003); use the second contributor for independence.]
>
> start with this - and also at the end show exactly what got created or edited with a path to the file or doc

### 2026-12-07 · #21

> commit and push the tools ADR with an issue and PR

### 2026-12-07 · #22

> accept adr - 011 and then the schema please
>
> and dir structure too

### 2026-12-07 · #23

> [The owner pasted the eight-step plan from the answer to prompt 19 a second time, with the two extra suggestions.]
>
> finish all this without stopping and merge to main - then report back what is done

### 2026-12-07 · #24

> accept adrs 0002, 0007 and 0010

### 2026-12-07 · #25

> commit, push, PR and merge

### 2026-12-07 · #26

> accept adr 0003 and redraft ST-101 propose a story if needed lets finish end to end - we have a independent reviewer outside of the loop so dont worry about AD or acceptance

### 2026-12-07 · #27

> apply

### 2026-12-07 · #28

> fix the story and epic yourself - use operator as the profile for now full permission to run the sprint and begin the acceptance criteria for the next one

### 2026-12-07 · #29

> stop focusing on the workbook we skip that for now finish the sprint

### 2026-12-07 · #30

> accept adr 0012 and 0013, then plan sprint 2 the src repo

### 2026-12-07 · #31

> also keep the storyboard csv directly updatable on main push or merge and not rely on the xls file, later we will redesign the adr and the csvs for a more practicle sprint execution

### 2026-12-08 · #32

> commit, push, PR and merge but also before that remove storyboard from gitignore and then push it to remote too

### 2026-12-08 · #33

> [The owner pasted the text of GitHub issue #32, "Research: data R&D on qualitative sources, their timestamps and an event taxonomy", opened by a collaborator: four phases (source catalogue, timestamp study, event taxonomy, gold-set design), with guardrails and a done list. Then:]
>
> Okay, here is the thing. I need to solve the above issue pertaining to the particular repo that I have. So analyze this particular repo and get an understanding of the project that we are trying to build. Now, here is the thing. I need to solve this issue and this is a standalone issue. So here is my thinking. I think we can drop a specification file, you know, which lists the comparison and more details pertaining to the research. And for that particular research which will be an in-depth research of whatever is available in the market and more in correspondence to the issue that is presented in depth, inline research. So that is what we are looking for. So that is, we will create a specification. And then what maybe we can do is we can create a new branch on the particular GitHub repository with that particular issue. And then we can raise a pull request. Is this the correct, you know, maybe workflow for this particular thing?
