# Contributing

Thank you for looking. This project is built documentation first, and the docs govern the code. Please read this page before you open an issue or a pull request.

The owner will add further contribution and git rules. They will land here and in [doc 09 §12](docs/09-engineering-conventions.md#12-git).

## Contents

- [Before you start](#before-you-start)
- [Ways to contribute](#ways-to-contribute)
- [How a change moves](#how-a-change-moves)
- [Ground rules](#ground-rules)
- [Changing a doc](#changing-a-doc)
- [Proposing a decision](#proposing-a-decision)
- [Changing code](#changing-code)
- [Commits and pull requests](#commits-and-pull-requests)
- [Review](#review)
- [The storyboard](#the-storyboard)
- [Working with AI sessions](#working-with-ai-sessions)
- [What will be declined](#what-will-be-declined)
- [Security and secrets](#security-and-secrets)
- [Conduct](#conduct)
- [Licence](#licence)

## Before you start

1. Read [README.md](README.md), then the docs in order. Each doc relies only on the ones before it.
2. Read [open questions](docs/open-questions.md). It lists what is undecided, unverified or in tension.
3. Know the stage. The project is in its documentation phase. There is no application code, and the stack decisions are proposals.

## Ways to contribute

| You want to | Do this | Useful now? |
|---|---|---|
| Raise a need as a user | Open an issue. Say who you are to the product (reader, analyst, adviser, buyer, auditor) and what you need, in your own words. | Yes |
| Correct a doc | Open a pull request that changes that doc | Yes |
| Verify a source | Read a claim listed under "Unverified claims" at its primary source. Report what you found, with a quote and the date. | Yes |
| Challenge a decision | Open an issue against the ADR. Option tables marked as judgements are open to challenge. | Yes |
| Propose a decision | Open a pull request with a new ADR, status Proposed | Yes |
| Write code | Not open yet. See [Changing code](#changing-code). | No |

## How a change moves

```mermaid
flowchart LR
    I[Issue or other channel] --> IN[Intake record<br/>in the user's words]
    IN --> ST[Draft story]
    ST --> OC{Owner confirms}
    OC --> SP[Sprint]
    SP --> B[Branch]
    B --> PR[Pull request]
    PR --> CK{Checks and review<br/>by risk tier}
    CK -- fails --> B
    CK -- passes --> M[Merge]
```

A need is recorded first, then turned into a story with acceptance criteria. Work starts only on a story the owner has confirmed and placed in a sprint. [Doc 08](docs/08-delivery-loop.md) defines each step. A doc correction can skip the story and go straight to a pull request.

## Ground rules

1. **Docs govern code.** A change that conflicts with `/docs` is wrong until the doc is changed first.
2. **01 and 02 change only through an accepted ADR.**
3. **Label every statement** in a doc as Invariant, Finding, Assumption or Open question.
4. **Cite findings** with a URL and access date. Prefer primary sources. Mark anything unverified.
5. **Trace your work.** A pull request names the invariants (`INV-…`), primitives (`PRIM-…`) and backlog items (`BL-…`) it touches.
6. **Use the project's words.** The glossary is in [doc 02 §7](docs/02-ontology.md#7-glossary). Terms it deletes, such as "prediction" and "alpha", are not used.
7. **Plain language.** Short sentences. Tables for structured content. Mermaid for diagrams. No marketing language.
8. **No secrets and no licensed data**, ever. See [Security and secrets](#security-and-secrets).

## Changing a doc

| Step | Detail |
|---|---|
| 1. One document per commit | A change to three docs is three commits |
| 2. Check every later doc | Docs are numbered in reading order. A change to 04 can break 05 to 09. |
| 3. Update traceability | [Doc 07](docs/07-traceability.md) must still trace after your change |
| 4. Keep the status line true | Each doc opens with its status, the date it was last updated and what it depends on |
| 5. Cite only IDs that exist | A new ID is defined once, in its home doc |
| 6. Run the docs check | `python .claude/skills/dl-validate/scripts/check_docs.py` |
| 7. Put what you could not resolve in open questions | Do not leave it silent |

The docs check verifies cited IDs, relative links and ADR statuses. It does not judge whether a claim is true. That is the reviewer's job.

## Proposing a decision

A decision that changes the stack, a rule or docs 01 and 02 is an Architecture Decision Record.

- File: `docs/adr/NNNN-short-title.md`, with the next free number.
- Sections: Status, Context, Options considered, Decision, Consequences.
- Status is **Proposed** until the owner accepts or rejects it. Only the owner changes it.
- Say plainly which statements are findings with a source and which are judgements.
- When an ADR is accepted, the docs it changes are edited in separate commits, one per document.
- Add the ADR to the table in the README.

No one signs up for a vendor, pulls data or spends on model calls on the strength of a Proposed ADR.

## Changing code

Code contributions open when three things are true: the stack ADR the change relies on is accepted, the repository skeleton and CI exist (backlog item BL-101), and the story is in a sprint.

When they do, [doc 09](docs/09-engineering-conventions.md) is the rulebook. The rules broken most easily:

| Rule | In code this means |
|---|---|
| Point-in-time (INV-010) | Every read takes `as_of`. There is no "latest" default. |
| Insert-only (INV-010, INV-021) | No update or delete on records. A correction is a new record. |
| Independent evaluation (INV-024) | Evaluation never imports generation |
| Code computes (INV-020) | No number in an output comes from an LLM |
| No authority for models (INV-027) | No code path approves, issues, promotes or changes a rule |
| No agent loop (ADR-0008) | An LLM step is one call with a fixed prompt and schema, and no tools |

Acceptance tests are written from the story before the code, by someone who does not write the code. A failing check is never weakened, skipped or rerun until it passes.

## Commits and pull requests

| Rule | Example |
|---|---|
| A prefix, then an imperative subject | `docs: add 03 problem statement` |
| Prefixes: `docs`, `feat`, `fix`, `test`, `chore`, `adr` | `adr: 0010 propose the delivery loop` |
| One logical change per commit; one document per commit for docs | – |
| One story, one branch, one pull request | `story/ST-104-as-of-reads` |
| Name the story in a code commit | `feat: add as_of reads (ST-104)` |
| Never force-push `main`; never skip hooks | – |

A pull request says:

```text
What changed:
Why (story, issue or doc):
IDs touched (INV, PRIM, BL, ADR):
Risk tier (High, Medium or Low) and why:
How it was checked:
What was not checked:
```

## Review

Review depends on what a change touches, not on its size ([doc 08 §5](docs/08-delivery-loop.md#5-risk-tiers-and-review)).

| Tier | Touches | Needs |
|---|---|---|
| High | A human gate, a rule or threshold, the ledger, evaluation, access control, a licence, a public claim, docs 01 or 02, CI settings, or `.claude/` | Checks, an independent review, and the owner reads the change |
| Medium | New behaviour or a schema | Checks, an independent review, and the owner's approval of the summary |
| Low | Read-only reports and manual checks | Checks |

The tiers are a proposal until ADR-0010 is accepted. Today the owner reviews every change.

## The storyboard

User needs, epics and stories live in a workbook on the owner's machine. Its rows are exported to [storyboard/](storyboard/README.md) as CSV.

- Read the export freely. Cite rows by ID (`IN-…`, `EP-…`, `ST-…`, `DL-…`).
- Do not edit the CSV files. They are generated, and the next export overwrites them.
- To add a need, open an issue. A maintainer logs it as an intake record in your words. Do not include anything personal or confidential: the export is public.
- A product story mirrors one backlog item in [doc 06](docs/06-project-plan.md). A new item is added to doc 06 first.

## Working with AI sessions

Much of this repository is written by AI coding sessions under the owner's direction.

- [CLAUDE.md](CLAUDE.md) holds the standing rules for a session and a log of every prompt the owner gives.
- [.claude/](.claude/) holds one skill per delivery stage, path rules, and the state and memory files a session reads first.
- A session proposes and does the work. It does not accept an ADR, confirm a story, approve a sprint or review its own change.
- A change under `.claude/` or to `CLAUDE.md` is High tier.

If you use an AI tool to prepare a contribution, you are responsible for it. Check every citation it gives you at the source.

## What will be declined

| Request | Why |
|---|---|
| Order execution, brokerage, portfolios, position sizing | Out of scope ([doc 04 §2](docs/04-scope.md#2-out-of-scope)) |
| Personal advice or any user financial profile | The system is not personalised (RB-3) |
| Derivatives, shorting, intraday, other asset classes | Out of scope |
| A backtest presented as performance | Only scored ledger records count (RB-4) |
| An LLM that scores, ranks or decides | No model has authority (INV-027) |
| A path that sends a recommendation outside the project | v0 is paper only (RB-1) |
| Licensed data, or a model trained on it | Never committed (RB-6) |

Such requests are still worth raising as issues. They are logged and answered with the rule that forbids them.

## Security and secrets

- Never commit `.env`, a key, a token, licensed vendor data or a model artefact trained on it.
- Keep `.env.example` in step with any new variable. It holds names, never values.
- If you find a secret in the history or a security problem, do not open a public issue. Use GitHub's private vulnerability reporting for this repository, or contact the repository owner privately.

## Conduct

Be precise and civil. Criticise claims, not people. Say what you checked and what you did not.

## Licence

Contributions are accepted under the [MIT licence](LICENSE). By contributing you confirm that you have the right to do so.
