# ADR-0012 · Data schema and repository layout

Status: **Accepted** (owner, 2026-12-07, prompt #30) · Date: 2026-12-07 · Asked for by the owner (CLAUDE.md prompt log, #22). Builds on the primitives of doc 02 §5, the components of doc 05 §1.3 and the data rules of doc 09 §5.

This is a logical design. It holds no SQL and no code. It is the input to BL-101 (layout) and BL-102 (the first tables). The branch `dev-nm` also proposes an ADR-0011 (issue #3); that ADR renumbers when it merges.

## Context

- Three stores must be insert-only by database permission, and the two sides (generation and evaluation) meet only in the database under separate roles (E-03, E-30, E-31).
- Every observation has two clocks (`event_at`, `knowable_at`). Every read takes `as_of` (E-33).
- ADR-0003 (PostgreSQL) and ADR-0002 (three packages) are Accepted (2026-12-07). This design rests on both. If either is reopened, this one changes.
- The tools are fixed by ADR-0011 (Accepted).

## Options considered

| Decision | Options | Chosen because |
|---|---|---|
| Where state changes live | (a) A status column that is updated. (b) Append-only event tables; the current state is the latest event. | (b). An update breaks E-30. Every stage change, approval and disposition is then a row with its actor and time. |
| How stores are separated | (a) One schema, rules by convention. (b) One PostgreSQL schema per store, with a role per side. | (b). Permissions are set per schema and per role (E-31). |
| Rule versions | (a) A table per rule kind. (b) One `rule_version` table with a `kind` column and the rule as structured data. | (b). Universe, benchmark, cost model and risk policy share one lifecycle: proposed, active, retired (doc 02 §5). |
| Repository | (a) Three repositories. (b) One repository, three packages, one `src` layout each. | (b), as ADR-0002 and E-01 decide. |

These are judgements, not sourced findings.

## Decision

### D1 · Five schemas, one per store

| Schema | Store | Holds | Who may write |
|---|---|---|---|
| `pit` | Point-in-time store (C-02) | Source documents, issuers, instruments, observations, universe snapshots | Generation role, insert only |
| `registry` | Rules, trials, models, runs (C-04, C-12) | Actors, rule versions, hypotheses, trials, runs, model versions, stage events | Generation role inserts runs and trials. Only the gate role inserts stage events and rule activations (E-06). |
| `ledger` | Recommendation ledger (C-10) | Recommendations, claims, evidence links, risk assessments, approval events | Generation role inserts drafts. Only the gate role inserts approval events. |
| `evaluation` | Evaluation store (C-11) | Outcomes | Evaluation role, insert only. It reads the other schemas and writes to none of them. |
| `ops` | Alert queue and logs (C-13, C-17) | LLM calls, spend, alerts, alert events | Monitor inserts alerts. Only the gate role inserts alert events. |

### D2 · Columns every record table carries

| Column | Meaning |
|---|---|
| `id` | Internal ID. Never a ticker or a name (E-34). |
| `recorded_at` | When we wrote the row. UTC, with time zone (E-20). |
| `run_id` | The run that wrote it (INV-025). |
| `supersedes_id` | Empty, or the row this one corrects. Nothing is updated or deleted (E-30). |

Money and returns are exact decimals (E-23). Times are UTC.

### D3 · Tables

`pit`

| Table | Key columns | Primitive |
|---|---|---|
| `source_document` | `content_hash` (key), `origin`, `published_at`, `retrieved_at`, `media_type`, `byte_size`, `admission_status`. The bytes sit in the object store, named by the hash (E-37). | PRIM-002 |
| `issuer` | `issuer_id`, `legal_name`; with `issuer_identifier` (`scheme`, `value`, `valid_from`, `valid_to`) | PRIM-003 |
| `instrument` | `instrument_id`, `issuer_id`, `venue`, `type`, `currency`, `listed_on`, `delisted_on`; with `instrument_ticker` (`ticker`, `valid_from`, `valid_to`) | PRIM-004 |
| `observation` | `subject_kind`, `subject_id`, `field`, `value_num`, `value_text`, `unit`, `event_at`, `knowable_at`, `source_document_hash`, `class` (transcribed, judgement or reported), `model_version_id`, `source_span`, `bias_flag` | PRIM-001 |
| `universe_member` | `universe_rule_version_id`, `as_of`, `instrument_id`. Built by code for a date; includes names that later delisted (E-35). | PRIM-005 |

`registry`

| Table | Key columns | Primitive |
|---|---|---|
| `actor` | `name`, `role` (approver, promoter, disposer, admin), `valid_from`, `valid_to` | PRIM-015 |
| `rule_version` | `kind` (universe, benchmark, cost_model, risk_policy), `market`, `version`, `body`, `effective_from`, `author_actor_id`. Activation is a row in `rule_event`. | PRIM-005, 006, 014, 017 |
| `horizon` | The registered set of horizons (E-25) | – |
| `hypothesis` | `statement`, `signal_or_model`, `horizon`, `market`, `test`, `threshold`, `registered_at`, `author_actor_id` | PRIM-007 |
| `trial` | `hypothesis_id`, `kind` (training, validation, backtest), `registered_at`, `result`. The count is the count of rows (INV-012). | PRIM-007 |
| `run` | `pipeline`, `code_version`, `as_of`, `seed`, `started_at`, `ended_at`, `status`, `input_snapshot` | PRIM-010 |
| `model_version` | `kind`, `provider` and `model_id` (generative), or `artefact_hash`, `training_run_id`, `data_snapshot`, `label_definition`, `validation_report` (predictive); `training_cutoff` (required) | PRIM-009 |
| `model_stage_event` | `model_version_id`, `stage`, `promoter_actor_id`, `evidence`, `at` | PRIM-009, 015 |

`ledger`

| Table | Key columns | Primitive |
|---|---|---|
| `recommendation` | `instrument_id`, `direction`, `track` (live or shadow), `issued_at`, `horizon`, `benchmark_rule_version_id`, `cost_model_rule_version_id`, `universe_rule_version_id`, `model_version_id`, `risk_assessment_id`, `prev_hash`, `row_hash` | PRIM-012 |
| `claim` | `recommendation_id`, `position`, `text`, `kind` (fact, computed, judgement), `computed_fields` | PRIM-016 |
| `evidence_link` | `claim_id`, `observation_id`, `relation`, `source_span` | PRIM-011 |
| `risk_assessment` | `recommendation_id`, `risk_policy_rule_version_id`, `measured`, `result`, `computed_at` | PRIM-018 |
| `approval_event` | `recommendation_id`, `decision`, `approver_actor_id`, `at` | PRIM-012, 015 |

`evaluation`

| Table | Key columns | Primitive |
|---|---|---|
| `outcome` | `recommendation_id`, `evaluated_at`, `gross_return`, `cost`, `benchmark_return`, `net_excess_return`, `evaluation_version` | PRIM-013 |

`ops`

| Table | Key columns | Primitive |
|---|---|---|
| `llm_call` | `run_id`, `model_version_id`, `prompt_version`, `raw_output`, `tokens`, `cost`, `attempt` (E-46) | PRIM-010 |
| `alert` | `subject`, `watcher`, `kind`, `severity`, `evidence`, `raised_at` | PRIM-019 |
| `alert_event` | `alert_id`, `state`, `disposer_actor_id`, `disposition`, `at` | PRIM-019, 015 |

```mermaid
erDiagram
    SOURCE_DOCUMENT ||--o{ OBSERVATION : "supports"
    ISSUER ||--o{ INSTRUMENT : "issues"
    INSTRUMENT ||--o{ OBSERVATION : "subject of"
    RUN ||--o{ OBSERVATION : "wrote"
    MODEL_VERSION ||--o{ MODEL_STAGE_EVENT : "moves through"
    MODEL_VERSION ||--o{ RECOMMENDATION : "scored by"
    RULE_VERSION ||--o{ RECOMMENDATION : "fixed at issue"
    INSTRUMENT ||--o{ RECOMMENDATION : "about"
    RECOMMENDATION ||--o{ CLAIM : "contains"
    CLAIM ||--o{ EVIDENCE_LINK : "backed by"
    OBSERVATION ||--o{ EVIDENCE_LINK : "cited in"
    RECOMMENDATION ||--|| RISK_ASSESSMENT : "checked by"
    RECOMMENDATION ||--o{ APPROVAL_EVENT : "decided by"
    RECOMMENDATION ||--o{ OUTCOME : "scored as"
    ACTOR ||--o{ APPROVAL_EVENT : "makes"
    ACTOR ||--o{ MODEL_STAGE_EVENT : "makes"
```

### D4 · Roles

| Role | May | May not |
|---|---|---|
| `generation` | Insert in `pit`, `ops`, and into `registry` and `ledger` as D1 says | Update or delete anything. Write to `evaluation`. |
| `evaluation` | Read everything. Insert in `evaluation`. | Write anywhere else |
| `gate` | Insert stage, approval, rule-activation and alert events, each with a named actor | Insert anything else |
| `reader` | Read views of `ledger` and `evaluation` for the user surface | Read `pit` raw rows or write |

### D5 · Migrations

Numbered files under `migrations/`, one folder per schema. A migration adds. It never rewrites or drops recorded data (E-05, E-32).

### D6 · Repository layout

```text
market-mind/
├── packages/
│   ├── generation/                 # installable; E-01
│   │   ├── src/mm_generation/
│   │   │   ├── collectors/         # C-01
│   │   │   ├── admission/          # C-18
│   │   │   ├── ingestion/          # C-03: LLM steps, one call each
│   │   │   ├── llm/                # the one provider interface (ADR-0005)
│   │   │   ├── features/           # C-05
│   │   │   ├── training/           # C-15
│   │   │   ├── scoring/            # C-06
│   │   │   ├── risk/               # C-07
│   │   │   ├── drafting/           # C-08
│   │   │   ├── monitor/            # C-13
│   │   │   └── gates/              # gate commands (open point 1)
│   │   └── tests/                  # unit tests beside the code (E-67)
│   ├── evaluation/
│   │   ├── src/mm_evaluation/      # C-11: harness, baselines, validation
│   │   └── tests/
│   └── returns/                    # the shared returns library; evaluation owns it
│       ├── src/mm_returns/
│       └── tests/
├── migrations/                     # D5: pit/ registry/ ledger/ evaluation/ ops/
├── prompts/                        # versioned prompt and output-schema files (E-05)
├── pipelines/                      # one entry point per pipeline; takes as_of (E-04)
├── tests/
│   ├── invariants/                 # leak, insert-only, import, cutoff, boundary (E-62)
│   └── integration/
├── docs/                           # as today
├── storyboard/                     # as today: the committed export
├── .claude/                        # as today
├── .github/                        # as today; the checks workflow joins it with BL-101
├── data/                           # ignored by git; never committed (E-103)
├── pyproject.toml                  # tool settings: Ruff, mypy, pytest (ADR-0011)
├── .importlinter                   # the contracts of E-01 and E-02
├── .pre-commit-config.yaml         # the hooks (ADR-0011 D6)
├── .gitleaks.toml                  # secret scan settings (ADR-0011 D5)
└── .env.example                    # names only
```

The package names `mm_generation`, `mm_evaluation` and `mm_returns` are proposals.

## Open points

| # | Point | Why open |
|---|---|---|
| 1 | Where the gate commands live. They write approvals and stage changes (E-06), and they read the harness's evidence. Under `generation` they sit on the generating side of INV-024. | Needs the owner's reading of INV-024 and E-06. A fourth package would need a change to ADR-0002. |
| 2 | Physical choices: column types, indexes, partitioning, the hash-chain algorithm for the ledger | Wait for ADR-0003 and BL-102 |
| 3 | A trading calendar table per venue (doc 05 §3) | Not needed for the first slice |
| 4 | How `value_num` and `value_text` are split, and whether a typed value table is better | Settle with the first real data (ADR-0006) |

## Consequences

- BL-101 can create the layout and wire the import contracts. BL-102 can write the `pit` migration against D3.
- The owner accepted this design (Q-18). Its open points stay open, and open point 1 (where the gate commands live) must be settled before ST-105.
- A change to D1, D3 or D4 is High tier. It touches a human gate or an access rule.
- The user-facing surface reads only through the `reader` role, so no profile field can arrive by that route (E-38).

## What does not change

The invariants, the primitives of doc 02, the four gates, and doc 09's rules. This ADR places them. It adds none.
