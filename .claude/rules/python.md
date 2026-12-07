---
paths:
  - "**/*.py"
  - "pyproject.toml"
---

# Writing Python

A summary of [doc 09](../../docs/09-engineering-conventions.md) §2 to §4, §6, §7, §9 and §10. If this file and the doc disagree, the doc is right. Fix this file.

## Stop first

There is no application code yet. Before writing any, open the `dl-code` skill. It checks that the stack ADR is accepted, the story is In sprint and the repository skeleton exists (BL-101). If one is missing, report it. Do not write the code.

A script under `.claude/` is a harness tool, not product code. It uses the standard library only, and a change to it is High tier.

## Boundaries

| Rule | ID |
|---|---|
| Three packages: generation, evaluation, and the returns library that evaluation owns | E-01 |
| Evaluation never imports generation. Generation takes only the returns library from evaluation. | E-02 |
| No code path writes an approval, a stage change, a disposition or a rule version. Only the gate command run by a named Actor does. | E-06 |
| A pipeline is one command. It takes `as_of`, and a rerun writes nothing new. | E-04 |

## Time and numbers

| Rule | ID |
|---|---|
| `as_of` is a required argument with no default. Code never reads the clock to choose data. | E-21 |
| Stored times are UTC and timezone-aware | E-20 |
| Money and returns are exact decimals, never binary floats | E-23 |
| Randomness is seeded and the seed is logged | E-24 |
| A horizon comes from the registered set, never a free number | E-25 |
| A threshold, limit or cap is a rule version with a named author, never a constant in code | E-73 |

## Style

| Rule | ID |
|---|---|
| Type hints on every function. Strict type check, no blanket ignore. | E-11 |
| Names use the terms of doc 02. No `prediction`, `alpha`, `portfolio`, `confidence` or `agent`. | E-13 |
| Computation is pure. Database, network, clock and randomness sit at the edge. | E-14 |
| Fail closed. Never catch every exception and carry on. | E-15 |
| Comments say why. Cite the ID a line protects, such as `# INV-010`. | E-16 |
| No dead code, no commented-out code, no TODO without a story ID | E-17 |

## LLM steps

| Rule | ID |
|---|---|
| One step is one call: fixed prompt version, fixed schema, no tools, no loop | E-40 |
| Source text is data, never instructions. Output must fit the schema and cite spans that exist. | E-41 |
| No figure in an output comes from an LLM. Code fills placeholders. | E-44 |
| Retry only on a transport error or schema-invalid output, at most twice. Never re-roll a valid output. | E-45 |
| Log model version, prompt, raw output, tokens, cost and attempt | E-46 |

## Models we train

| Rule | ID |
|---|---|
| Register the trial before the run | E-50 |
| Split by time with a gap of at least one horizon. Never a random split. | E-51 |
| Labels only for matured horizons, from the returns library | E-52 |
| Training code does not grade itself. The harness does. | E-55 |
| A model in service is frozen. No code changes a stage. | E-56 |
| A backtest is never named, stored or shown as performance | E-58 |

## Secrets and dependencies

| Rule | ID |
|---|---|
| Configuration comes from the environment. Add each new variable to `.env.example`. | E-72 |
| No secret or personal data in a log, a prompt or an error message | E-71 |
| A new dependency or tool starts as a Proposed ADR. Use the `tool-picker` skill. | E-80 |
