# ADR-0011 · Engineering tools: test, lint, format, types, imports, secrets, hooks

Status: **Accepted** (owner, 2026-12-07, prompt #22) · Date: 2026-12-07 · Answers Q-14. Licences, versions and maintenance were not read at source when it was accepted; check each before the dependency is added (E-80). Prompted by the owner's request to start development (CLAUDE.md prompt log, #20).

The branch `dev-nm` also proposes an ADR-0011 (issue #3). The docs check allows no gap in ADR numbers, so whichever branch merges second renumbers.

## Context

- Doc 09 says what each check must do. It names no tool (doc 09 §1, "Tool names").
- BL-101 (story ST-101) builds the repository skeleton and CI. It cannot start until the tools are named (Q-14).
- The owner's ground rules need them: small units with unit tests (E-18, E-67), lint and format clean before a commit (E-12), strict types (E-11), checks run locally first (E-68), no secret displayed or committed (E-75, E-76).
- INV-024 needs an import check that fails the build (E-01, E-02).
- The working machine is Windows 11 with Python 3.12 (memory.md §2.2). A contributor may use another system.
- Nothing here costs money. Each tool named is open source. **Assumption:** licences, versions and current maintenance were not read at their source. That check comes before acceptance (E-92).

## Options considered

All judgements below are ours, not sourced findings.

| Need | Options | Chosen because |
|---|---|---|
| Test runner | pytest; unittest | **pytest.** Plain functions, fixtures and markers keep each unit's test short (E-18, E-67). unittest is in the standard library but wordier. |
| Linter and formatter | Ruff alone; flake8 with black and isort | **Ruff, for both.** One tool, one config file, one command. It holds the complexity and size limits as lint rules, and it applies the formatter's output (E-12). |
| Type checker | mypy; pyright | **mypy in strict mode.** It runs in Python with no second runtime. Pyright is faster but needs Node. Strict mode with no blanket ignore (E-11). |
| Import checker | import-linter; a script of our own; tach | **import-linter.** Its forbidden-import contracts state INV-024 directly (E-02). A script of ours would be code to test and keep. |
| Secret scan | gitleaks; detect-secrets; trufflehog | **gitleaks.** It scans staged changes, history and commit messages (E-75, E-76). The rule file must also cover logs and test reports; no scanner reads those for us. |
| Commit-hook runner | pre-commit; lefthook; hand-written git hooks | **pre-commit.** One file lists the hooks and pins their versions (E-81). It runs on Windows. Hooks live on each machine and can be skipped. CI repeats every check, so a skipped hook is caught there (E-68). |

## Decision

| ID | Decision | State |
|---|---|---|
| D1 | The test runner is pytest. | Accepted |
| D2 | Ruff lints and formats. | Accepted |
| D3 | mypy runs in strict mode. | Accepted |
| D4 | import-linter holds the package contracts of E-01 and E-02. | Accepted |
| D5 | gitleaks scans staged changes before a commit and the full history in CI. | Accepted |
| D6 | pre-commit runs the hooks. CI runs the same checks again. | Accepted |
| D7 | Starting limits for a "small" unit (T-16), as lint settings: cyclomatic complexity 10, 5 arguments, 30 statements per function. They are the owner's to set. They change only by a pull request that names the reason. | Accepted |
| D8 | A new tool, or a change of tool, is a new Proposed ADR (E-80). | Accepted |

D7 values come from nothing sourced. They are a start. The owner may set others.

## Left open

| Point | Why it is open |
|---|---|
| The lock-file tool (E-81) | Not in Q-14. Candidates are uv, pip-tools and Poetry. Decide before BL-101 writes a dependency list. |
| The one local command (E-68) | A task runner (make, nox, just) or `pre-commit run --all-files`. `make` is not standard on Windows. Decide with BL-101. |
| The vault product (T-15) | Belongs to the hosting decision (ADR-0007). |
| Mutation testing, coverage floors | Not needed to start. A floor is a threshold: it needs its own decision. |

## Consequences

- BL-101 can be written against named tools, and ST-101 can be redrafted with the format check, the secret scan, the hook and the size limits in its acceptance criteria (state.md §2.9, gap 18).
- A contributor installs Python, then the hooks, once. The setup is documented in CONTRIBUTING when BL-101 builds it.
- CI green on an empty change and red on a seeded fault is the proof the tools are wired, not their names.
- Accepting this ADR does not install anything. No dependency is added until a story is In sprint (dl-code).
- Each tool is open source and costs nothing. Check each licence before acceptance.

## What does not change

The invariants, the four gates, and doc 09's rules. The tools carry the rules out. They do not set them.
