# market-mind

An ML-Ops stock recommendation system for India and the US, built documentation first. AI does the reading, scoring and watching. Rules fixed in advance and named humans make every decision.

**Status:** idea stage. Founding docs are drafted and await owner review. There is no application code. Nothing here is investment advice, nothing is released to users, and the project makes no claim of outperformance.

## How it works, in one picture

```mermaid
flowchart LR
    A[AI reads every document] --> B[Point-in-time store]
    B --> C[Trained model scores and ranks]
    C --> D[Risk policy]
    D --> E{Human approves}
    E --> F[(Append-only ledger)]
    F --> G[Independent harness scores every draft]
    H[AI watches data, model and open recommendations] --> I{Human disposes of alerts}
    G --> J{Human promotes or retires models}
    J --> C
```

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
| 02 | [Ontology](docs/02-ontology.md) | The 19 things that exist and how they relate | Reviewed |
| 03 | [Problem statement](docs/03-problem-statement.md) | Who has the problem; success criteria; non-claims | Draft |
| 04 | [Scope](docs/04-scope.md) | In, out, v0, regulatory boundary | Draft |
| 05 | [Architecture](docs/05-architecture.md) | Components, human gates, orchestration, security | Draft |
| 06 | [Project plan](docs/06-project-plan.md) | Phases, backlog, risks | Draft |
| 07 | [Traceability](docs/07-traceability.md) | Invariant → primitive → component → backlog | Draft |
| – | [Open questions](docs/open-questions.md) | Decisions needed, unverified claims, tensions | Living |

### Decision records

| ADR | Decision | Status |
|---|---|---|
| [0001](docs/adr/0001-review-outcomes-01-02.md) | Review outcomes for 01 and 02 | Accepted |
| [0002](docs/adr/0002-language-python.md) | Python | Proposed |
| [0003](docs/adr/0003-storage-postgresql.md) | PostgreSQL plus content-addressed objects | Proposed |
| [0004](docs/adr/0004-orchestration.md) | A workflow orchestrator, no agent loop | Proposed |
| [0005](docs/adr/0005-model-provider.md) | Claude behind a thin interface, for reading and watching | Proposed |
| [0006](docs/adr/0006-data-sources.md) | Licensed point-in-time history plus forward collection; **the reasoning on historical data** | Proposed |
| [0007](docs/adr/0007-hosting.md) | An always-on managed host | Proposed |
| [0008](docs/adr/0008-ai-central-mlops.md) | AI at the centre, with human gates | Accepted |
| [0009](docs/adr/0009-ml-tooling.md) | ML libraries; our own registry as the record | Proposed |

## Core ideas

- A decision may use only what was knowable at the time. That includes the labels a model is trained on.
- Generative models read. A frozen, versioned model scores. Code computes every number.
- No model has authority. A human promotes each model, approves each recommendation and disposes of each alert.
- A recommendation is immutable. Its benchmark, horizon and cost assumption are fixed in advance.
- Every draft is scored by code that did not produce it, with no exceptions.
- History trains and selects models. Only the forward record proves anything.
- The product is a record that can be audited, not a promise of returns.

## Repository

- [CONTRIBUTING.md](CONTRIBUTING.md): how to propose changes.
- [CLAUDE.md](CLAUDE.md): standing rules for AI coding sessions, and the prompt log.
- `.env.example`: copy to `.env`. Never commit `.env`.

## Licence

[MIT](LICENSE).
