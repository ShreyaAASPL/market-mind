---
paths:
  - "storyboard/**"
  - "storyboard.xlsx"
---

# Touching the storyboard

A summary of [doc 08 §8](../../docs/08-delivery-loop.md#8-the-storyboard). If this file and the doc disagree, the doc is right. Fix this file.

| Thing | Rule |
|---|---|
| `storyboard/*.csv` | The record (ADR-0015). Edited directly, by pull request. Plain CSV: UTF-8, no BOM, LF line ends, a trailing newline. |
| `storyboard.xlsx` | Optional and never a source. Committed as a snapshot at the owner's choice (prompt #32); it can be stale. The helper's `export` will not overwrite the CSV files without `-ForceOverwrite`. |
| `Confirmed by owner`, `Owner rank` | Set only by the owner |
| A status | Moves only along the transitions in `.claude/state.md` §1 |
| Intake | The users' words. An owner's prompt is never intake, in any voice. |
| Personal data | None. No name, employer, contact detail or finances. The export is public. |

## To change something

1. Edit the CSV file. Keep a derived column true by hand: `Ready check` on a story; `Stories`, `Confirmed`, `Ready`, `Done` and `% done` on an epic.
2. Take every value of a drop-down column from `storyboard/lists.csv`.
3. Regenerate the object maps: the state map is built from these files (E-98).
4. Run the docs check. Its `board` category holds the guards: lists, the Ready rule, a story past Draft was Ready, the epic counts, and the mirror of doc 06.
5. Commit the CSV change on a branch with the reason, and open a pull request.

A session never writes `Confirmed by owner` or `Owner rank`. If the docs check refuses, read the reason. It names a rule.
