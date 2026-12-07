---
name: dl-ship
description: Stage 6 of the market-mind delivery loop - move a validated change to where it runs, by pipeline and never by hand. Use this skill whenever the request is to deploy, release, ship, roll out, roll back, merge to main, push to the remote, schedule a pipeline in production, or "put it live". It separates deploying code from promoting a model, approving a recommendation and changing a rule, which are never part of a release, so use it whenever "go live" could mean more than one of those.
---

# Stage 6 · Ship

Read [delivery-loop](../delivery-loop/SKILL.md) first for the shared rules and the helper script.

Shipping moves code. It gives nothing new authority. In v0 the product is paper only: nothing a release does may send a recommendation outside the project (RB-1, RB-2).

## Preconditions

| # | Precondition | Today |
|---|---|---|
| 1 | The story is `Done` in stage 5 | No story is |
| 2 | Hosting is decided: ADR-0007 Accepted, provider and region chosen (Q-12) | Proposed; open |
| 3 | A deployment pipeline exists (DL-11) | Not built |
| 4 | Budgets and cost caps are set (ST-005) | Open |

Until these hold, the only "shipping" is pushing commits to the public remote. That has its own rule below.

## What a release is, and is not

| A release does | A release never does | That is |
|---|---|---|
| Put new code where pipelines run | Move a model version to Shadow or Champion | G-1, the Promoter |
| Add or change a scheduled job | Approve or issue a recommendation | G-2, the Approver |
| Apply a schema change that only adds | Dispose of or silence an alert | G-3, the Disposer |
| | Make a new rule, threshold or policy version active | G-4, the Owner |
| | Open any path that sends output outside the project | Forbidden in v0 |

If a change cannot work without one of the right-hand acts, ship the code dark and hand the act to its named person. Never bundle the two.

## Steps (once the stage is enabled)

1. **Check the record.** The story is Done. Its CI run is green on the commit being shipped, not on an earlier one.
2. **Let the pipeline deploy.** A session never deploys from its own machine and holds no production credentials. If the pipeline cannot do it, that is a fault to fix, not a reason to go around it.
3. **Approval by tier.**

   | Tier | Who starts the release |
   |---|---|
   | Low, Medium | The pipeline, after merge |
   | High | The owner, by name, for this release |

4. **Schema changes add; they never rewrite.** Records are insert-only (INV-010, INV-021). A migration that updates or deletes recorded rows is refused. A correction is new records.
5. **Verify after release.** The pipeline's own smoke check passes. The next scheduled run appears in the run log (C-12). If not, roll back.
6. **Roll back by redeploying the last good version.** Never by editing data. Then log an intake record of type Bug with channel Monitoring ([dl-intake](../dl-intake/SKILL.md)).
7. **Record** the release in state.md: what, which commit, who approved, when. Move the component to `Operating` once it runs on schedule in forward paper operation.

## Pushing to the public remote

The repository is public. A push publishes.

- Push only when the owner asks. An earlier "push" does not cover later commits.
- Before pushing, run the docs check and the workbook check. Both must be clean.
- Run the export. If `storyboard/` changes, the export was stale: commit it before the push.
- Look at what will go: `git status`, `git log origin/main..HEAD`, and `git diff --stat origin/main..HEAD`.
- Never push the workbook file, `.env`, licensed data, a model artefact trained on it, or anything under an ignored path. If one appears in the list, stop.
- The storyboard export is pushed. Read it before the first push after an intake change: it must hold nothing personal or confidential. A real user's words wait for the owner's answer to Q-15.
- One commit per document. The whole export is one commit. Prefixes are in [rules/git.md](../../rules/git.md) and doc 09 §12.
- Never force-push `main`. Never skip hooks.

## Stop and ask when

- "Go live" might mean a model, a recommendation or a rule rather than code.
- A release needs a credential, a paid service or a region that no Accepted ADR covers.
- A migration would change existing records.
- Anything would leave the project: an email, a webhook, a public page with recommendations.
