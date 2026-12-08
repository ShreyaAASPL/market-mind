---
name: dl-backlog
description: Stage 2 of the market-mind delivery loop - keep the backlog in storyboard.xlsx ordered and buildable. Use this skill whenever the request is about epics, grouping stories, the order of work, dependencies between stories, splitting a story that is too big, sizing, parking or rejecting a story, "what comes first", "what is blocked", or keeping the storyboard in step with the backlog in docs/06-project-plan.md.
---

# Stage 2 · Backlog

Read [delivery-loop](../delivery-loop/SKILL.md) first for the shared rules and the helper script.

A backlog is useful when anyone can see what to build next and why that comes before the rest. Order comes from three things only: the owner's rank, the dependencies, and the phase gates of doc 06.

## What a session does, and what the owner does

| Task | Session | Owner |
|---|---|---|
| Group stories into epics | Proposes | Agrees |
| Rank epics (`Owner rank`) | Never sets it | Sets it in Excel |
| Record dependencies (`Depends on`) | Sets, from doc 06 and the story's content | Corrects |
| Size a story (`Size`: S, M, L) | Proposes | Corrects |
| Split a story | Drafts the parts | Confirms each part |
| Park or reject a story | Proposes, with the reason | Decides |
| Add an epic, a persona or a list value | Proposes | Does it with the session |

Parking and rejecting are the owner's because they decide what users will not get. The script will let a session set the status; set it only after the owner has said so, and note where in `Notes`.

## Order of work

Offer the next stories in this order:

1. Ready stories (confirmed by the owner) before Draft ones.
2. Within those, stories whose dependencies are all Done.
3. Then by the owner's epic rank. No rank, no order: say the rank is missing.
4. Then by phase. A phase does not start until the previous phase's gate in doc 06 §1 is met.

A story with an unmet dependency is **blocked**. List it with what blocks it. Do not reorder around a dependency.

Read the candidates with:

```
... storyboard.ps1 -Action read -Sheet Stories -Columns "Story ID,Epic ID,Title,Phase,Risk tier,Depends on,Ready check,Status,Size"
```

## Splitting a story

Split when a story cannot be finished and reviewed in one sprint, covers two markets with different work, or mixes risk tiers.

| Rule | Why |
|---|---|
| Each part is still something a user can see or a person can check | A part that only "prepares" cannot be accepted |
| Split along acceptance criteria, not along layers | "Schema", "code" and "tests" are tasks, not stories |
| Keep the High-tier part separate from the rest | It needs a different review, and should be small |
| The parts keep the parent's source intake and traces | The user's need did not change |

Product stories mirror doc 06 one to one (`ST-104` is `BL-104`). A split product story therefore needs new backlog items in doc 06 first. That is a doc change, with its own commit and a pass over doc 07. Propose it and stop. Delivery-loop stories (`DL-nn`) can be split in the workbook: park the parent with a note and add the parts.

## Sizing

Size by how much a person must review, not by lines of code. That is the scarce resource here.

| Size | Meaning |
|---|---|
| S | One sitting to review. No High-tier part. |
| M | A few sittings, or one High-tier part |
| L | Too big to review well. Split it before it enters a sprint. |

## Keeping doc 06 and the workbook in step

Doc 06 §2 defines each backlog item. The workbook tracks the state of its story. ADR-0010 decides that split; the owner accepted it on 2026-12-07 (DL-05).

- A new or changed backlog item in doc 06 means a new or redrafted story here.
- A story here never changes doc 06 by itself.
- Run `check`, then `export`, then the docs check. Its `board` check compares every `ST-nnn` with its `BL-nnn` in doc 06, in both directions. Report any finding.

## A new epic

The helper refuses to add an epic. The Epics sheet has a totals row and the Board has one line per epic, so a new epic changes formulas on two sheets. Propose the epic (ID, name, outcome, phase, scope items) to the owner. Add it together, in Excel, then run `check`.

## Stop and ask when

- Epic ranks are missing and the order matters.
- A dependency cycle appears.
- A story should be parked, rejected or split across doc 06.
- The workbook and doc 06 disagree.

## Record

Update state.md §2.2 (counts, blocked stories) and log every status that moved.
