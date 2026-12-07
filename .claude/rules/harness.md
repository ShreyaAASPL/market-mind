---
paths:
  - ".claude/**"
  - "CLAUDE.md"
---

# Changing the harness

The harness is `CLAUDE.md` and everything under `.claude/`. It steers every later session, so a change to it is **High tier**: the owner reads the change itself ([doc 08 §5](../../docs/08-delivery-loop.md#5-risk-tiers-and-review)).

| Rule | Why |
|---|---|
| Change the harness only when the owner asks. Otherwise propose the change and stop. | A session that rewrites its own rules has given itself authority (INV-027) |
| A doc outranks the harness. If a skill or rule conflicts with `/docs`, the doc is right. | Docs govern (E-90) |
| A rule file summarises a doc and names the section. It adds no rule of its own. | One source for each rule |
| Never loosen a guard to let work through: not in the helper script, not in the docs check, not in a skill. | A skipped guard is invisible later |
| Keep the prompt log verbatim. Never edit an earlier entry. | It is the record of what the owner asked |

## Files

| File | Holds | Keep it |
|---|---|---|
| `CLAUDE.md` | Standing rules; the prompt log | Short. Rules above the log stay under 120 lines. |
| `.claude/state.md` | Where things stand; the story state machine; the transition log | True at the end of every session |
| `.claude/memory.md` | What each object is, where it lives, what earlier sessions learned | Durable facts only, each with date and source |
| `.claude/skills/*/SKILL.md` | One skill per delivery stage, and the tool picker | One job each. The description says when to use it. |
| `.claude/rules/*.md` | Rules loaded when a matching file is touched | A summary of a doc section, with the doc named |
| `.claude/skills/tool-picker/tools.md` | The registry of tools and their status | In step with the ADRs |

## Scripts

| Script | Rule |
|---|---|
| `storyboard.ps1` | ASCII only: Windows PowerShell 5.1 misreads other bytes. It enforces the story state machine. Try a change on a copy of the workbook first. |
| `check_docs.py` | Standard library only. Read-only. An entry in its exception list is a decision: give the reason. |

## After a change

1. Run the docs check. Skills and rules are checked for IDs, links and section references like any doc.
2. Update `.claude/state.md` §2.10 if the list of skills, rules or scripts changed.
3. Tell the owner what changed and why, file by file.
