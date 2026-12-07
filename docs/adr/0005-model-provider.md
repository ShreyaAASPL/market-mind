# ADR-0005 · LLM provider: Claude behind a thin interface

Status: **Proposed** (revised 2026-12-06 after ADR-0008) · No sign-up or spend until accepted

## Context

LLMs now do six jobs (doc 05 §2.2): transcribe facts, judge documents, match names, word claims, watch open recommendations, and write the operations digest. They never score, rank or decide (INV-020, INV-027). INV-014 needs a known training cutoff per model. INV-025 needs replay. Budget is not a constraint for now; baselines come later.

- **Finding F-022:** the current default Claude model is `claude-opus-5-5`, listed at USD 4 per million input tokens and USD 20 per million output tokens, with batch processing at half price. Current model IDs carry no dated snapshot suffix. The same reference says sampling settings such as temperature are not accepted on current models.
- **Unverified:** training cutoff dates. The reference we checked does not state them.
- **Unverified:** whether behaviour under one model ID is frozen.

## Options considered

| Option | For | Against |
|---|---|---|
| **Claude through the official SDK** | Schema-constrained output, document citations and batch processing are offered. | Output is not repeatable. Cutoff must be looked up. |
| Another hosted provider | Similar features. | No reason to prefer one yet. |
| Self-hosted open-weights model | Weights are fixed, so the version is truly pinned. | Hardware and operations. Quality on our tasks unknown (A-003). |
| An LLM as the predictor | Simple. | Rejected in ADR-0008: unrepeatable, and memory cannot be told from skill (F-001 to F-003). |

## Decision

1. All LLM calls go through one internal interface. Swapping providers changes one module.
2. Default provider and model: Claude, `claude-opus-5-5`, through the official SDK, for all six steps.
3. Each model is registered as a generative Model Version with its training cutoff from the provider's published documentation. Without a cutoff it cannot be used (INV-014).
4. Every call logs the model ID, full prompt, raw output, tokens and cost. Replay uses the log, never a new call (INV-025).
5. Backfilled transcription over history runs as batch jobs. Judgements are not backfilled before the model's cutoff (ADR-0006 §4).
6. Cost caps stay as a mechanism. The owner sets them per phase (OQ-014). Spend is logged per run so baseline budgets can be set from measured use.
7. Each step is measured on its gold set per model version (SC-8). A step that does not beat its rule-based baseline is switched off.

## Consequences

- A provider-announced model change is a new Model Version. Its judgements are a new feature version, and models trained on them are new trials (INV-012).
- A newer LLM has a later cutoff. Its judgements count only on documents after that date, so switching LLMs shortens the usable history of judgement features.
- Because behaviour under one model ID may drift, gold-set accuracy is re-measured on a schedule, and a drop raises an alert.
- Extraction that needs source spans and a strict schema in one call must be checked against the provider's current documentation before it is built.
- Only public documents and our own operational logs are sent to the provider (doc 05 §4).
