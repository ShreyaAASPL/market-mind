# ADR-0024 · The recommender's code lives in `recommender/` at the repository root

Status: **Proposed** · Date: 2026-12-13 · In force from the owner's instruction (prompts #155, #156, #158 and #159). It adds one place for code to D6 of [ADR-0012](0012-data-schema-and-repository-layout.md), as [ADR-0017](0017-api-surface-first.md) D3 did for `src/`. It renames one backend and moves the layout of [ADR-0023](0023-one-interface-for-model-calls.md) D3, D7 and D8. The owner accepts or amends it under Q-44.

Labels as in doc 01. Each decision says whether it is the owner's or a session's design.

## Context

- The owner asked for the inference context "in /recommender", with the OpenRouter context and the LangGraph context kept apart (prompt #155). Then the owner asked for "the full implementation in recommender dir" (prompt #156).
- The owner's `/recommender` is the folder at the repository root. It already holds the recommender's schemas (prompt #124, "create it in /recommender/schemas") and the end-to-end results (prompt #146, "recommender/results.md").
- The session read it as the Python package `packages/generation/src/mm_generation/recommender/`. It put the OpenRouter backend in `backends/openrouter/` and LangGraph in one module of `backends/self_hosted/` (ADR-0023 D7). The owner did not find either folder (prompt #158, "the openrouter and langraph dirs are missing in recommender still") and said where they go (prompt #159, "keep it in the /recommender in repo root").
- That conflicts with an Accepted ADR. [ADR-0002](0002-language-python.md) and doc 09 E-01 put all code in three installable packages. ADR-0012 open point 1 says a fourth package needs a change to ADR-0002. This ADR is that change, for the recommender only. It adds a place for code, as ADR-0017 did. It removes nothing from ADR-0002.

## Options considered

| Option | Result |
|---|---|
| (a) Keep the code in the generation package (ADR-0002, E-01) | Rejected by the owner (prompts #158, #159). |
| (b) Keep the code in the generation package, with pointer pages in `recommender/` | Rejected. The owner asked for the code itself in `/recommender` (prompts #156, #159). |
| (c) A source layout inside the folder, `recommender/src/<package>/` | Not chosen. The backends would sit two levels deeper than the owner asked for. |
| (d) One sub-folder imported as a top-level package, such as `recommender/inference/` imported as `inference` | Not chosen. The name is generic, and the source map names a module by its path, so it would need a change to the harness. |
| (e) The folder is the package `recommender`, with one folder per backend inside it | Chosen. |

## Decision

| ID | Decision | State |
|---|---|---|
| D1 | The recommender's code lives in `recommender/` at the repository root, beside its schemas and results. The folder is the Python package `recommender`, in the workspace member `mm-recommender`. It is not one of the three packages of ADR-0002. This adds to ADR-0012 D6 and changes nothing else in it. | In force (prompts #156 and #159) |
| D2 | **One folder per backend, directly in `recommender/`**, named for its Backend value: `openrouter/` and `langgraph/`. Beside them sit `inference.py` (the interface, ST-117), `switch.py` (`gateway_for`, ST-118) and the three files both backends share: `common.py`, `completion.py` and `transport.py`. | Two folders: in force (prompts #155 and #158). The file names: a session's design. |
| D3 | **The second backend is named `langgraph`**, the owner's name for it (prompts #143, #155 and #158). It replaces `self_hosted` in ADR-0023 D3, D7 and D8. What it is does not change. LangGraph runs exactly one call, as a compiled graph of one node, against an open-weights model on our own server. The server serves the weights; LangGraph does not (Finding, ADR-0023 D3). The variables keep the names `LLM_SELF_HOSTED_BASE_URL` and `LLM_SELF_HOSTED_API_KEY`, because they name that server. | The name: the owner's. The variables: a session's design. |
| D4 | **The recommender is generation code** under INV-024. Each import contract that binds `mm_generation` binds it: evaluation never imports it, it imports nothing from evaluation, and the returns library imports neither. The dependency on LangGraph moves from the generation package to `mm-recommender`. | A session's design |
| D5 | **How it is found.** An editable install puts the repository root on the import path (`dev-mode-dirs`). A wheel ships only the Python files and `py.typed`, under `recommender/` (`sources`). Code imports it as `recommender.…`. A file in the folder is never run as a script: then the folder would come first on the path, and `langgraph/` would hide the LangGraph library. | A session's design |
| D6 | **Tests sit beside the mock's.** Unit and acceptance tests go in `tests/recommender/`, and integration tests in `tests/integration/` ([ADR-0019](0019-ci-categories-and-supply-chain.md) D2). | A session's design |

## Consequences

- The owner finds each context where they asked: `recommender/openrouter/` and `recommender/langgraph/`. `recommender/README.md` maps every file.
- The three-package rule has two exceptions, `src/` and `recommender/`. Both are recorded in doc 09 E-01.
- The project files are six. `recommender/pyproject.toml` carries the one version of [ADR-0021](0021-versioning.md) D2, and a version bump (D5) changes it too. The invariant test of versioning lists it.
- The repository root is on the import path in development. Each top-level folder there can be imported as a namespace package. No code imports one.
- No trust boundary moves (E-110). The code that crosses TB-2 changed folder, not boundary. Its STRIDE pass stays in ADR-0023.
- The acceptance tests of ST-117, ST-118 and ST-119 moved to `tests/recommender/acceptance/`, and were changed for the new names by a separate session (E-60). The stories' criteria name the new paths.
- These docs changed in the same pull request:

| Doc | Change |
|---|---|
| [09 §2](../09-engineering-conventions.md#2-layout-and-boundaries) E-01 | Names `recommender/` as the second place for code outside the three packages |
| [ADR-0023](0023-one-interface-for-model-calls.md) | The status line, D1, D3 and D7 note that this ADR amends D3's names and the layout of D7 and D8 |
| [ADR-0021](0021-versioning.md) | D2 and D5 count six project files |
| [06](../06-project-plan.md) | BL-119 notes the move |
| [07](../07-traceability.md) | A row for this ADR |
| [Open questions](../open-questions.md) | Q-44 added; Q-43 notes the rename |
| [README](../../README.md) | The ADR table |

- `CLAUDE.md`, the rule file `python.md` and the `dl-code` skill still say that the mock is the only application code. That has been out of date since ST-117. A session does not change the harness unasked. The change is proposed to the owner.

## What does not change

The interface of ADR-0023 D1 to D5, the rules of ADR-0008, the invariants, the primitives of doc 02 and the trust boundaries. The recommender's schemas and results stay where they were.
