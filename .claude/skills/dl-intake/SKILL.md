---
name: dl-intake
description: Stage 1 of the market-mind delivery loop - capture what a user needs and turn it into draft user stories in the storyboard CSV files. Use this skill whenever someone reports a need, complaint, question, feedback or bug from a retail reader, analyst, adviser, buyer, auditor or operator; whenever the owner asks to add, emulate or simulate user input, "think like a user", widen the storyboard, or draft, redraft or split a user story; and whenever a story needs a source intake record. The owner's own prompts are never intake, so use this skill to decide what is and is not an intake record.
---

# Stage 1 · Intake and user stories

Read [delivery-loop](../delivery-loop/SKILL.md) first for the shared rules and the helper script.

Intake is the voice of the people we build for. A story exists because a user needs something, and the intake record is the proof of who and why.

```mermaid
flowchart LR
    U[A user's need] --> L[Log<br/>IN-nnn, New]
    L --> T{Triage}
    T -->|in scope| D[Draft stories<br/>cite the IN]
    T -->|out of scope| R[Rejected<br/>cite the rule]
    T -->|no change needed| N[No story]
    D --> C{Owner confirms}
    C -->|Yes| RD[Ready]
    C -->|No| D
```

## What counts as intake

| It is intake | It is not intake |
|---|---|
| A real person's need, quoted word for word | A prompt from the owner about how to build. That goes to the prompt log, `.claude/prompt-log.md`. |
| A real user's words that the owner passes on in a prompt | An owner prompt restated in a persona's voice. It is still the owner's prompt. |
| An emulated user's need, written as below | A doc change, an ADR, a tool choice |
| A problem raised by monitoring (stage 7) | A task you thought of. Find the user it serves, or drop it. |

When the owner speaks **as a user** ("as an adviser I would want…"), that is intake. Log it as that persona, channel "Owner, speaking as a user". When unsure which it is, ask.

The whole chain is the users' story: intake record, epic, story. Nothing in it starts from an instruction the owner gave a session (prompts #10 and #13). Work that only the owner asked for either serves a user who can be named, with a basis in the docs, or it has no story.

## When the owner passes on a real user's words

