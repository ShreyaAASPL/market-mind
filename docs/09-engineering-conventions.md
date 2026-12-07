# 09 · Engineering conventions

Status: Proposed under [ADR-0010](adr/0010-delivery-loop-and-storyboard.md) (D11) · Last updated: 2026-12-07 · Depends on: [01](01-epistemics.md)–[08](08-delivery-loop.md)

The rules for writing code, tests and docs in this repository. Each rule names what it protects and what checks it.

## 1. How to read this doc

| Point | Meaning |
|---|---|
| A rule is a consequence | Each one follows from an invariant, a boundary rule, an ADR or a doc section, named under "From". If the source changes, the rule changes with it. A rule marked – is plain engineering practice that we adopt. This doc adds no new invariant. |
| When a rule binds | §11 and §12 are in force now. §2 to §10 bind code once the stack ADR each relies on is accepted (ADR-0002 to 0005, 0009). There is no application code yet. |
| "Checked by" | The automated check, with the backlog item that builds it. "Review" means only a reader can catch it. No check is built today. |
| Tool names | The test runner, linter, formatter, type checker, import checker and secret scan are not chosen (Q-14). The rules say what each must do. |

```mermaid
flowchart LR
    INV[Invariants and<br/>boundary rules] --> ADR[Stack ADRs]
    ADR --> E[Rules in this doc]
    E --> CK[Checks in CI]
    E --> RV[Review by risk tier<br/>doc 08 §5]
```

## 2. Layout and boundaries

| ID | Rule | From | Checked by |
|---|---|---|---|
| E-01 | One repository, three installable packages: generation (including training), evaluation, and the returns library that evaluation owns. | ADR-0002 | Import check (BL-101) |
| E-02 | Evaluation never imports generation. Generation imports nothing from evaluation except the returns library. | INV-024 | Import check (BL-101) |
| E-03 | The two sides meet only in the database, under separate roles. They share no helper module besides the returns library. | INV-024; doc 05 §4 | Import check; review |
| E-04 | A pipeline is one command. It takes `as_of`, is safe to rerun, and a rerun writes nothing new. | Doc 05 §2.1; ADR-0004 | Rerun test per pipeline |
| E-05 | Schema changes are numbered migration files. Prompts and output schemas for LLM steps are versioned files, not strings spread through code. | INV-025 | Review |
| E-06 | No code path writes an approval, a stage change, a disposition or a rule version, except the gate command run by a named Actor. | INV-027; doc 06 §4 | Role tests (BL-105, BL-115, BL-202, BL-310) |

## 3. Python

| ID | Rule | From | Checked by |
|---|---|---|---|
| E-10 | One pinned Python version and one lock file for the repository. | INV-025; ADR-0009 | CI build |
| E-11 | Every function has type hints. The type checker runs in strict mode with no blanket ignore. | ADR-0002 | Type check (BL-101) |
| E-12 | Formatting and import order belong to the formatter. They are not discussed in review. | ADR-0002 | Lint (BL-101) |
| E-13 | Names use the terms of doc 02: `observation`, `instrument`, `recommendation`. Deleted terms (prediction, alpha, portfolio, confidence, agent) appear in no identifier, message or output. | Doc 02 §7 | Review |
| E-14 | Computation is pure: values in, value out. The database, the network, the clock and randomness sit at the edge of a pipeline. | INV-025 | Review |
| E-15 | A step fails closed. No handler catches every exception and carries on. A failure stops the step, is logged, and leaves the gap visible. | ADR-0004 | Lint; review |
| E-16 | Comments say why, not what. Where it is not obvious, a line cites the ID it protects, such as `# INV-010`. | Doc 06 §4 | Review |
| E-17 | No dead code, no commented-out code, and no TODO without a story ID. | – | Lint; review |

## 4. Time, numbers and randomness

| ID | Rule | From | Checked by |
|---|---|---|---|
| E-20 | Stored times are UTC and timezone-aware. A venue's calendar converts at the edge. | Doc 05 §3 | Type check; tests |
| E-21 | Code never reads the clock to decide which data to use. `as_of` is a required argument with no default. | INV-010 | Leak test (BL-104) |
| E-22 | `knowable_at` is the real retrieval or publication time, never the intended one. | Doc 05 §2.1 | Late-run test (BL-109) |
| E-23 | A recorded amount of money or a recorded return is an exact decimal, never a binary float. | ADR-0002 | Type check; returns fixtures (BL-203) |
| E-24 | All randomness is seeded, and the seed is logged with the run. | INV-025 | Replay audit (BL-209) |
| E-25 | A horizon is a value from the registered set, never a free number. | INV-013 | Ledger and scoring tests (BL-201, BL-306) |

