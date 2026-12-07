# market-mind

An AI-assisted stock recommendation system for India and the US, built documentation first.

**Status:** idea stage. Founding docs are drafted and await owner review. There is no application code. Nothing here is investment advice, nothing is released to users, and the project makes no claim of outperformance.

## Reading order

Each document relies only on the ones before it.

```mermaid
flowchart LR
    K[kickoff.md] --> D1[01 Epistemics<br/>what we know]
    D1 --> D2[02 Ontology<br/>what exists]
    D2 --> D3[03 Problem statement]
    D3 --> D4[04 Scope]
    D4 --> D5[05 Architecture + ADRs]
    D5 --> D6[06 Project plan]
    D6 --> D7[07 Traceability]
```

| # | Document | What it answers | Status |
|---|---|---|---|
| – | [kickoff.md](kickoff.md) | The brief | – |
| 01 | [Epistemics](docs/01-epistemics.md) | What is always true, what is evidence, what we assume | Reviewed |
| 02 | [Ontology](docs/02-ontology.md) | The 18 things that exist and how they relate | Reviewed |
| 03 | [Problem statement](docs/03-problem-statement.md) | Who has the problem; success criteria; non-claims | Draft |
| 04 | [Scope](docs/04-scope.md) | In, out, v0, regulatory boundary | Draft |
| 05 | [Architecture](docs/05-architecture.md) | Components, orchestration, security | Draft |
| – | [ADRs](docs/adr/) | Decisions, one per file | 0001 Accepted; 0002–0007 Proposed |
| – | [ADR-0008](docs/adr/0008-ai-central-mlops.md) | Proposed change of direction: AI at the centre, ML-Ops, human gates | Proposed; docs above not yet revised |
| 06 | [Project plan](docs/06-project-plan.md) | Phases, backlog, risks | Draft |
| 07 | [Traceability](docs/07-traceability.md) | Invariant → primitive → component → backlog | Draft |
| – | [Open questions](docs/open-questions.md) | Decisions needed, unverified claims, tensions | Living |

## Core ideas

- A decision may use only what was knowable at the time.
- A recommendation is immutable. Its benchmark, horizon and cost assumption are fixed in advance. A named human approves it.
- Language models read; deterministic code computes.
- Every recommendation is scored by code that did not produce it, with no exceptions.
- The product is a record that can be audited, not a promise of returns.

## Repository

- [CONTRIBUTING.md](CONTRIBUTING.md): how to propose changes.
- [CLAUDE.md](CLAUDE.md): standing rules for AI coding sessions, and the prompt log.
- `.env.example`: copy to `.env`. Never commit `.env`.

## Licence

[MIT](LICENSE).
