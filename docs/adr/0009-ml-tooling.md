# ADR-0009 · ML tooling: boring libraries, our own registry as the record

Status: **Proposed** · Date: 2026-12-06

## Context

ADR-0008 sets a model ladder: naive baselines, regularised linear models, then a calibrated gradient-boosted tree classifier. Training must be repeatable (INV-025). Every run is a registered trial (INV-012). Model stages change only by a named human (INV-027). Each score must be explained by code-computed attributions that become claims (INV-023).

- **Finding F-023:** trees and neural networks did best in the largest published comparison, and all methods agreed on the main predictors.

## Options considered

### Model libraries

| Option | For | Against |
|---|---|---|
| **A standard Python ML library for linear models, plus one gradient-boosting library** | Mature, widely used, run on ordinary hardware. Tree models have exact attribution methods. | Bit-for-bit repeatable training needs careful settings. |
| A deep-learning framework | Needed for rung 3. | More data, hardware and tuning than rungs 1 and 2 justify. Weaker attributions. |
| An automated ML service | Fast to a first model. | Hides trials (INV-012). Hard to replay (INV-025). |

### Experiment tracking and registry

| Option | For | Against |
|---|---|---|
| **Our own trial registry and model registry in PostgreSQL as the record, with an open-source tracking tool as a viewer** | The record is insert-only and role-controlled like the ledger. The tool gives charts and comparison. | Two places to write; the tool must never be treated as the authority. |
| A tracking tool as the system of record | Less to build. | Runs can be deleted or edited there, which breaks INV-012 and INV-027. |

These are judgements, not sourced findings.

## Decision

1. **Rung 1:** regularised logistic and linear regression from a standard Python ML library.
2. **Rung 2:** one gradient-boosting library for the tree classifier. Probabilities are calibrated on a later time slice than the one used for fitting.
3. **Attributions:** an exact tree attribution method, computed by code at scoring time and stored with the score.
4. **Repeatability:** pinned environment, recorded seed, recorded data snapshot. Settings for repeatable training are verified at build. If bit-for-bit is not achievable, the tolerance on validation metrics is registered in advance (SC-1).
5. **Record:** the trial registry (C-04) and model registry (C-12) in PostgreSQL are authoritative. An open-source tracking tool may mirror them for viewing. It is a carrier (doc 02 §5).
6. **Artefacts:** stored by content hash in object storage. A score names the hash that produced it.
7. Specific library names and versions are fixed in the repository's lock file when P3 starts, and recorded here.

## Consequences

- A training run that is not in the trial registry cannot be validated or promoted, whatever the tracking tool shows.
- Every hyperparameter search counts all its settings as trials. Wide searches raise the bar for everyone (INV-012).
- Calibration needs its own time slice, which shortens the data available for fitting.
- Rung 3 (multi-output, neural) needs a new ADR for libraries, hardware and attribution.
