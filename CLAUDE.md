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

### 2026-12-06 · #6

> yes to all 4, accept and revise the docs plus historical data resoned too then push
