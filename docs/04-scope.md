# 04 · Scope

Status: Draft for review · Last updated: 2026-12-06 · Depends on: [01](01-epistemics.md), [02](02-ontology.md), [03](03-problem-statement.md)

## 1. In scope

Every item traces to doc 03.

| ID | Item | Traces to |
|---|---|---|
| S-01 | Two markets: listed equities in India and in the US. Separate universes, benchmarks, cost models and calendars. | 03 §2 (both user groups, both markets) |
| S-02 | Common equity only. One direction in v0: `buy`, meaning "expected to beat the benchmark, net of costs, over the horizon". | 03 §3 item 2; SC-5 |
| S-03 | A registered set of horizons (proposed: 1, 3, 6, 12 months). Users pick by filtering. | 03 §3 item 2; SC-7 |
| S-04 | Point-in-time store for prices, corporate actions and filings. | 03 §3 item 1; SC-1 |
| S-05 | LLM extraction from public documents. | 03 §2 (analysts); SC-8 |
| S-06 | Signals, ranking and a risk check. | 03 §3 item 4; SC-5, SC-6 |
| S-07 | Append-only ledger and human approval gate. | 03 §3 items 5–6; SC-6 |
| S-08 | Independent evaluation harness, naive baselines, forward paper trading. | 03 §3 item 7; SC-2, SC-5 |
| S-09 | Two read-only surfaces: a plain view for retail readers and a workbench for analysts and advisers. | 03 §2; SC-7 |
| S-10 | Evidence pack for buyers, generated from the ledger. | 03 §3 (idea-stage deliverable) |

## 2. Out of scope

| Item | Why |
|---|---|
| Order execution, brokerage, holding client money | Not needed to solve the problem in 03; adds regulated activity. |
| Portfolio construction, position sizing | Needs the user's circumstances (NC-3). |
| Personal advice, suitability, user financial profiles | NC-3. |
| Derivatives, leverage, short selling, intraday | Different risk and cost structure; not covered by 01's cost and risk reasoning. |
| Other asset classes (bonds, funds, crypto, FX) | Not in 03. |
| Trading our own capital | Not a chosen user (OQ-002). |
| Currency conversion across markets | Returns are measured in local currency against a local benchmark. |

## 3. Non-goals

- Maximising the number of recommendations or user engagement.
- Replacing the analyst. The human approver stays (INV-022).
- Autonomous release. Nothing is issued without approval.
- The highest backtested return. Forward results outrank backtests (INV-004).

## 4. v0 versus later

```mermaid
flowchart LR
    subgraph v0 ["v0: internal, paper only"]
        A[PIT store] --> B[Harness + baselines]
        B --> C[First signal family]
        C --> D[Forward paper record]
        D --> E[Evidence pack]
    end
    subgraph Later ["Later: needs posture decision"]
        F[Analyst workbench]
        G[Retail view]
        H[sell / avoid directions]
        I[More signal families]
    end
    E -->|OQ-004 decided, registered Actor, counsel review| Later
```

| Area | v0 | Later |
|---|---|---|
| Audience | The project and prospective buyers | Analysts/advisers, then retail readers |
| Release | None outside the project | Through a registered operator (A-006) |
| Direction | `buy` | `sell`, `avoid` |
| Data | Free primary sources, collected forward | Licensed point-in-time vendor |
| Approver | Owner (proposed, OQ-005) | Registered Actor per market |
| Surface | Command line and generated reports | Web surfaces (S-09) |

## 5. Regulatory boundary

Not legal advice. Counsel must confirm before any release. Sources are the findings in doc 01.

| Market | Rule that bites | Finding |
|---|---|---|
| India | Publishing stock recommendations needs research analyst registration. | F-014 |
| India | Advice for consideration needs investment adviser registration. | F-015 |
| India | AI use must be disclosed to clients; the registered party stays responsible. | F-008 |
| India | Performance claims are moving to verified-only (PaRRVA). | F-017 |
| India | Registered entities may not associate with unregistered advice-givers. | F-018 |
| US | Advising others on securities for compensation generally needs adviser registration. A narrow exclusion exists for bona fide, impersonal, regular publications. We do not rely on it without counsel. | F-016 |
| US | Hypothetical performance in adviser marketing is tightly conditioned. | F-011 |
| US | False AI claims have been penalised. | F-010 |
| Both | Final AI-specific rules are still moving (India: guidelines pending). | F-009 |

### Boundary rules

| ID | Rule | Holds until |
|---|---|---|
| RB-1 | No recommendation leaves the project. v0 is paper only. | OQ-004 is decided |
| RB-2 | No release in a market without a registered accountable Actor for that market and counsel review. | Always |
| RB-3 | No personalisation. The system stores no user financial profile. | A scope change through this doc |
| RB-4 | No performance statement except from scored ledger records. Backtests are never shown as performance. | Always (INV-026) |
| RB-5 | Every surface and document states that AI is used, how, and the non-claims of doc 03. | Always |

### How the two user types fit

| User | Their role | Who is accountable |
|---|---|---|
| Analyst or adviser | Operates the tool; is the approver (INV-022). | They are, under their own registration. |
| Retail reader | Reads issued recommendations and the full record. | The registered operator who released them (A-006). |

- **Assumption:** a registered operator exists before any release (A-006).
- **Open question:** regulatory posture (OQ-004) and who the buyers are (OQ-012).
