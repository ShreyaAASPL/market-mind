---
name: dl-validate
description: Stage 5 of the market-mind delivery loop - prove that a change meets its story and breaks no invariant, then get the review its risk tier requires. Use this skill whenever the request is to test, verify, check, review or approve a change or pull request, to decide whether a story is done, to investigate a failing check or CI run, or to mark a story Done. Use it before any claim that work is finished.
---

# Stage 5 · Validate

Read [delivery-loop](../delivery-loop/SKILL.md) first for the shared rules and the helper script.

Validation answers two questions. Does the change do what the story says? Does it leave every invariant standing? The session that wrote the change does not answer either one.

## Preconditions

| # | Precondition |
|---|---|
| 1 | The story is `In review` |
| 2 | The change is one branch for one story: a `feature/` or `bugfix/` branch, with a pull request that links the story's issue (E-101, E-107, E-108) |
| 3 | CI exists (ST-101). Until it does, this stage is not enabled; see state.md §2.1. |
| 4 | This session did not write the change |

One check runs today, before the stage is enabled: the docs check. Run it after any change to a doc, a skill, a rule, a storyboard file or a source file, once the object maps are regenerated. See [The docs check](#the-docs-check).

## Checks

A check that did not run is not a pass. Report it as "not run", with the reason.

| Check | It proves | Guards | Built by |
|---|---|---|---|
| Acceptance tests | Each Given / When / Then line holds | The story | The story's test session |
| Unit tests, lint, format, type check | The code is sound. Units are small, each has a test, and nothing warns. | E-11, E-12, E-18, E-19, E-67 | ST-101 |
| The same checks, run before the commit | A fault was caught before CI saw it | E-68 | ST-101; the hook runner is not chosen |
| Abuse-case tests | Each control named in the STRIDE pass fails its test when removed | E-114 | The story's test session |
| Git checks | The branch kind and its base; a linked issue; a merge commit; no rewritten history; nothing pushed to `main` | E-101, E-102, E-106 to E-109 | The host, for a pull request into `main` and the merge method. A reader for the rest. |
| Import check | Evaluation does not import generation | INV-024 | ST-101, ST-204 |
| Leak test | A fact knowable later is invisible to an earlier `as_of` | INV-010 | ST-104 |
| Insert-only test | Update and delete are refused on records | INV-010, INV-021 | ST-102, ST-201 |
| Cutoff guard | No evaluation at or before a model's cutoff | INV-014 | ST-207 |
| Boundary checks | No outbound release path; no profile field | RB-1, RB-2, RB-3 | ST-211 |
| Secret and data scan | No secret, licensed data or model artefact in the change, its commit messages, its pull request or its logs | RB-6; E-75, E-76 | Tool not chosen; see [tools.md](../tool-picker/tools.md) |
| Docs check | Cited IDs exist; links and section references resolve; the README lists every doc and ADR with its status; the storyboard files agree with doc 06, with their lists and with the Ready rule; each object map equals a freshly built one | E-93, E-97, E-98 | Built: `scripts/check_docs.py`; the maps are written by `scripts/object_map.py` |
| Docs trace | Docs changed with the code; doc 07 still traces; each claim is true to its source | Doc 06 §4 | A reader. No script can do it. |

A check exists only once its building story is Done. Before that, mark it "not built" in the report. Do not replace it with a judgement.

Each rule in [doc 09](../../../docs/09-engineering-conventions.md) names the check that guards it. When a check is built, the rule's row in doc 09 says so.

## The docs check

```text
python .claude/skills/dl-validate/scripts/check_docs.py
```

It needs Python 3 and git, and nothing else. It reads files and the git index, and changes nothing. Exit code 0 means no findings; 1 means findings, one per line as `file:line: [check] message`.

| Check | Finds |
|---|---|
| `ids` | An ID that is cited but not defined in its home doc or in the storyboard export |
| `links` | A relative link to a missing file or a missing heading |
| `sections` | A section reference, such as `05 §1.4`, to a section that does not exist |
| `register` | A doc or ADR missing from the README; an ADR status that differs between the ADR, the README and state.md |
| `board` | A storyboard file that disagrees with itself, its lists or doc 06: a value off its list, a wrong `Ready check`, a story past Draft that is not Ready, a wrong epic count, a story without its backlog item, an intake record from the Owner or Operator |
| `diagrams` | A Mermaid block that is not closed or starts with an unknown diagram type. It does not parse the diagram. |
| `map` | An object map under `.claude/map/` that is missing or differs from a freshly built one (ADR-0016). Regenerate it with `python .claude/skills/dl-validate/scripts/object_map.py`; never edit it. |
| `hygiene` | Trailing whitespace, a tab, a missing final newline |

| When it reports | Do |
|---|---|
| A finding in a file you changed | Fix the file |
| A finding in a file you did not change | Report it. Fix it in its own commit if a session may write that file. |
| A finding in doc 01, doc 02 or an Accepted ADR | Do not edit the doc. Report it to the owner. |
| A finding you believe is wrong | The check is a guard. Propose the fix to the script separately; do not add an exception to get a pass. |

What it cannot tell you: whether a claim is true, whether a source says what we say, whether a diagram renders. Read for those.

To parse the Mermaid blocks, use the `mermaid` package for Node in a temporary folder outside the repository. No script for that is committed.

## Review, by risk tier

| Tier | Automatic checks | Independent AI review | The owner |
|---|---|---|---|
| Low | Must pass | – | Sees it in the sprint summary |
| Medium | Must pass | Required, by a session that saw neither the plan nor the coding conversation | Approves from the review summary |
| High | Must pass | Required | Reads the change itself. A High change that passes through a product gate also needs that gate's named person. |

The tier is the higher of the story's tier and what the diff really touches. If a Low story's diff touches the ledger, it is a High change. Say so and re-tier it.

### What the independent review looks for

1. Each acceptance line has a test, and the test would fail if the behaviour were removed.
2. No test, check or threshold was weakened in this change.
3. The diff stays inside the story's scope.
4. No new write path for a model to an approval, a stage change, a disposition or a rule (INV-027).
5. Terms match doc 02. No new term without a primitive.
6. Nothing in the change presents a backtest as performance (RB-4) or makes a claim the ledger cannot support (INV-026).
7. The change follows doc 09. Name the rule (`E-nn`) for each finding.
8. The owner's ground rules for code hold ([doc 09 §1.1](../../../docs/09-engineering-conventions.md#11-the-owners-ground-rules)):

   | # | Look for | Doc 09 |
   |---|---|---|
   | 1 | A function that does two things, or a unit with no unit test | E-18, E-67 |
   | 2 | A new setting where a convention would serve; a threshold fixed in code | E-07, E-73 |
   | 3 | A secret's value anywhere: the diff, a test, a log line, an error message, the pull request text, CI output | E-71, E-75, E-76 |
   | 4 | A lint warning, a suppression with no reason, public code with no docstring, dead code | E-12, E-17, E-19 |
   | 5 | A boundary crossed without its interface; data accepted without its schema; bad data repaired silently | E-08, E-09 |
   | 6 | A fault that an earlier check should have caught; a story with no failure case | E-68, E-69 |
   | 7 | A trust boundary crossed with no STRIDE answers in the pull request; boundary code outside its module; a control with no test; a boundary added without a change to doc 09 §13.1 | E-110 to E-114 |

9. The owner's ground rules for git hold. The branch is `feature/` or `bugfix/` and targets the branch it was cut from. The pull request links an issue. No pushed commit was amended or rebased. Nothing was committed on `main` (E-101, E-102, E-106 to E-108).

## Report

```
Story <ID> · <title> · tier <as planned> → <as changed>
Branch:   <name> → <target> · pull request <#n> · issue <#n>
Boundaries: <TB-n crossed, or none> · STRIDE pass: present | missing | not needed
Checks:   <name>: pass | fail | not run (<why>) | not built (<story>)
Review:   <who or which session> · <findings, most serious first>
Verdict:  ready for the owner | back to coding | blocked (<on what>)
```

## Verdicts

| Verdict | Do |
|---|---|
| A check or the review fails | `set` Status to `In progress`. Give the findings to a coding session. |
| All pass; the tier's human review is done | `set` Status to `Done`. Only then. |
| All pass; waiting for the owner | Leave it `In review`. Say what the owner needs to read. |

`Done` is final. It means doc 06 §4 holds: an automated test in CI or a recorded manual check, traces named, docs updated in the same change. Never set `Done` on the promise of a later fix.

When a story is Done, its pull request is merged into the branch it was cut from, with a merge commit (E-109). A session merges only when the owner asks (E-104). Merging into `main` is a release: see [dl-ship](../dl-ship/SKILL.md).

## A failing check is information

Do not rerun until green. Find out why it failed. If the check itself is wrong, that is a High-tier change to a guard: propose the fix separately and let the owner decide.

## Record

Log the transition in state.md §3 with the evidence: the CI run or the review. When every building story of a component is Done, move the component to `Built` in state.md §2.5.
