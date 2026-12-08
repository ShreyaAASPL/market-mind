# ADR-0006 · Data: licensed point-in-time history plus forward collection

Status: **Proposed** (revised 2026-12-06 after ADR-0008) · No sign-up or data pull until accepted and the licence is read

## Context

ADR-0008 puts a trained model at the centre. A model cannot be trained on data that starts today, so history is now required. The earlier version of this ADR collected forward only, at zero cost; budget is no longer the constraint.

History is also where most false discoveries are made (F-002, F-005, F-006). This ADR reasons about what history is for, what it must contain, and what it cannot prove.

## Reasoning

### 1. What history is for, and what it is not for

```mermaid
flowchart LR
    H[(Licensed history)] --> T[Train models]
    H --> S[Select models walk-forward]
    F[(Forward record)] --> T
    F --> P[Prove an edge]
    F --> R[Performance shown to anyone]
```

History never reaches "prove" or "show".

| Use | History | Forward record | Why |
|---|---|---|---|
| Train | Yes | Yes, as it accrues | Training needs volume. |
| Select | Yes | – | Walk-forward ranks candidates cheaply. |
| Prove | **No** | Yes | Every look at history is a trial (INV-012). Only data that did not exist when the model was fixed is clean (INV-014). |
| Show | **Never** | Issued recommendations only | INV-026, RB-4. |

### 2. What history must contain

Each requirement comes from an invariant. A dataset that fails one is flagged or refused.

| ID | Requirement | Why | Failure it prevents |
|---|---|---|---|
| H-1 | Dead names: delisted, merged and bankrupt instruments, with their final returns | INV-011 | Returns biased upward by missing failures (F-007, F-029) |
| H-2 | Two clocks: fundamentals as first reported, with the public filing time; restatements as later records | INV-010 | Training on restated numbers no one had (F-030) |
| H-3 | Raw prices plus corporate actions, not only adjusted series | INV-010 | Adjusted series are rewritten after every later action. We adjust by code, as of each date. |
| H-4 | Stable identifiers through ticker changes and reuse | INV-011 | Joining one company's history to another's |
| H-5 | Historical index membership and benchmark levels | INV-011, 013 | Building a past universe from today's members |
| H-6 | Depth across several market regimes | INV-004 | A model fitted to one regime (F-002 used about two decades) |
| H-7 | A licence that permits model training, internal derived data, and says what happens if the system changes hands | F-035, OQ-012 | A trained model we may not use or transfer |

### 3. How much evidence history really holds

This is arithmetic, not a finding. A label over a horizon overlaps its neighbours, so periods are not independent.

| Horizon | Independent periods in 20 years |
|---|---|
| 1 month | 240 |
| 3 months | 80 |
| 6 months | 40 |
| 12 months | 20 |

Many stocks per date add information, but stocks move together, so the gain is far less than one-for-one. F-031 reports the same for long-horizon tests.

Consequences:

- Long horizons carry thin evidence. Their thresholds are higher and their models are trusted later.
- Short horizons mature first and are judged first.
- Validation leaves a gap of at least one horizon between training and test (F-024).

### 4. What history cannot give

| Limit | Why | What we do |
|---|---|---|
| LLM judgements on old documents | The LLM may know what happened next (INV-014, F-001, F-025). | Judgements count only on documents dated after that LLM's cutoff. Transcribed facts may be backfilled. |
| True past costs | Spreads, fees and taxes differed by era (INV-002). | Cost models are versioned by period. Old periods use conservative costs. |
| A market that no longer exists | Rules and participants change (INV-004). | Recent data is not allowed to be outvoted silently: validation reports results by period. |
| Certainty that the vendor is right | Vendor claims are not audits (F-030). | Admission tests on every dataset. |

### 5. Admission tests

Run by C-18 on every dataset, historical or forward, before it enters the store.

| Test | Passes if |
|---|---|
| Dead-name coverage | A sample of known delisted instruments is present, with final prices |
| Final returns | Delisted instruments have a last return, or are flagged for a conservative fill |
| Timestamp | Each fundamental carries a public availability time, not only a period-end date |
| Restatement | A known restated figure appears as two records, not one overwritten value |
| Corporate actions | Our code-adjusted series reconciles with the vendor's adjusted series |
| Identifier | A known reused ticker resolves to two instruments |
| Membership | A past index membership differs from today's where it should |
| Cross-source | Prices agree with a second source within tolerance on a sample |

