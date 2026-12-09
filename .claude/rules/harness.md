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
| `CLAUDE.md` | Standing rules, and a pointer to the prompt log | Short: under 120 lines of rules |
| `.claude/prompt-log.md` | Every prompt the owner gives, word for word (ADR-0016 D7) | Append only. Not read at the start of a session. |
| `.claude/map/*.tsv` | The object maps: source files, docs and current state (ADR-0016) | Generated. Never edited by hand. Fresh in every commit (E-98). |
| `.claude/state.md` | What no other record holds: stages, sprints, gates, the code host, known gaps; the story state machine; the transition log | True at the end of every session. Regenerate the maps after a change to §2.1, §2.3 or §2.6. |
| `.claude/memory.md` | What each kind of object is, where it lives, what earlier sessions learned | Durable facts only, each with date and source |
| `.claude/skills/*/SKILL.md` | One skill per delivery stage, and the tool picker | One job each. The description says when to use it. |
| `.claude/rules/*.md` | Rules loaded when a matching file is touched | A summary of a doc section, with the doc named |
| `.claude/skills/tool-picker/tools.md` | The registry of tools and their status | In step with the ADRs |

## Scripts

| Script | Rule |
|---|---|
| `storyboard.ps1` | ASCII only: Windows PowerShell 5.1 misreads other bytes. It enforces the story state machine. Try a change on a copy of the workbook first. |
| `check_docs.py` | Standard library only. Read-only. An entry in its exception list is a decision: give the reason. |
| `object_map.py` | Standard library only. It writes the three maps and nothing else. A map is a function of the tree: no clock, no network, no file that git ignores. From `.env.example` it takes names only. |

## After a change

1. Regenerate the object maps, then run the docs check. Skills and rules are checked for IDs, links and section references like any doc.
   After a change to `object_map.py` or to the `map` check, plant a fault in a copy outside the repository and see it reported.
2. Update `.claude/state.md` §2.10 if the list of skills, rules or scripts changed.
3. Tell the owner what changed and why, file by file.
