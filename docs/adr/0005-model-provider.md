# ADR-0005 · Model provider: Claude behind a thin interface

Status: **Proposed** · Date: 2026-12-06 · No sign-up or spend until approved

## Context

LLMs are used for two reading tasks only (doc 05 §2.2): extraction and claim wording. INV-014 needs a known training cutoff per model. INV-025 needs replay. There is no budget (OQ-006).

- **Finding F-022:** the current default Claude model is `claude-opus-5-5`, listed at USD 4 per million input tokens and USD 20 per million output tokens. Current model IDs carry no dated snapshot suffix. The same reference says sampling settings such as temperature are not accepted on current models.
- **Unverified:** training cutoff dates. The reference we checked does not state them.
- **Unverified:** whether behaviour under one model ID is frozen.

## Options considered

| Option | For | Against |
|---|---|---|
| Claude through the official SDK | Schema-constrained output, document citations and batch processing are offered. | Costs money per call. Output is not repeatable. Cutoff must be looked up. |
| Another hosted provider | Similar features. | Same costs and limits; no reason to prefer one yet. |
| Self-hosted open-weights model | Weights are fixed, so the model version is truly pinned. No per-call fee. | Needs hardware we do not have. Extraction quality unknown (A-003). |
| No LLM in the first signal family | Zero cost. Proves the harness first. | Defers the test of A-003. |

## Decision

1. All model calls go through one internal interface. Swapping providers changes one module.
2. Default provider and model: Claude, `claude-opus-5-5`, through the official SDK.
3. Each model is registered as a Model Version with its training cutoff taken from the provider's published documentation. Without a cutoff it cannot be used (INV-014).
4. Every call logs the model ID, full prompt, raw output, tokens and cost. Replay uses the log, never a new call (INV-025).
5. The cost cap defaults to zero. LLM steps stay off until the owner sets a budget.
6. Phases 1 and 2 need no LLM. The first signal family may use structured data only, so the harness is proven before any spend.

## Consequences

- No vendor account is needed until phase 3.
- A provider-announced model change is a new Model Version and a new set of trials (INV-012).
- A newer model has a later cutoff. It may only be evaluated on dates after that cutoff, so switching models restarts its forward record.
- Extraction that needs source spans and a strict schema in one call must be checked against the provider's current documentation before it is built.
- Only public documents are sent to the provider (doc 05 §4).
