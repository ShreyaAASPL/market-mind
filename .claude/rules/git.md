# Git

Loaded in every session. A summary of [doc 09 §12](../../docs/09-engineering-conventions.md#12-git). If this file and the doc disagree, the doc is right. Fix this file.

The owner will add contribution and git rules. They go into doc 09 §12 and [CONTRIBUTING.md](../../CONTRIBUTING.md) first, then here.

| Rule | ID |
|---|---|
| Commit and push only when the owner asks | E-104 |
| A commit subject is imperative and starts with `docs`, `feat`, `fix`, `test`, `chore` or `adr` | E-100 |
| One commit per document. One story is one branch, `story/<ID>-<short-name>`, and one pull request. | E-95, E-101 |
| Never force-push `main`. Never skip hooks. | E-102 |
| Never commit `.env`, a secret, licensed data, a model artefact trained on it, or the workbook file | E-103 |

## Which prefix

| Change | Prefix |
|---|---|
| A doc in `/docs`, the README, CONTRIBUTING, CLAUDE.md | `docs` |
| A new or changed ADR | `adr` |
| The harness under `.claude/`, ignore rules, the storyboard export | `chore` |
| Product code for a story | `feat` or `fix`, with the story ID |
| Tests only | `test` |

## Before a push

1. `git status` and `git diff --stat origin/main..HEAD`. Read the list of files.
2. Nothing ignored is staged: no `.env`, no `.xlsx`, nothing under `.claude/pending/` or `data/`.
3. The docs check passes.
4. The storyboard export matches the workbook: run `-Action export` and see no change.

The `dl-ship` skill has the full procedure.