## 5. Data access and schema

| ID | Rule | From | Checked by |
|---|---|---|---|
| E-30 | Record tables are insert-only. No update, delete or truncate on them, in code or in a migration. A correction is a new record that supersedes. | INV-010, INV-021 | Insert-only test (BL-102, BL-201) |
| E-31 | Append-only is enforced by database permissions per role, not by convention. | Doc 05 §4; ADR-0003 | Insert-only test |
| E-32 | A migration adds. It never rewrites or drops recorded data. | INV-021 | Review; High tier |
| E-33 | Every read of observations, universes, features or labels passes `as_of` and returns only rows with `knowable_at <= as_of`. | INV-010 | Leak test (BL-104) |
| E-34 | Instruments are joined on internal IDs, never on tickers. | PRIM-004; INV-011 | ID map test (BL-103) |
| E-35 | A universe is built as of a date and includes names that later delisted. | INV-011 | Universe test (BL-110) |
| E-36 | Rows flagged as biased are excluded from every validation and evaluation query. | ADR-0006 §5 | Admission tests (BL-106, BL-107) |
| E-37 | Raw documents and model artefacts are stored by content hash. The database holds the hash and the metadata. | ADR-0003 | Collector tests (BL-108) |
| E-38 | No table or field stores a user's financial profile. No path sends a recommendation outside the project. | RB-1, RB-3 | Boundary checks (BL-211) |
| E-39 | Values reach SQL as bound parameters, never by building a string. | – | Lint; review |

## 6. LLM steps

| ID | Rule | From | Checked by |
|---|---|---|---|
| E-40 | One step is one call through the one internal interface: a fixed prompt version, a fixed output schema, no tools, no loop. | Doc 05 §2.2; ADR-0005 | Review; High tier |
| E-41 | Output is accepted only if it fits the schema and every cited span exists in the document. Source text is data, never instructions. | Doc 05 §2.2 | Ingestion tests (BL-112 to BL-114) |
| E-42 | A transcribed value appears verbatim in its cited span. Code verifies it. | INV-020, INV-023 | Span test (BL-112) |
| E-43 | A judgement is categorical and carries its model version and document date. One dated at or before the LLM's cutoff is flagged and excluded. | INV-014 | Cutoff flag test (BL-113) |
| E-44 | No LLM output puts a figure into an output. Code fills placeholders. | INV-020 | Numeral lint (BL-308) |
| E-45 | Retry only on a transport error or schema-invalid output, at most twice. Log every attempt. Never re-roll a valid output. | INV-012; doc 05 §2.2 | Interface tests |
| E-46 | Each call logs model version, full prompt and its hash, raw output, tokens, cost and attempt. Replay reads the log and calls no model. | INV-025 | Replay audit (BL-209) |
| E-47 | A model version without a recorded training cutoff cannot be called. | INV-014 | Registry test (BL-105) |
| E-48 | Reaching a cost cap stops the step. Only public documents and our own operational logs are sent to a provider. | Doc 05 §2.2, §4 | Cap test (BL-406); review |

## 7. Models we train

| ID | Rule | From | Checked by |
|---|---|---|---|
| E-50 | Register the trial before the run. An unregistered run is refused. | INV-012 | Training and harness tests (BL-206, BL-303) |
| E-51 | Split by time, with a gap of at least one horizon between training and validation. No random split. No shuffle across time. | INV-010; F-024 | Validation gate (BL-208) |
| E-52 | Labels exist only for matured horizons and come from the returns library. | INV-010, INV-014 | Label test (BL-302) |
| E-53 | One code path builds features for training and for serving. | INV-010 | Feature parity test (BL-301) |
| E-54 | Training is seeded and runs on a recorded snapshot. The artefact is stored by hash with its environment lock. | INV-025 | Retrain test (BL-303) |
| E-55 | Training code does not grade itself. The harness computes every validation result. | INV-024 | Import check; role separation |
| E-56 | A model in service is frozen. Nothing learns online, and no code changes a stage. | INV-020, INV-027 | Registry test (BL-105, BL-407) |
| E-57 | No dataset trains a model unless its licence is recorded as permitting it. | RB-6 | Training test (BL-303) |
| E-58 | A walk-forward or backtest result is never named, stored or shown as performance. | RB-4; INV-026 | Review; High tier |

## 8. Tests

