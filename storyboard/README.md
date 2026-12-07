# Storyboard

The state of the work: what users need, the outcomes we group it under, and the stories we build. [Doc 08 §8](../docs/08-delivery-loop.md#8-the-storyboard) has the rules.

These files are **generated**. Do not edit them. The next export overwrites them.

```mermaid
flowchart LR
    W[(storyboard.xlsx<br/>working copy, not committed)] -- export --> E[storyboard/*.csv<br/>committed]
    E --> R[Readers, reviewers,<br/>the docs check]
```

## Files

| File | One row per | ID |
|---|---|---|
| [intake.csv](intake.csv) | Need, in the user's words | `IN-nnn` |
| [epics.csv](epics.csv) | Outcome | `EP-nn` |
| [stories.csv](stories.csv) | User story, with acceptance criteria and traces to the docs | `ST-nnn`, `DL-nn` |
| [personas.csv](personas.csv) | Persona who speaks in intake or whom a story is for | The name |
| [lists.csv](lists.csv) | Row of the allowed values. One column per list. | – |
| [guide.csv](guide.csv) | Line of the workbook's own guide | – |

The workbook's Board sheet is not exported. It holds only counts over the other sheets.

## How to read it

| Point | Detail |
|---|---|
| `ST-104` is `BL-104` | A product story mirrors one backlog item in [doc 06 §2](../docs/06-project-plan.md#2-backlog), with the same number. Doc 06 defines the item. The story tracks it. |
| `DL-nn` | A delivery-loop story: how we build, not what we build. It traces to [ADR-0010](../docs/adr/0010-delivery-loop-and-storyboard.md), which is Proposed. |
| `Source intake` | The user needs a story answers. Every story cites at least one. |
| `Confirmed by owner`, `Owner rank` | Set only by the owner. Blank means not yet decided. |
| `Ready check` | Computed, never typed. A story is Ready when it is complete and the owner has confirmed it. |
| `Status` | Moves only along the transitions in [doc 08 §4](../docs/08-delivery-loop.md#4-life-of-a-story). |
| Computed columns | `Stories citing this`, `Epic`, `Ready check` and the counts on epics are exported as values. |

## Every intake record is emulated

**Assumption.** No user has been asked yet. Each record was written in the first person for one persona, from what the docs say about that user. Its channel is `Emulated` and its last column names the docs it rests on. They are our reading of users, not research (A-001, A-008; OQ-012).

A real person's words replace an emulated record that says the same thing. They are quoted word for word, with no name, employer, contact detail or finances. Whether real words may be published here at all is open ([Q-15](../docs/open-questions.md)).

## To raise a need

Open an issue and say what you need, in your own words. A maintainer logs it as an intake record. Do not include anything personal or confidential. This folder is public.

## Format

| Property | Value |
|---|---|
| Encoding | UTF-8, no byte-order mark |
| Line ends | LF. A line break inside a cell is an LF inside a quoted field. |
| Quoting | RFC 4180. A field with a comma, a quote or a line break is quoted. |
| Dates | `yyyy-MM-dd` |
| Empty | An empty field. A dash (`–`) means "none, on purpose". |

## To refresh it

Maintainers only. It needs Windows and Excel, and the workbook on that machine.

```text
powershell -NoProfile -ExecutionPolicy Bypass -File .claude/skills/delivery-loop/scripts/storyboard.ps1 -Action export
```

The export is refreshed after every write to the workbook. One commit carries the whole export.
