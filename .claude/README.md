# Session harness

This folder steers the AI coding sessions that do much of the work in this repository. It holds no product code.

**A session proposes and does the work. Rules fixed in advance and the owner dispose.** The reasoning is in [doc 08](../docs/08-delivery-loop.md).

```mermaid
flowchart LR
    C[CLAUDE.md<br/>standing rules, prompt log] --> S[state.md<br/>where things stand]
    S --> M[memory.md<br/>what things are]
    M --> K[A stage skill<br/>how to do the work]
    K --> R[Rule files<br/>loaded by file path]
    R --> W[The work]
    W --> V[Docs check,<br/>incl. storyboard guards]
    V --> S
```

| Part | What it is | Start with |
|---|---|---|
| [`../CLAUDE.md`](../CLAUDE.md) | The standing rules every session reads, and a word-for-word log of every prompt the owner gives | – |
| [`state.md`](state.md) | Where things stand: stages, counts, decisions waiting, known gaps, and a log of every move | §2 |
| [`memory.md`](memory.md) | What each object and ID is, where it lives, and what earlier sessions learned | §1 |
| [`skills/`](skills/) | One skill per delivery stage, a tool picker, and two scripts | [`delivery-loop`](skills/delivery-loop/SKILL.md) |
| [`rules/`](rules/) | Short summaries of [doc 09](../docs/09-engineering-conventions.md), loaded when a session touches a matching file. [`git.md`](rules/git.md) and [`security.md`](rules/security.md) load in every session. | [`harness.md`](rules/harness.md) |

The full list of skills, rules and scripts is in [state.md §2.10](state.md#210-harness).

## Four things to know

1. **The docs outrank this folder.** A skill or a rule that conflicts with `/docs` is wrong. The doc is fixed first.
2. **A change here is High tier.** It steers every later session, so the owner reads the change itself ([doc 08 §5](../docs/08-delivery-loop.md#5-risk-tiers-and-review)).
3. **Nothing here gives a session authority.** It cannot accept a decision record, confirm a story, approve a sprint or review its own change.
4. **The owner's ground rules bind a session as they bind a person.** Seven for code and seven for git, set on 2026-12-07: [doc 09 §1.1](../docs/09-engineering-conventions.md#11-the-owners-ground-rules). A session never commits on `main` and never displays a secret.

## The two scripts

| Script | Does | Needs |
|---|---|---|
| [`storyboard.ps1`](skills/delivery-loop/scripts/storyboard.ps1) | Optional. Reads, writes and checks a local workbook. Its `export` will not overwrite the CSV record without `-ForceOverwrite`. | Windows, Excel |
| [`check_docs.py`](skills/dl-validate/scripts/check_docs.py) | Finds broken IDs, links and section references across the docs, this folder and the storyboard files. Guards the storyboard lists, the Ready rule and the epic counts. Read-only. | Python 3 |
