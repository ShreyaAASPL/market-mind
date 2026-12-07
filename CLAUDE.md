# CLAUDE.md

Standing instructions for AI coding sessions in this repository.

## Before anything else

1. Read `/docs` in order (see [README.md](README.md)) before writing code.
2. If a task conflicts with a doc, stop and say so. Fix the doc first, through an ADR if it is 01 or 02.
3. Append the user's prompt to the **Prompt log** at the bottom of this file. Do this for every prompt.

## Standing rules (from docs/01-epistemics.md)

| Rule | Invariant |
|---|---|
| A shareholder can lose everything. No draft is issued without a passing risk assessment. | INV-005 |
| Use only data knowable at the decision time. Every query takes `as_of`. | INV-010 |
| Never overwrite an observation. Restatements are new records. | INV-010 |
| Universes are point-in-time and include dead and delisted names. | INV-011 |
| Register a hypothesis before testing it. Every trial counts. Never re-roll a valid model output. | INV-012 |
| No recommendation without benchmark, horizon and cost model fixed at issue. Horizons come from the registered set. | INV-013 |
| Never evaluate a model on dates at or before its training cutoff. | INV-014 |
| All evaluation is net of costs and against a benchmark. | INV-001, INV-002 |
| LLMs read; code computes. No number in an output comes from model arithmetic. | INV-020 |
| The ledger is append-only. No update, no delete. | INV-021 |
| No release without a named human approver. | INV-022 |
| Every claim links to observations. | INV-023 |
| Evaluation code never imports generation code. Every recommendation is scored. | INV-024 |
| Every run logs inputs, versions and raw LLM outputs so it can be replayed. | INV-025 |
| Claim only what the ledger supports. No performance promises. | INV-026 |

## Boundary rules (from docs/04-scope.md)

- v0 is paper only. Build no path that sends a recommendation outside the project (RB-1, RB-2).
- No personalisation. Add no field that stores a user's financial profile (RB-3).
- Never present a backtest as performance (RB-4).
- Out of scope: execution, portfolios, derivatives, shorting, intraday, other asset classes.

## Stack (all Proposed; see docs/adr)

| Choice | Decision | ADR |
|---|---|---|
| Language | Python; separate generation and evaluation packages | 0002 |
| Storage | PostgreSQL; raw documents as content-addressed files | 0003 |
| Orchestration | Idempotent command-line jobs on a scheduler; no agent loop | 0004 |
| Model provider | Claude behind one interface; cost cap defaults to zero | 0005 |
| Data | Public primary sources, collected forward; no pull until terms are read | 0006 |
| Hosting | One machine with containers; GitHub for code and CI | 0007 |

Do not sign up for a vendor, pull data or spend on model calls until the matching ADR is Accepted.

## Repo conventions

- Docs live in `/docs`, numbered in reading order. ADRs live in `/docs/adr/NNNN-title.md`, status *Proposed* until the owner approves.
- 01 and 02 change only through an accepted ADR. After any doc change, check every later doc and update 07.
- One commit per document.
- Label statements: Invariant, Finding, Assumption, Open question. Cite findings with URL and access date.
- Use the vocabulary in `docs/02-ontology.md`. Do not introduce a term that does not map to a primitive.
- Plain language, short sentences, tables, Mermaid diagrams. Be concise.
- Commit prefixes: `docs`, `feat`, `fix`, `test`, `chore`, `adr`.
- Never commit `.env` or secrets. Keep `.env.example` in step with any new variable.
- Put unresolved items in `docs/open-questions.md`.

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
