# ADR-0003 · Storage: PostgreSQL plus content-addressed files

Status: **Proposed** · Date: 2026-12-06

## Context

Three stores must be insert-only by enforcement, not by habit: the point-in-time store, the recommendation ledger and the trial registry (INV-010, INV-012, INV-021). Generation and evaluation need different rights on them (doc 05 §4). Data volume is small: end-of-day rows for two markets.

## Options considered

| Option | For | Against |
|---|---|---|
| PostgreSQL, one instance | Per-role permissions can make a table insert-only. Transactions. Free. Widely known. | A server to run and back up. |
| SQLite | No server; one file. | No roles. Insert-only would rest on application code alone. |
| DuckDB with Parquet files | Fast analytics; simple files. | No roles; one writer at a time. |
| Cloud warehouse | Scales; managed. | Costs money; not needed at this size. |

These are judgements, not sourced findings.

## Decision

- PostgreSQL is the system of record for the point-in-time store, ledger, registries, run log and evaluation store.
- Separate schemas and database roles per doc 05 §4. No role holds update or delete rights on insert-only tables.
- Raw source documents are files named by their content hash. The database holds the hash and metadata.
- Parquet or DuckDB may be used as a derived, read-only cache for analysis. It is never a system of record.

## Consequences

- Insert-only is testable: a test attempts an update and must be refused (BL-011, BL-020).
- Backups are our job. The ledger's hash-chain head is also published outside the database.
- Moving to a managed PostgreSQL later needs no schema change.
