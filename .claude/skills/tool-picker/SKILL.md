---
name: tool-picker
description: Decide which tool a process in market-mind uses, and how a new tool gets chosen. Use this skill before using, installing, signing up for, configuring or recommending any tool, library, framework, service, vendor, model or platform - for coding, testing, CI, pipeline orchestration, deployment, observability, monitoring, storage, data, LLM calls, ML training, backlog tracking or secrets - and whenever someone asks "what should we use for X", "can we use Y", or wants options compared. It answers from the registry in tools.md and stops for the owner when nothing is decided.
---

# Tool picker

Read [delivery-loop](../delivery-loop/SKILL.md) first for the shared rules.

A tool here is a decision, not a convenience. It can bring a licence, a bill, a lock-in, or a place where authority leaks. So a tool is used because a record says so, and the record is an ADR the owner accepted.

The registry is [tools.md](tools.md). Read it before answering. Do not answer from habit.

## Status of a tool

| Status | Means | A session may |
|---|---|---|
| Decided | The owner decided, by an Accepted ADR or in a logged prompt | Use it |
| In use | Being used now for the delivery loop. If marked "unrecorded", no decision record exists yet. | Use it. Do not extend its role. |
| Proposed | Named in an ADR that is still Proposed | Plan and design with it. Not sign up, pay, pull data or build on it. |
| Open | Nothing is chosen | Run the picking procedure below |

## Answering "what do we use for X?"

1. Find the process in tools.md.
2. Answer with the tool, its status and its record, in one line. For example: "Storage: PostgreSQL. Proposed, ADR-0003. Not accepted yet, so nothing may be built on it."
3. If the status is Open, say so plainly. Offer to run the picking procedure. Do not name a favourite as if it were the answer.
4. If the process is not in tools.md, add a row with status Open and say that it was missing.

## Picking a tool

```mermaid
flowchart LR
    N[Name the need<br/>and its story] --> R[List hard<br/>requirements]
    R --> C[Two or three<br/>candidates]
    C --> V[Verify facts at<br/>primary sources]
    V --> T{Trial needed?}
    T -->|yes| TR[Fix pass criteria,<br/>then try]
    T -->|no| A
    TR --> A[ADR, status Proposed]
    A --> O{Owner}
    O -->|accepts| D[Decided]
    O -->|rejects| C
```

1. **Name the need** in one sentence, and the story that needs it. No story, no tool.
2. **Record or carrier?** Our own registries and the ledger are the records (doc 02 §5). A tool that schedules, displays or mirrors is a carrier. A carrier must never become the only place a fact lives.
3. **List the hard requirements** for that process from the table below, plus any the story adds. These are pass or fail.
4. **Shortlist two or three candidates.** Include "no new tool" when what we have could do it.
5. **Verify at primary sources.** Licence, price, limits and features change. Use web search and the vendor's own pages. Label each fact a Finding with its URL and access date. A fact from memory is an Assumption; label it so.
6. **Compare.** Hard requirements first. Then cost, lock-in, effort to run, and how easily it can be replaced.
7. **Trial only against criteria fixed beforehand.** ADR-0004 does this: three needs named before any candidate is tried. A trial is a story and runs in a sprint.
8. **Write or revise the ADR** with status Proposed. One commit. Set the tools.md row to Proposed.
9. **Stop.** The owner accepts or rejects. Only then does the row become Decided.

## Hard requirements by process

| Process | It must | It must never |
|---|---|---|
| Coding (AI sessions) | Work on a feature or bugfix branch (doc 09 §12.1). Log every prompt in CLAUDE.md. Have its output reviewed by tier. | Hold production credentials. Commit on `main`. Display a secret. Review its own change, or merge its own High-tier change. |
| Code host | Protect `main`: a pull request to change it, no direct push, no force-push. Merge with a merge commit. Link a pull request to an issue. | Allow a squash or a rebase merge. Become the tracker; the storyboard is the record. |
| Delivery-loop orchestration | Enforce the transitions in [state.md](../../state.md). Stop at every human guard. Leave a log. | Open a guard. Set an owner-only field. Run unattended across a human gate. |
| Pipeline orchestration (product) | Run idempotent jobs keyed as in doc 05 §2.1. Backfill by date. A rerun writes nothing new. Run locally. Keep training and validation under separate roles. | Be the record of what ran; the run log (C-12) is. Host an agent loop. |
| CI and checks | Run tests, lint, type check, the import check and leak tests on every change. Fail closed. Run the same checks locally with one command, and before a commit (E-68). | Be changed by the change it checks, without High-tier review. Print a secret in its output. |
| Deployment | Define everything as code, in containers. Stay portable between providers. Keep credentials in the pipeline. | Deploy from a session's machine. Send anything outside the project in v0. |
| Observability | Read records without write access. Put alerts in the alert queue (C-17). Show spend per pipeline. | Dispose of, mute or auto-resolve an alert. Become the record. |
| LLM calls | Go through the one interface. Log model ID, prompt, raw output, tokens and cost. Use a model with a registered cutoff. | Give the model tools or a loop. Take a number from its arithmetic. |
| Data sources | Have licence terms read and recorded per use before any pull (ST-003). Be point-in-time and include dead names. | Be pulled, scraped or sampled before that |
| ML tooling | Pin the environment. Record seed and snapshot. Keep our registries authoritative. | Make a tracking tool the record. Promote a model. |
| Backlog tracking | Keep owner-only fields owner-only. Enforce the story state machine. Give a plain-text export that git can diff. | Hold anything personal or confidential. Have its working file committed. |
| Secrets | Live in the secret store (the vault) where the system runs, or `.env` locally. Nowhere else (E-75). | Appear in the repository, a prompt, a log or these files. Be displayed in a terminal or any output (E-76). |

## Rules of thumb

- Prefer the tool we already have. Every new tool is something to secure, pay for and replace.
- Prefer a tool that works by convention. One that needs many settings to do the plain thing fails the owner's ground rule (E-07).
- Prefer a tool that can be removed. If our record survives without it, it is a carrier, and that is what we want.
- A free tier is still a sign-up. It waits for the ADR.
- Using a tool for the delivery loop does not decide it for the product, and the reverse.
- A tool that is "In use, unrecorded" is a gap. Raise it; do not copy the pattern.

## Keeping the registry true

Update tools.md in the same change as the ADR. When an ADR's status changes, change the row. State.md §2.4 lists ADR statuses; the two must agree.
