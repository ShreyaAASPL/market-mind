# CLAUDE.md

Standing instructions for AI coding sessions in this repository.

## Before anything else

1. Read `/docs` in order (see [README.md](README.md)) before writing code.
2. If a task conflicts with a doc, stop and say so. Fix the doc first, through an ADR if it is 01 or 02.
3. Append the user's prompt to the **Prompt log** at the bottom of this file. Do this for every prompt.

## Standing rules (from docs/01-epistemics.md)

| Rule | Invariant |
|---|---|
| Use only data knowable at the decision time. Every query takes `as_of`. | INV-010 |
| Never overwrite an observation. Restatements are new records. | INV-010 |
| Universes are point-in-time and include dead and delisted names. | INV-011 |
| Register a hypothesis before testing it. Every trial counts. | INV-012 |
| No recommendation without benchmark, horizon and cost model fixed at issue. | INV-013 |
| Never evaluate a model on dates at or before its training cutoff. | INV-014 |
| All evaluation is net of costs and against a benchmark. | INV-001, INV-002 |
| LLMs read; code computes. No number in an output comes from model arithmetic. | INV-020 |
| The ledger is append-only. No update, no delete. | INV-021 |
| No release without a named human approver. | INV-022 |
| Every claim links to observations. | INV-023 |
| Evaluation code never imports generation code. Every recommendation is scored. | INV-024 |
| Every run logs inputs, versions and raw LLM outputs so it can be replayed. | INV-025 |
| Claim only what the ledger supports. No performance promises. | INV-026 |

## Repo conventions

- Docs live in `/docs`, numbered in reading order. ADRs live in `/docs/adr/NNNN-title.md`, status *Proposed* until the owner approves.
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