Rows that fail H-1 to H-3 are stored with a bias flag and excluded from validation and evaluation. They may be used for exploration only.

## Options considered

| Option | For | Against |
|---|---|---|
| Forward collection only (earlier decision) | Clean by construction. Free. | No training set for years. |
| Free aggregator history | Quick. | Terms, restatement handling and dead-name coverage unknown. Likely to fail H-1 and H-2. |
| **Licensed point-in-time history plus forward collection** | Trains a model now. Vintages and dead names are the vendor's product. | Cost. Vendor dependence. Licence may limit training and transfer (F-035). |
| Build history ourselves from primary archives | Authoritative; free where public (F-019, F-032). | Heavy parsing. Prices are not in filings. Exchange terms may bar it (F-020). |

## Decision

1. **Use licensed point-in-time history for both markets**, chosen by admission test, not by reputation. Candidates include the standard research databases (F-033, F-034) and commercial point-in-time vendors. No vendor is named here; BL-004 runs the tests on trial samples and records the result.
2. **Use free primary sources where lawful:** SEC EDGAR filings and its XBRL data sets for US fundamentals (F-019, F-032); exchange and regulator disclosures for India once terms are read (F-020, F-036).
3. **Collect forward from day one**, stored raw with real retrieval times. Over time the forward store becomes the cleanest training data and the only proof.
4. **Read every licence first** for training, derived data and transfer (H-7, RB-6). No model is trained on data whose licence does not allow it.
5. **Start with shorter horizons** where history holds more independent evidence.
6. **Report walk-forward results by period**, never as one pooled number.

## Consequences

- There is a vendor cost and a dependence. A second source is kept for cross-checks.
- A model trained on licensed data may be encumbered when the system is handed to a buyer. This must be settled before training, not after (OQ-011, OQ-012).
- India's history may be thinner or harder to verify than the US (F-034, F-036). The India models may start later or on shorter history.
- LLM judgement features have little usable history, so early models lean on price and fundamental features (A-011).
- Showing exchange prices to users may need its own licence. S-11 must check before display.
- Raw licensed data is never committed to the repository or redistributed.

## Licence reading, first pass (BL-003)

Read on 2026-12-07 by a session through web search. **Each row is a search summary of the page named. The full text was not read at the source (E-92).** No vendor is named, so no vendor licence is read. BL-003 stays open.

| Source | What the summary says | Fit with H-7 and RB-6 | Page |
|---|---|---|---|
| SEC EDGAR (US filings, XBRL) | Up to 10 requests a second per user, whatever the number of machines. Every request declares a user agent with a company name and a contact address. Excess traffic can be limited or blocked. The limit may change. | Fair access, not a licence. Public filings. The collector (BL-108) must stay under the limit and declare itself. | [Accessing EDGAR data](https://www.sec.gov/search-filings/edgar-search-assistance/accessing-edgar-data); [Developer resources](https://www.sec.gov/about/developer-resources) |
| NSE (India) | Market data belongs to the exchange. Use, sharing and redistribution fall under its Data Sharing and Usage Policy. Historical order and trade data comes under a signed undertaking for internal use only, and bars use on simulation platforms. Derived data shared outside needs a separate agreement and fees. Terms may change on notice. | **Unresolved.** "Internal use" may cover training. Whether a trained model counts as derived data, and whether it can be handed to a buyer, is not answered. A "simulation platform" bar needs reading against paper trading. | [NSE data policy](https://www.nseindia.com/market-data/nse-data-policy); [Data Sharing and Usage Policy](https://nsearchives.nseindia.com/web/sites/default/files/inline-files/NSE_Data_Sharing%26Usage_Policy.pdf) |
| BSE (India) | Announcements are not verified by the exchange, and the user carries the risk. Commercial access is a paid datafeed. For international customers the licensor is Deutsche Börse, under a signed agreement. No page found says whether announcements may be reused commercially. | **Unresolved.** Reuse terms are not found. The exchange's data team would have to be asked. | [BSE market data products](https://www.bseindia.com/market_data_products.html); [Information products pricing](https://mock.bseindia.com/downloads1/Information_Products_Pricing_Sheet.pdf) |

What follows for the decision:

- A collector for US filings can be built under the fair-access limits. It needs no licence, but it must still pass admission (C-18).
- **No Indian exchange data is pulled or used for training** until the owner has the signed terms and has read them against model training and transfer (RB-6; OQ-012).
- The training and transfer questions need an answer in writing from each licensor. A session cannot settle them from public pages.
