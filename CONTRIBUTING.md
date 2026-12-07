# Contributing

Read [README.md](README.md) and the docs in order before proposing a change.

## Flow

```mermaid
flowchart LR
    I[Open an issue] --> B[Branch from main]
    B --> C[Change + tests]
    C --> PR[Pull request]
    PR --> R{Review}
    R -- changes --> C
    R -- approved --> M[Merge]
```

## Rules

1. **Docs govern code.** A change that conflicts with `/docs` is wrong until the doc is changed first.
2. **01 and 02 change only through an ADR** in `docs/adr/`. New ADRs start as *Proposed*.
3. **Label every statement** in docs as Invariant, Finding, Assumption or Open question.
4. **Cite findings** with a URL and access date. Prefer primary sources. Mark anything unverified.
5. **Trace your work.** Pull requests name the invariants (INV-…) and primitives (PRIM-…) they touch.
6. **No secrets.** Never commit `.env`, keys or licensed vendor data.
7. **Plain language.** Short sentences. Tables for structured content. Mermaid for diagrams. No marketing language.

## Commits and pull requests

- One logical change per commit. Imperative subject line, e.g. `docs: add 03 problem statement`.
- Prefixes: `docs`, `feat`, `fix`, `test`, `chore`, `adr`.
- A pull request states what changed, why, and how it was checked.

## ADR format

`docs/adr/NNNN-short-title.md` with: Status, Context, Options considered, Decision, Consequences.

## Licence

Contributions are accepted under the [MIT licence](LICENSE).
