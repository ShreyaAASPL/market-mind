---
name: dl-code
description: Stage 4 of the market-mind delivery loop - turn one story that is In sprint into one isolated change, with acceptance tests written first by a separate session. Use this skill whenever the request is to implement, build, code, fix or write tests for a story (ST-nnn or DL-nn), to start work on a sprint item, or to create a branch or pull request for a story. It checks that coding is allowed at all before any code is written, so use it even when the request sounds like "just write the code".
---

# Stage 4 · Code

Read [delivery-loop](../delivery-loop/SKILL.md) first for the shared rules and the helper script.

One story becomes one change. The story's acceptance criteria are the contract. The session writes code to meet the contract and nothing else.

## Preconditions

Check all of them before writing a line. State.md §2.1 shows the current answer. If one fails, stop and say which.

| # | Precondition | Why |
|---|---|---|
| 1 | The story is `In sprint` | The owner approved the sprint. Nothing else authorises work. |
| 2 | Every stack ADR the story relies on is Accepted | The docs govern the code. A Proposed ADR is not a decision. |
| 3 | The repository skeleton and CI exist (ST-101), unless this story is ST-101 | Without CI, "validated" means nothing |
| 4 | Every tool the story needs is Decided or In use in [tools.md](../tool-picker/tools.md) | No sign-up, data pull or spend before its ADR is Accepted |
| 5 | Its dependencies (`Depends on`) are Done | A change built on unfinished work cannot be checked |

Today preconditions 1 to 3 fail for every story. The project is in the documentation phase.

## Steps

```mermaid
flowchart LR
    A[Read the story<br/>and its traces] --> B[In progress]
    B --> C[Acceptance tests<br/>separate session]
    C --> D[Smallest change<br/>that passes]
    D --> E{Checks pass<br/>locally?}
    E -->|no, within budget| D
    E -->|no, budget spent| S[Stop and report]
    E -->|yes| F[In review]
```

1. **Read.** The story row. Then every doc its traces name: the component row in doc 05, the primitives in doc 02, the invariants in doc 01. Read the tests that already guard those invariants. Then read [doc 09](../../../docs/09-engineering-conventions.md): it is the rulebook for the code you are about to write. The rule files in `.claude/rules/` are its summary, loaded as you touch matching files.
2. **Start.** `set` the story's Status to `In progress`. Create the branch `story/<ID>-<short-name>`, for example `story/ST-104-as-of-reads`. One story, one branch, one pull request.
3. **Acceptance tests first, by another session.** Start a fresh session that gets the story and the docs, and not your plan. It writes one test per Given / When / Then line. The coding session does not edit those tests. If a test looks wrong, say so; the test's author or the owner changes it.
4. **Make the smallest change that passes.** Follow doc 09 and the standing rules in CLAUDE.md. The ones broken most easily:

   | Rule | In code this means | Doc 09 |
   |---|---|---|
   | INV-010 | Every query takes `as_of`. No "latest" default. | E-21, E-33 |
   | INV-010, INV-021 | Insert only. A correction is a new record. | E-30, E-32 |
   | INV-024 | Evaluation never imports generation. Returns come from the shared returns library. | E-02, E-55 |
   | INV-020 | No number in an output comes from an LLM's arithmetic | E-44 |
   | INV-027 | No code path approves, issues, promotes or changes a rule | E-06, E-73 |
   | ADR-0008 | An LLM step is one call, a fixed prompt, a fixed schema, no tools. No agent loop. | E-40 |

5. **Attempt budget: three.** If the same check still fails after three attempts, stop. Report what was tried and what failed. More attempts drift toward making the check pass rather than making the code right.
6. **Commit** on the story branch with a prefix from doc 09 §12 (`feat`, `fix`, `test`, `chore`) and the story ID in the message. Commit, push and open a pull request only if the owner has said sessions may do so for this sprint. Otherwise leave the change in the working tree and report.
7. **Hand over.** `set` Status to `In review`. Go to [dl-validate](../dl-validate/SKILL.md) in a different session.

## Never

| Never | Why |
|---|---|
| Change a threshold, rule, policy value or the horizon set | That is gate G-4. It belongs to the owner. |
| Weaken, skip or delete a test or a CI check to get a pass | The check is the guard. Report the failure instead. |
| Touch files outside the story's scope | A second purpose hides inside the first review |
| Add a dependency or a tool that is not in tools.md | It starts as a Proposed ADR |
| Use production credentials, pull licensed data or call a paid API | Sessions hold no production access. Spend needs an Accepted ADR and a cap (ST-005). |
| Commit data, a model artefact or a secret | The repository is public (RB-6; CLAUDE.md) |
| Promote a model or mark a rule active as part of a change | See "Five different acts" in delivery-loop |

## When the story is wrong or too small

Work often shows that the contract is incomplete. Do not widen the change.

- A missing need: log it with [dl-intake](../dl-intake/SKILL.md) as a new record and a new story.
- A conflict with a doc: stop. The doc is fixed first (CLAUDE.md, "Before anything else"; E-90).
- Work stops for now: `set` Status back to `In sprint` with the reason in `Notes`.

## Record

Log the transitions in state.md §3. When the first story of a component starts, move that component to `In build` in state.md §2.5.
