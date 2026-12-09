---
paths:
  - "docs/**/*.md"
  - "README.md"
  - "CONTRIBUTING.md"
  - "storyboard/README.md"
---

# Writing docs

A summary of [doc 09 §11](../../docs/09-engineering-conventions.md#11-docs). If this file and the doc disagree, the doc is right. Fix this file.

## Before you edit

| Check | Why |
|---|---|
| Is it doc 01 or 02? Then stop. They change only through an accepted ADR (E-91). | They are the base every other doc rests on |
| Is it an Accepted ADR? Leave its decision as accepted. A new decision is a new ADR. | An ADR is a record of what was decided |
| Does the change conflict with an earlier doc? Stop and say so (E-90). | Docs are read in order. A later doc may not overrule an earlier one. |

## While you write

| Rule | ID |
|---|---|
| Label each statement: Invariant, Finding, Assumption or Open question | E-92 |
| A finding carries its URL and access date. Mark anything you did not read at the source. | E-92 |
| Cite only IDs that exist. Define a new ID once, in its home doc. | E-93 |
| Use the terms of doc 02 §7. Its deleted terms (prediction, alpha, portfolio, confidence, agent) are not used. | E-94 |
| Plain language. Short sentences. Tables for structure. Mermaid for diagrams. No marketing language. | E-94 |
| Keep the status line true: status, last updated, depends on | E-95 |
| An ADR has Status, Context, Options considered, Decision, Consequences. It is Proposed until the owner accepts it. | E-96 |
| The object maps under `.claude/map/` are generated. Never edit one. | E-98 |
| Never state a backtest as performance, and promise no return | RB-4, INV-026 |

## After you edit

1. Check every later doc. A change to 04 can break 05 to 09.
2. Update [07 traceability](../../docs/07-traceability.md) so it still traces.
3. Put what you could not resolve in [open questions](../../docs/open-questions.md).
4. If you added a doc or an ADR, or an ADR's status changed, update the README tables and `.claude/state.md` §2.4.
5. Regenerate the object maps, then run the docs check (E-98). Fix every finding. Do not add an exception to make it pass.

   ```text
   python .claude/skills/dl-validate/scripts/object_map.py
   python .claude/skills/dl-validate/scripts/check_docs.py
   ```

6. One commit per document (E-95). Commit only when the owner asks (E-104).

The docs check finds broken references. It cannot tell whether a claim is true. Read what you wrote against its source.