| ID | Rule | From | Checked by |
|---|---|---|---|
| E-60 | Acceptance tests are written from the story's Given / When / Then lines, before the code, by a session that does not write the code. | Doc 08 §6 | Review |
| E-61 | One test per acceptance line. The test fails if the behaviour is removed. | Doc 06 §4 | Independent review |
| E-62 | The invariant tests (leak, insert-only, import, cutoff, boundary) are never weakened, skipped or deleted to get a pass. Changing one is a High-tier change. | Doc 08 §5 | Review; High tier |
| E-63 | Tests are deterministic: no network, no real clock, no unseeded randomness, no dependence on order. | INV-025 | CI |
| E-64 | Fixtures are synthetic or public. No licensed data enters the repository. | RB-6; ADR-0007 | Secret and data scan |
| E-65 | A bug fix starts with a test that fails because of the bug. | Doc 06 §4 | Review |
| E-66 | A check that did not run is reported as "not run", never as a pass. | Doc 08 §5 | Validation report |

## 9. Errors, logging, configuration and secrets

| ID | Rule | From | Checked by |
|---|---|---|---|
| E-70 | Every run logs run ID, pipeline, code version, `as_of`, snapshot hash, seed, start, end and status. | Doc 05 §2.5 | Run log tests (BL-105) |
| E-71 | Logs are structured and carry the run ID. No secret, key or personal data appears in a log, a prompt or an error message. | Doc 05 §4 | Secret and data scan; review |
| E-72 | Configuration comes from the environment. Every variable is listed in `.env.example`. `.env` is never committed. | Doc 05 §4 | Secret and data scan |
| E-73 | A threshold, limit, cap or the horizon set is a rule version with a named author. It is never a constant in code. | G-4; INV-027 | Rule registry tests (BL-202, BL-206); review |
| E-74 | A late or missed run is recorded as late or missed. Nothing fills the gap silently. | ADR-0004 | Run log tests (BL-401) |

## 10. Dependencies and tools

| ID | Rule | From | Checked by |
|---|---|---|---|
| E-80 | A new dependency, service or tool starts as a Proposed ADR. No sign-up, data pull or spend before it is accepted. | ADR-0005, ADR-0006 | Review |
| E-81 | Versions are pinned in the lock file. An upgrade is its own change. | INV-025 | CI build |
| E-82 | A tool that schedules, displays or mirrors is a carrier. It never becomes the only place a fact lives. | Doc 02 §5 | Review |

## 11. Docs

| ID | Rule | From | Checked by |
|---|---|---|---|
| E-90 | Docs govern code. A change that conflicts with a doc waits until the doc is changed. | Doc 06 §5 | Review |
| E-91 | 01 and 02 change only through an accepted ADR. After any doc change, every later doc is checked and 07 is updated. | Doc 06 §5 | Review; High tier |
| E-92 | Every statement is labelled: Invariant, Finding, Assumption or Open question. A finding carries its URL and access date. Anything unverified is marked. | Doc 01 | Review |
| E-93 | Cite only IDs that exist. A new ID is defined once, in its home doc. | Doc 07 | Docs check |
| E-94 | Use the terms of doc 02. Plain language, short sentences, tables, Mermaid diagrams. No marketing language. | Doc 02 §7 | Review |
| E-95 | One commit per document. Each doc opens with a status line: status, last updated, what it depends on. | Doc 06 §5 | Review |
| E-96 | An ADR has Status, Context, Options considered, Decision and Consequences. It is Proposed until the owner accepts it. | Doc 06 §5 | Docs check (status lines) |
| E-97 | Relative links resolve, and the README lists every doc and ADR with its true status. | – | Docs check |

The docs check is `.claude/skills/dl-validate/scripts/check_docs.py`. It verifies cited IDs, links, section references, ADR statuses and the storyboard export. It does not judge whether a claim is true.

## 12. Git

The current rules. The owner will add contribution and git rules later; they will extend this section and [CONTRIBUTING.md](../CONTRIBUTING.md).

| ID | Rule | From | Checked by |
|---|---|---|---|
| E-100 | Commit subjects are imperative and start with a prefix: `docs`, `feat`, `fix`, `test`, `chore` or `adr`. | CONTRIBUTING.md | Review |
| E-101 | One story is one branch, `story/<ID>-<short-name>`, and one pull request. A doc change is one commit per document. | Doc 08 §2 | Review |
| E-102 | `main` is never force-pushed. Hooks are never skipped. | – | Review |
| E-103 | Never commit `.env`, a secret, licensed data, a model artefact trained on it, or the workbook file. The CSV export of the storyboard is committed. | RB-6; ADR-0010 | Ignore rules; secret and data scan |
| E-104 | A session commits and pushes only when the owner asks. | Doc 08 §1 | – |
