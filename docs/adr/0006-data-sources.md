# ADR-0006 · Data sources: public primary sources, collected forward

Status: **Proposed** · Date: 2026-12-06 · No sign-up or data pull until approved

## Context

The system needs prices, corporate actions and filings for India and the US, point-in-time and including delisted names (INV-010, INV-011). There is no budget (OQ-006). Evaluation must use dates after the model cutoff anyway (INV-014), so the forward record matters more than history.

- **Finding F-019:** SEC EDGAR is open to automated access at up to 10 requests per second with a declared User-Agent.
- **Finding F-020:** NSE controls use and redistribution of its data and charges for commercial use. Terms for our use of the public daily files are not confirmed.
- **Unverified:** terms and coverage of every free US price source, and of BSE.

## Options considered

| Option | For | Against |
|---|---|---|
| Licensed point-in-time vendor | Vintages and delisted names done properly. | Costs money. |
| Free aggregator APIs | Quick to start. | Terms, restatement handling and delisted coverage unknown. A silent overwrite would break INV-010. |
| Official primary sources (regulator and exchange files) | Authoritative (doc 02 §5). | Exchange terms may restrict use (F-020). More parsing work. |
| Collect forward from day one | Zero cost. Point-in-time and survivorship-free by construction, because we record what was published each day. | No history. The record starts when we start. |

## Decision

1. **US filings:** SEC EDGAR directly, within its access rules (F-019).
2. **India filings and disclosures:** the exchange and regulator public systems, only after their terms are read (OQ-011).
3. **Prices and corporate actions, both markets:** no source is approved yet (OQ-010, OQ-011). Nothing is pulled until the terms are read and recorded here.
4. **Collect forward.** Every artefact is stored raw with its real retrieval time.
5. **History:** backfilled data may be used for evaluation only if it includes delisted names and carries original vintages. Otherwise it is labelled biased and is for exploration only.
6. A licensed vendor is revisited when there is a budget.

## Consequences

- The forward record cannot be hurried. Its length is set by the calendar (A-005).
- Short history limits which signals can be tried at first.
- Showing exchange prices to users may need a licence. S-09 must check before display.
- Raw licensed data is never committed to the repository or redistributed.
- BL-003 must close before any collector for prices is built.
