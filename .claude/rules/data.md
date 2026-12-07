---
paths:
  - "**/*.sql"
  - "**/migrations/**"
  - "**/schema/**"
---

# Writing schema and queries

A summary of [doc 09 §5](../../docs/09-engineering-conventions.md#5-data-access-and-schema). If this file and the doc disagree, the doc is right. Fix this file.

A change to a schema is at least Medium tier. A change that touches the ledger, a rule table or access control is High tier ([doc 08 §5](../../docs/08-delivery-loop.md#5-risk-tiers-and-review)).

| Rule | ID |
|---|---|
| Record tables are insert-only. No update, delete or truncate, in code or in a migration. A correction is a new record that supersedes. | E-30 |
| Append-only is enforced by database permissions per role, not by convention | E-31 |
| A migration adds. It never rewrites or drops recorded data. | E-32 |
| Every read of observations, universes, features or labels passes `as_of` and returns only rows with `knowable_at <= as_of` | E-33 |
| `knowable_at` is the real retrieval or publication time, never the intended one | E-22 |
| Join instruments on internal IDs, never on tickers | E-34 |
| A universe is built as of a date and includes names that later delisted | E-35 |
| Rows flagged as biased are excluded from every validation and evaluation query | E-36 |
| Raw documents and model artefacts are stored by content hash. The database holds the hash. | E-37 |
| No table or field stores a user's financial profile. No path sends a recommendation outside the project. | E-38 |
| Values reach SQL as bound parameters, never by building a string | E-39 |
| Schema changes are numbered migration files | E-05 |

## Ask before you write

- Does this query have a "latest" default? Then it leaks. Take `as_of`.
- Does this migration change a row that already exists? Then it breaks the record. Add a new row.
- Does the generation role gain a right on an evaluation table, or the reverse? Then INV-024 is broken.
