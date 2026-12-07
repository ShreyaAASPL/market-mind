# market-mind

An AI-assisted stock recommendation system, built documentation first.

**Status:** founding docs in progress. There is no application code yet. Nothing here is investment advice, and the project makes no claim of outperformance.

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

| # | Document | Status |
|---|---|---|
| – | [kickoff.md](kickoff.md) | Brief |
| 01 | [docs/01-epistemics.md](docs/01-epistemics.md) | Draft, awaiting review |
| 02 | [docs/02-ontology.md](docs/02-ontology.md) | Draft, awaiting review |
| 03 | docs/03-problem-statement.md | Blocked on open inputs |
| 04 | docs/04-scope.md | Not started |
| 05 | docs/05-architecture.md, [docs/adr/](docs/adr/) | Not started |
| 06 | docs/06-project-plan.md | Not started |
| 07 | docs/07-traceability.md | Not started |
| – | [docs/open-questions.md](docs/open-questions.md) | Living |

## Core ideas

- A decision may use only what was knowable at the time.
- A recommendation is immutable, has a benchmark, horizon and cost assumption fixed in advance, and a named human who approved it.
- Language models read; deterministic code computes.
- Every recommendation is scored by code that did not produce it.

## Repository

- [CONTRIBUTING.md](CONTRIBUTING.md): how to propose changes.
- [CLAUDE.md](CLAUDE.md): standing rules for AI coding sessions, and the prompt log.
- `.env.example`: copy to `.env`. Never commit `.env`.

## Licence

[MIT](LICENSE).
