# ADR-0013 · Lock file, workspace layout and the one local command

Status: **Accepted** (owner, 2026-12-07, prompt #30) · Date: 2026-12-07 · Settles the points ADR-0011 left open, so that story ST-101 can be built (CLAUDE.md prompt log, #29).

## Context

- ADR-0011 names the checks and left open the lock-file tool and the "one local command" that doc 09 E-68 asks for. It also left the build backend open.
- Versions are pinned in a lock file (E-81). A new tool starts as a Proposed ADR (E-80).
- The working machine is Windows 11. It blocks the unsigned launcher programs that a virtual environment generates (`mypy.exe`, `lint-imports.exe`). A tool run as `python -m ...` is not blocked.
- Gitleaks is a Go program, not a Python package.

## Options considered

| Decision | Options | Chosen because |
|---|---|---|
| Lock file and workspace | uv with `uv.lock`; pip-tools; Poetry | **uv.** One tool resolves, locks and runs the three packages as a workspace. It was already on the machine. These are judgements, not sourced findings. |
| Build backend | hatchling; setuptools; uv's own backend | **hatchling.** Small, common, and it needs no configuration for a `src` layout. |
| One local command | A task runner (make, nox, just); `pre-commit run --all-files` | **`uv run python -m pre_commit run --all-files`.** The hooks already hold every check. A task runner would be a second list to keep in step. `make` is not standard on Windows. |
| How a tool starts | Its launcher program; `python -m` | **`python -m`.** It works where launchers are blocked. |
| Secret scan install | Through pre-commit's Go build; a pinned release binary | **A pinned release binary.** CI downloads it and checks its checksum. A developer installs the same version. |
| CI actions | By tag; by commit | **By commit,** with the tag in a comment. A moved tag cannot change what runs. |

## Decision

| ID | Decision | State |
|---|---|---|
| D1 | The workspace is managed with uv. `uv.lock` is committed and CI installs with `--locked`. | Accepted |
| D2 | The three packages build with hatchling. | Accepted |
| D3 | The one local command is `uv run python -m pre_commit run --all-files`. CI runs the same. | Accepted |
| D4 | Each tool runs as `python -m ...` inside its hook. | Accepted |
| D5 | Gitleaks 8.30.1 is installed from its release, with the checksum checked. | Accepted |
| D6 | GitHub Actions are pinned to a commit. | Accepted |

## Consequences

- A change to a hook, the workflow or the lock file is High tier (doc 08 §5).
- An upgrade is its own change (E-81).
- The gitleaks version is written in the workflow and in CONTRIBUTING. They must be changed together.
- **Not checked:** the licences of uv, hatchling and gitleaks were not read at their source (E-92).
- The secret scan sees committed history and staged changes. It does not read `.env`, which is never committed.

## What does not change

ADR-0011, ADR-0012 and doc 09. This ADR places the tools they name.