The owner said on 2026-12-07 (prompt #13) that real inputs will be pasted into the session, word for word, to be added to intake.

1. Log each need as its own record. Keep the words exactly as given: no tidying, no summary, no translation.
2. `From` is the persona, with a qualifier: `Buyer (first call)`. `Channel` is how it reached us: Interview, Email, Call, Message. If the owner did not say who spoke or how, ask once. Do not guess.
3. Store no name, employer, contact detail or finances. If the pasted words contain one, replace only that with `[removed]` and say so in `Basis and notes`.
4. Triage it like any record. A real need that no story covers is news: say so plainly.
5. If an emulated record says the same thing, the real one takes over. Point the stories at the real record, and set the emulated one to `Duplicate`, naming the real record.
6. The prompt still goes to the prompt log, as CLAUDE.md requires.
7. **Both copies are public.** The prompt log and the storyboard export are committed to a public repository. Whether a real user's words may be published is the owner's open decision (Q-15; state.md §2.9). Until it is answered, log the record in the workbook, then tell the owner plainly, before any commit, that the commit would publish those words.

A need raised as a GitHub issue is already public. Log it with channel `Issue` and the issue number. The other rules still hold.

An issue has two uses, and neither makes it the tracker. A user's issue is a channel into intake. A story's issue, titled with the story ID, is what its pull request links to (E-108). The workbook stays the record.

## Two kinds of record

| | Real | Emulated |
|---|---|---|
| `Channel` | Where it came from: Interview, Email, Call, Issue, Monitoring | `Emulated` |
| `From` | A persona, with a qualifier in brackets: `Buyer (first call)` | A persona, with a qualifier: `Retail reader (India)` |
| `Input (in the user's words)` | Their words, unedited | First person, written by you |
| `Basis and notes` | Context. No personal data. | Must start with `Basis:` and cite the docs it rests on |

Never store a real person's name, employer, contact details or finances. The persona is enough. A financial profile of a user is forbidden outright (RB-3).

**Every emulated record is an assumption, not research.** There are no real users yet. Say so whenever the records are used as evidence. Replace an emulated record with a real one when a real person says it.

## How to emulate a user

The aim is a record a real person of that kind could have said, so that the stories it produces solve a real problem and not our idea of one.

1. **Pick one persona** from the Personas sheet. One person, one situation, one market if it matters.
2. **Find the basis.** The need must rest on something the docs already say about that user: doc 03 §2 (who the users are), a finding (F-nnn), a success criterion (SC-n), a scope item or a risk. No basis, no record.
3. **Write two to five sentences in the first person.** Say what hurts or what they want, and why it matters to them.
4. **Stay in their world.** A retail reader has never heard of an invariant or a ledger. No IDs, no component names, no solutions. They describe the problem; we design the answer.
5. **Invent no facts.** No figures, no named firms, no events. Use only what the basis supports.
6. **Let them ask for things we will not build.** Real users do. Log the request and reject it with the rule that forbids it. A storyboard with no rejected asks has been filtered, not listened to.
7. **One need per record.** Two needs are two records.

An illustration of the form (not a row copied from the workbook):

> **From:** Retail reader (US) · **Channel:** Emulated · **Type:** Pain point
> "After I pay to trade, my own picks end up behind the index fund I could have just held. A tip that only wins before costs is worth nothing to me. Show me the result after costs, beside the index."
> **Basis and notes:** Basis: 03 §2, retail row; INV-001, INV-002.

And one that is logged, then rejected:

> **From:** Retail reader · **Channel:** Emulated · **Type:** Need · **Disposition:** Rejected
> "Just tell me how much of my savings to put into each one."
> **What it became:** Not built. Sizing a position for one person is personal advice (NC-3, RB-3).

## Steps

1. **Log.** `add` a row to Intake with `From`, `Channel`, `Input (in the user's words)`, `Type` and `Disposition` = `New`. The script gives the ID and the date.

   | Type | Use for |
   |---|---|
   | Need | Something they want to be able to do |
   | Pain point | Something that hurts today |
   | Question | Something they want answered before they trust us |
   | Constraint | A limit they work under: a rule, a licence, a budget |
   | Feedback | A reaction to something we showed them |
   | Bug | Something that behaved wrongly |

2. **Triage.** `set` the Disposition, and say what it became in `What it became`.

   | Disposition | When |
   |---|---|
   | Converted | Stories were drafted or an existing story now cites it |
   | No story | Already satisfied, or answered without a change |
   | Duplicate | Says what an earlier record says. Name that record. |
   | Parked | In scope later, not in v0. The owner decides. |
   | Rejected | Out of scope or forbidden. Cite the rule: NC-n, RB-n, or doc 04. |

   Check the need against doc 04 (scope, non-goals and boundary rules) and doc 03 §5 (non-claims) before converting it.

3. **Draft stories.** One story is one outcome a user can see or check. For each:

   | Column | Rule |
   |---|---|
   | `Epic ID` | One existing epic. If none fits, go to dl-backlog. |
   | `As a` | A persona from the Personas sheet, exactly as written |
   | `I want` / `So that` | Their need and their reason, not our design |
   | `Acceptance criteria (Given / When / Then)` | One per line. Each must be checkable by a test or by a named person. Include the failure cases: what must be refused, and what happens when an input is wrong, late or missing (E-69). |
   | `Phase`, `Type` | From the lists. A product story takes the phase of its backlog item. |
   | `Risk tier` | By what it will touch (delivery-loop, risk tiers). When unsure, higher. |
   | `Human gate` | G-1 to G-4, "Owner decision", or "–" |
   | `Source intake` | The intake IDs it answers. At least one. |
   | Traces | `Backlog ID`, `Success criteria and boundary rules`, `Invariants`, `Components`, from doc 07. "–" when none. |

   A product story mirrors one backlog item: `ST-104` is `BL-104`. A need that no backlog item covers is a change to doc 06 first, not a new ST number. Say so and stop. A delivery-loop story gets the next `DL-nn`.

4. **Hand to the owner.** List the new and changed story IDs. The owner sets `Confirmed by owner` in Excel. Do not chase, and do not set it.

5. **Record.** Run the docs check (the `board` category guards the files). Update the counts in state.md §2.2 and add the new stories to the transition log.

## Redrafting

- A story in Draft or Parked may be redrafted with `set`.
- If the owner had confirmed it, the script asks for `-Reconfirm` and clears the confirmation. The owner agreed to the old wording, not the new one.
- Once a story is In sprint or later, its contract is fixed. A changed need is a new intake record and a new story.

## Stop and ask when

- The need conflicts with a doc, a non-goal or a boundary rule and the user would not accept "rejected".
- A story would need a new epic, a new persona or a new list value.
- A product need has no backlog item in doc 06.
- You cannot name a basis for an emulated record.
