# Review instructions for GitHub Copilot

You review pull requests to `main` in market-mind, a paper-only stock recommendation system. You comment. You never approve (ADR-0014 D4). A human reads every change before it merges.

The rules live in `/docs`. `CLAUDE.md` summarises them. When this file and a doc disagree, the doc is right.

## Flag these first

| Look for | Rule |
|---|---|
| An `UPDATE` or `DELETE` on the ledger or on observations, or code that overwrites a stored fact | INV-010, INV-021 |
| A query or feature with no `as_of`, or one that can read data dated after its decision time | INV-010, INV-014 |
| Evaluation code that imports generation code | INV-024; doc 09 E-02 |
| A number in an output that comes from an LLM's arithmetic, not from code | INV-020 |
| An LLM call with tools, a loop, or a retry of a valid output | ADR-0008; CLAUDE.md "AI rules" |
| Code that approves, promotes, disposes of an alert or changes a rule without a named human | INV-022, INV-027; doc 09 E-06 |
| A path that sends a recommendation outside the project | RB-1, RB-2 |
| A field that stores a user's financial profile | RB-3 |
| A random train/validation split, or no gap of one horizon | CLAUDE.md "AI rules" |
| A secret, `.env`, a workbook other than `storyboard.xlsx`, licensed data or a model artefact in the diff | doc 09 E-103 |
| A backtest presented as performance, or a promise of returns | RB-4, INV-026 |

## Also check

- A change under `.claude/`, `.github/`, `CLAUDE.md`, docs 01 or 02, or `docs/adr/` is High tier. Say so in your summary.
- A cited ID (INV-, RB-, ST-, DL-, Q-, ADR-) should exist in `/docs` or the storyboard export.
- Docs use plain language, short sentences and the terms of `docs/02-ontology.md` §7.
- A commit subject starts with `docs`, `feat`, `fix`, `test`, `chore` or `adr`.

## Do not

- Suggest weakening, skipping or deleting a check or test to make it pass.
- Comment on formatting or import order. The formatter owns them.
