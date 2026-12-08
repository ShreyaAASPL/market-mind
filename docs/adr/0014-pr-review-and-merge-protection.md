# ADR-0014 · Pull request review and merge protection for `main`

Status: **Proposed** · Date: 2026-12-08 · The owner asked for a code review and safe merge pipeline using Copilot for pull requests to `main` on 2026-12-08.

## Context

- Doc 08 §5 makes review depend on risk tier. Doc 08 §6 says the author of a change does not review or deploy it. Today both rules are held by text only (state.md §2.9, gap 3).
- Nothing protects `main`. Anyone with write access can push to it directly, force-push it or delete it.
- CI exists since ST-101 (merged 2026-12-08): the `checks` workflow runs the one command of ADR-0013, which covers lint, format, types, the import contracts, tests, the secret scan and the docs check (doc 09 E-93, E-97).
- One person holds every role (R-11). AI sessions commit under the owner's GitHub account, so the owner is the author of every pull request and cannot approve it.
- The repository `bc0de0/market-mind` is owned by a personal account, not an organisation (state.md §2.8).

Findings, checked 2026-12-08:

| # | Finding | Source |
|---|---|---|
| 1 | By default, a Copilot code review is a "Comment" review and does not count toward required approvals. | [GitHub Docs: Copilot code review](https://docs.github.com/en/copilot/concepts/agents/code-review) |
| 2 | A branch ruleset can request a Copilot review automatically, and optionally review every new push. | [GitHub Docs: configure code review](https://docs.github.com/en/copilot/how-tos/copilot-on-github/set-up-copilot/configure-code-review) |
| 3 | Since 2026-09-01 an opt-in setting (public preview) lets a Copilot approval count toward the required approvals. It is off by default. | [GitHub changelog](https://github.blog/changelog/2026-09-01-copilot-code-review-can-now-approve-pull-requests/) |
| 4 | Merge queue is available only to public repositories owned by an organisation, and to private ones on Enterprise Cloud. | [GitHub Docs: merge queue](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue) |
| 5 | Rulesets can require a pull request, approvals, code-owner review, approval of the latest push, resolved conversations, status checks and linear history; restrict merge methods; and block force-push and deletion. | [GitHub Docs: available rules](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets) |

**Assumption:** a Copilot plan that includes code review is needed for the automatic request. Its price was not checked.

## Options considered

| Decision | Options | Chosen because |
|---|---|---|
| AI reviewer | (a) None; independent Claude sessions only. (b) Copilot code review as a commenter. (c) Copilot with approvals that count. | (b). A second model from another vendor catches some of what a Claude author and a Claude reviewer share. (c) gives a model a gate, which INV-027 forbids. |
| Merge protection | (a) Classic branch protection. (b) A repository ruleset, kept as JSON in the repository. | (b). The ruleset is reviewable text and can be re-imported. |
| Who approves | (a) Owner only; sessions commit as the owner, so nothing can be approved. (b) A machine account opens the pull requests; the owner approves as code owner. | (b), pending the owner (Q-20). (a) leaves required approval impossible, so it would have to be dropped. |
| Merge method | Merge commit, squash, rebase | Merge commit, as the owner's ground rule requires (doc 09 E-109). Squash breaks "one commit per document" (E-95). Rebase rewrites the branch's commits, and a linear history cannot hold a merge commit. |

These option judgements are ours, not sourced findings.

## Decision

| ID | Decision | State |
|---|---|---|
| D1 | `main` changes only by pull request. Force-push and deletion are blocked. No one bypasses the ruleset, the owner included. | Proposed |
| D2 | A pull request needs one approval from a code owner. A new push dismisses earlier approvals, and the latest push must be approved by someone other than its pusher. All conversations must be resolved. | Proposed |
| D3 | Required checks must pass: the `checks` job of `.github/workflows/checks.yml` (ST-101, ADR-0013). It runs every check, the docs check included. | Proposed |
| D4 | Copilot reviews every pull request and every new push, as a commenter. **Copilot approvals stay off** at every level. Its comments are input to the independent review (doc 08 §6), never a substitute for it. | Proposed |
| D5 | The owner is code owner of the High-tier paths: `.claude/`, `.github/`, `CLAUDE.md`, docs 01 and 02, and `docs/adr/`. Until a second person exists, the owner owns every path. | Proposed |
| D6 | Merge commit only, as doc 09 E-109 already requires. No linear-history rule. Auto-merge is off. | Proposed |
| D7 | AI sessions push and open pull requests from a machine account with write access and no admin rights. The owner approves and merges. | Open, Q-20 |
| D8 | Merge queue is not used while the repository is on a personal account. Moving it to an organisation is a separate decision. | Open, Q-21 |

The ruleset is kept in `.github/rulesets/main.json` and imported by the owner in the repository settings. The file is the record; the GitHub setting is a carrier of it.

## Consequences

- **Copilot has no authority.** It cannot approve, merge or dismiss. A Copilot comment that is resolved without a change needs a reply that says why.
- **The owner reads every change before merge.** That is the High-tier rule (doc 08 §5), now enforced by GitHub rather than by text.
- **Without D7, required approval is impossible.** If the owner keeps one account, D2 must drop to zero approvals, and the only guard left is the required checks plus the owner's own reading.
- **A change to `.github/` or to the ruleset is High tier.** The ruleset protects the files that define it, through code-owner review.
- **Copilot is a paid service.** Nothing is enabled until this ADR is accepted (CLAUDE.md, stack rule).
- **A failing check blocks the merge.** It is never skipped or weakened to get a change through (doc 08 §5).
- **Copilot reads the code.** The repository is public, so this exposes nothing new. It must never be given the workbook, `.env` or licensed data, none of which are committed (E-103).

## What does not change

The invariants. The four product gates G-1 to G-4. Deploying code is still not promoting a model or approving a recommendation (doc 08 §7). Risk tiers remain as proposed in ADR-0010.
