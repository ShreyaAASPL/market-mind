# Project kickoff: AI stock recommendation system (documentation first)

You are starting a new project in an empty repository. In this session you
write the founding documentation and nothing else: no application code, no
vendor sign-ups, no data pulls. These docs will govern every later coding
session, so precision matters more than volume.

## Inputs from the team
Anything still in brackets is undecided. Docs 01 and 02 do not depend on
these. Ask me about any blanks before starting doc 03.
- Market(s): [India / US / both]
- Primary user: [retail investors / registered analysts or advisers using it as a tool / our own capital]
- Recommendation horizon: [e.g. 3-12 months]
- Regulatory posture: [registered entity / partner with one / undecided]
- Team and roles: [ ]
- Constraints: [cloud, budget, languages, PM tool]

## How to reason
Build from first principles in a strict order of derivation:
what is always true -> what exists -> what problem we solve -> what is in
and out -> how we build it. Each document may rely only on the ones before
it. If a later document needs something an earlier one does not support,
fix the earlier one first and tell me.

Keep four kinds of statement separate everywhere, and label each one:
- Invariant: true regardless of era, market or technology. If it could be
  false next year, it is not an invariant.
- Finding: empirical, sourced, dated. May be overturned.
- Assumption: ours. State the observation that would refute it.
- Open question: undecided. Name who decides.

Verify facts with web search. Prefer primary sources (regulators, exchanges,
the papers themselves) and cite URL plus access date. Never state a
regulatory or empirical claim from memory alone. Mark anything unverified.

## Documents to write (in /docs)

### 01-epistemics.md: what we know
- Historical context: what has held across centuries of securities markets,
  not only recent ML practice.
- Invariants in three groups: of markets; of inference and measurement; of
  this system (laws we impose on ourselves).
- For each: ID (INV-001...), statement, why it always holds, design
  consequence, how the system enforces it or detects a violation.
- Then Findings, Assumptions, Open questions.

Seeds to test, refine or reject (do not accept them on my word):
- A decision may use only what was knowable at that moment (point-in-time).
- A recommendation means nothing without a benchmark, horizon and cost
  assumption fixed in advance.
- The more hypotheses tried, the more false discoveries. Every trial counts.
- Dead and delisted securities belong in the universe (survivorship).
- Costs are certain; returns are not.
- Public information loses value as it spreads.
- Language models read; deterministic code computes. No number in an output
  comes from model arithmetic.
- A model cannot be evaluated on dates inside its training data.
- Every recommendation is immutable, timestamped, versioned, and has an
  accountable human.

Leads for Findings (verify each at source before relying on it):
- Lopez-Lira et al., "The Memorization Problem", arXiv:2504.14765
- FINSABER, arXiv:2505.07078
- StockBench, arXiv:2510.02209
- AlphaAgent, arXiv:2502.16789
- SEBI guidelines for Research Analysts and Investment Advisers (circular of
  8 Jan 2025) and the status of SEBI's AI/ML guidelines
- SEC Marketing Rule and "AI-washing" enforcement actions

### 02-ontology.md: what exists
- Derive it from 01. Primitives, not vocabulary.
- Name the base unit of record and justify the choice.
  Output-side candidate: Recommendation (everything else exists to produce,
  justify or score one).
  Input-side candidate: Observation (a fact carrying both its event time and
  the time we could first have known it).
- Other candidates: Issuer, Instrument, Source Document, Signal, Hypothesis,
  Evidence Link, Universe, Benchmark, Outcome, Model Version, Run.
- For each primitive: ID (PRIM-001...), definition, identity rule (what makes
  two the same), required attributes, lifecycle states, relationships, the
  invariants that bind it, and its system of record.
- Systems of record: external (exchanges, filings, corporate actions, prices)
  and internal (the recommendation ledger). State which is authoritative for
  what.
- A taxonomy built on the primitives, plus a short glossary in which every
  term maps to a primitive or is deleted.

**Checkpoint.** Stop here. Summarise 01 and 02 in under 200 words, list your
questions and any blank inputs, and wait for my review before continuing.

### 03-problem-statement.md
Who has the problem, what they do today, why that fails, what we deliver.
Success criteria must be measurable and able to fail. List explicit
non-claims (for example, we do not promise outperformance).

### 04-scope.md
In scope, out of scope, non-goals, v0 versus later. Every in-scope item
traces to 03. State the regulatory boundary for the chosen market and user.

### 05-architecture.md
- Components and data flow. Each component cites the invariants and
  primitives it serves.
- Must include: point-in-time store, extraction layer, ranking, risk layer,
  append-only recommendation ledger, an evaluation harness independent of
  the code that generates recommendations, and a human approval gate.
- Orchestration: describe scheduled deterministic pipelines and LLM/agent
  steps separately. Cover idempotency, replay, retries, cost limits, and
  what gets logged.
- Security and access control.

### /docs/adr/
One Architecture Decision Record per stack choice (language, storage,
orchestration, model providers, data vendors, hosting): context, options
considered, decision, consequences. Favour boring, well-supported tools a
small team can run. Mark each as Proposed until I approve it.

### 06-project-plan.md
- Phases with exit criteria that can be tested. Default order: docs -> data
  and point-in-time store -> evaluation harness with naive baselines ->
  first signal family -> forward paper trading -> user surface.
- Backlog as issues: title, description, acceptance check, dependencies.
- Risk register, definition of done, and how docs change (01 and 02 change
  only through an ADR).

### 07-traceability.md
A matrix: invariant -> primitives -> components -> backlog items. Flag
anything that does not trace.

### At the repo root
- README.md: what this is and the reading order.
- CLAUDE.md: the invariants as standing rules for future sessions, repo
  conventions, and an instruction to read /docs before writing code.

## Working rules
- Plain language and short sentences. Tables for invariants and primitives.
  No marketing language.
- One commit per document with a descriptive message.
- End with a self-review. Put contradictions, undefined terms, untraced
  items and unverified claims in docs/open-questions.md.
- Finish by telling me what you would build first and why. Do not build it.

Begin now: scaffold the repo, then write 01-epistemics.md.