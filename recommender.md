# Recommender: a crew of single-call steps around a point-in-time knowledge graph

Status: **Proposal for review.** It holds the detail behind [ADR-0022](docs/adr/0022-recommender-crew-and-knowledge-graph.md), which is Proposed. The owner chose this architecture, the reshaped form of a chief of staff with a crew, in prompt #116, and asked for four pillars in equal parts in prompt #117 · Prompts #112 to #118, 2026-12-11 and 2026-12-12 · Rewritten on `feature/74-recommender-crew-graph-adr`, cut from `dev` at `9767787` · Kept in the root for now, at the owner's request · Depends on: [01](docs/01-epistemics.md), [02](docs/02-ontology.md), [05](docs/05-architecture.md), [ADR-0003](docs/adr/0003-storage-postgresql.md), [ADR-0004](docs/adr/0004-orchestration.md), [ADR-0005](docs/adr/0005-model-provider.md), [ADR-0006](docs/adr/0006-data-sources.md), [ADR-0008](docs/adr/0008-ai-central-mlops.md), [ADR-0009](docs/adr/0009-ml-tooling.md), [research note](docs/research-qualitative-sources.md), [local-data MCP](tools/local-data-mcp/DOCUMENTATION.md)

Labels as in doc 01. **Finding**: sourced, with URL and access date. **(R)** marks a fact re-read at the source on that date; a fact without it came from an earlier research session's reading. **Assumption**: ours, including every design proposal. **Open question**: the owner's to answer.

## 0. In brief

| # | Result | Where |
|---|---|---|
| 1 | **The architecture.** The owner chose a crew of single-call LLM steps around a point-in-time knowledge graph. The "chief of staff" is code: a workflow that runs jobs in a fixed order. No LLM calls another, holds a tool or chooses what runs next. ADR-0022 records it, Proposed. | §1, §3 |
| 2 | **The crew.** Nine single-call steps: Triage, Matcher (L-3), Transcriber (L-1), Judge (L-2), a second reader from another model family, Wording (L-4), Thesis watcher (L-5), Digest (L-6) and Coverage review. Code builds each input packet and checks each output. The LLM writes only categories, quotes and choices from a list. | §4 |
| 3 | **The graph's primitives.** Six insert-only record types: a type registry, nodes, edges, facts, signal definitions and snapshots. Nodes are Issuers, Instruments, Source Documents, sectors and indices. Edges and facts are Observations that only code makes, from structured sources or from quotes that passed their checks. Every record has two clocks, `knowable_at` and `recorded_at`. They are PostgreSQL tables. | §5.2 to §5.6 |
| 4 | **Reading as of a date.** A record is knowable by its source's rule: a filing from its acceptance, a web page from its fetch. A run that makes drafts also needs the record to have been recorded by then. A backtest on backfilled records is research, never performance. A filing that stops naming a customer ends nothing. | §5.7 |
| 5 | **A graph that grows.** A new node kind, edge type, measure, source or signal is a new versioned row in the type registry, activated by the owner. No old record changes. Seven build steps lead from the ID map to one trained model per pillar. | §5.12, §5.13 |
| 6 | **Graph features** are computed by code: sector and peer momentum, customer momentum, events at linked issuers, ownership changes. Degree and centrality are not features, because they measure how much we collected. | §5.9 |
| 7 | **Four pillars in equal parts** (prompt #117): sentiment, historical data and outcomes, recent news, and financial reporting. Each signal belongs to one pillar. Each pillar's score is a rank across the universe, and the composite is their mean. The weights are a rule (G-4). An unconstrained model runs beside the composite as a challenger, reported to the owner. | §6 |
| 8 | **Depth.** Today only the historical pillar has years of data. All four exist only from 2026-12-10, for 60 US names, so the composite runs forward, in shadow, first. | §6.6 |
| 9 | **The web** is collected forward only, by code, from fixed query templates that take public identifiers only. A result is knowable from its fetch time. The search vendor is open (Q-42). OpenRouter's web plugin is never used. | §7 |
| 10 | **Learning** is three loops, each closed by a person: gold-set labelling, scheduled retraining with promotion at G-1, and coverage alerts. No model edits its own prompt, sources, templates or thresholds. | §8 |
| 11 | **Security.** No call has a tool, a plugin or a way out. Packets that hold untrusted text carry no internal data, except the thesis watcher's, whose output goes only to the alert queue. Every call asks for zero data retention. | §9 |
| 12 | **Models from OpenRouter.** Claude Haiku, Sonnet and Opus 5.5, pinned to Google Vertex, the only endpoint with both strict schemas and zero data retention for them. GPT-6.2 Sol and GPT-6 Luna as second readers. gpt-oss-120b and Gemma 4 for judgements on older documents. Prices and endpoints were read from OpenRouter's public API on 2026-12-12. | §10 |
| 13 | **Cost**, our arithmetic on assumed token counts: from about $0.20 per 1,000 triage calls to $22 per 1,000 filing sections transcribed by Sonnet. The second reader doubles its step's cost, so it starts on a sample. | §10.6 |
| 14 | **Nothing is called** until ADR-0022 and ADR-0005 are accepted, OpenRouter's terms are read and the owner sets a spend cap. Fifteen decisions wait on the owner. | §11 |

## 1. What is decided, and what is not

| Item | State | Record |
|---|---|---|
| The reshaped form: code orders single-call steps around a point-in-time graph | Chosen by the owner | Prompt #116 |
| Models chosen from OpenRouter | Asked by the owner | Prompt #116 |
| Four pillars in equal parts: sentiment, historical data and outcomes, recent news, financial reporting | Asked by the owner | Prompt #117; ADR-0022 D13 |
| Primitives for the graph, and a plan for a point-in-time graph that can grow | Asked by the owner; proposed here | Prompt #117; ADR-0022 D4 |
| The steps, the graph's records, the routing settings and the line-up | Proposed | ADR-0022, under Q-41 |
| A web search vendor | Open | Q-42 |
| The stack the design runs on: orchestration, model provider, data, ML tooling | Proposed | ADR-0004, 0005, 0006 and 0009 (Q-06) |

**No conflict with the docs.** The reshaped form fits ADR-0008 (Accepted) as it stands: one call, a fixed prompt, a fixed schema and no tools. Routing through OpenRouter departs from ADR-0005 D2 (Proposed), so ADR-0022 proposes amending it. Doc 05 changes only once the owner accepts ADR-0022. Docs 01 and 02 do not change.

**Words.** "Crew" and "chief of staff" are the owner's words. In the terms of doc 02, a member of the crew is an LLM step, and the chief of staff is the workflow of ADR-0004. A graph edge or fact is an Observation (PRIM-001), and a graph feature is a Signal (PRIM-008). A pillar is a named group of Signals, and the composite rule is a frozen Model Version (PRIM-009). The graph adds no primitive.

## 2. Where the data stands

### 2.1 The collector: the local-data MCP

Finding (read in `tools/local-data-mcp` on `dev`, 2026-12-11). A read-only MCP server over a local Postgres database. Collectors save public files, a loader rebuilds the tables, and a `pit` schema serves "as of" reads with two clocks and insert-only triggers.

| Fact | Value | Note |
|---|---|---|
| Tools | 53 registered in `server.py` | The README says 43. The README is stale. |
| Schemas | `explore`, `pit`, `registry`, `ops`, `graph`, `build` | `build` is where derived work goes |
| Point-in-time read | `pit.obs_as_of(t)`; `pit_*` tools; `pit_leak_check` | Matches INV-010 in spirit. A scratch store, not C-02. |
| Graph | `graph.company`, `graph.sector`, `graph.edge`: 557 companies in 54 sectors | Sectors come from today's index lists and SIC codes. **No supplier or customer links are loaded.** |
| Licence record | `training_allowed = unknown` for every source | `admission_report` fails the licence test, honestly |
| On this machine | No `data/raw`, no Docker, no `.mcp.json` | Not installed here. Nothing below was checked against a live database. |

### 2.2 Sources and history

As documented by the MCP's author (DOCUMENTATION §2 to §6). Not verified here.

| Source | What is saved | Depth | Two clocks | Use in this design |
|---|---|---|---|---|
| NSE daily prices | Raw OHLC, volume, every series | From 2010, about 2,200 trading days | `knowable_at` **assumed** next IST midnight | Price and liquidity features, once corporate actions apply (H-3) |
| NSE delivery, indices, F&O | Delivery %, index PE and PB, option chains | Saved days only | Assumed | Liquidity features |
| NSE delisted list; Nifty lists | Delisting dates; today's constituents | Current lists | Fetch time | Dead names, partly (H-1). `member_of` edges, flagged for survivorship (H-5). |
| Yahoo chart (unofficial) | Daily bars, splits, dividends | Nifty 500 and 60 US names | Assumed | Corporate actions; a cross-check |
| SEC submissions | Form, 8-K items, acceptance time, SIC code | About 108,000 records, 60 companies | **Yes** | Rule events; the L-2 baseline; `classified_in` edges dated by filing |
| SEC company facts (XBRL) | Facts as filed; restatements as new rows | 60 companies | **Yes** | US fundamentals |
| Google News RSS, Yahoo search-news | Headlines, source, time seen | From the first sweep (2026-12-10) | Feed publish time | Triage, L-2 and L-3 input. The ticker link is a search match, often wrong. |
| **Not collected** | Filing text, NSE and BSE announcements, transcripts, ownership filings, past index membership, supply links | – | – | NSE and BSE refuse automated clients. SEC archive text needs a declared contact (F-019). |

### 2.3 What the data means for the design

| # | Point | Consequence |
|---|---|---|
| 1 | No document text is stored | L-1 and retrieval have almost nothing to read. The first transcribed edges wait on SEC filing text. |
| 2 | The headline-to-ticker join is the weakest link | L-3 is the first useful LLM step |
| 3 | `registry.flag_rule` labels 8-K items and headline patterns | The baseline that L-2 must beat (SC-8) |
| 4 | Every source is `training_allowed = unknown` | No model is trained on this data (RB-6). Steps can be built and measured on it as exploration data. |
| 5 | The graph holds sectors from today's lists and no supply links | Graph features start with sector and peer, flagged for survivorship |
| 6 | The MCP is a session tool | In the pipeline no LLM calls an MCP tool. Code reads the store through `as_of`. |
| 7 | SEC requests send a browser-style user agent with no contact (`collect.py`) | Below what SEC asks of automated clients (F-019). The fix needs a contact in configuration, the owner's choice. |

## 3. The architecture

### 3.1 Shape

```mermaid
flowchart LR
    subgraph CTL["Control · code"]
        WF[Workflow, ADR-0004:<br/>jobs in a fixed order,<br/>budgets, a run log]
        CV[Coverage tables<br/>and rules]
    end
    subgraph COL["Collect · code · TB-1"]
        SRC[Feeds, filings,<br/>MCP sources] --> RAW[(Raw store:<br/>bytes, hash, fetch time)]
        WEB[Web search by<br/>fixed template] --> RAW
    end
    subgraph CREW["Read · single-call steps · TB-2"]
        TR[Triage] --> TX[L-1 Transcriber]
        TR --> JU[L-2 Judge]
        TX --> MA[L-3 Matcher]
        SR[Second reader]
    end
    CK{Checks · code}
    subgraph REC["Records · TB-3"]
        OBS[(Observations)]
        KG[(Point-in-time graph)]
    end
    subgraph DEC["Decide · trained model, code, rules"]
        FE[C-05 Features as of t] --> SC[C-06 Score, rank]
        SC --> RK[C-07 Risk check]
        RK --> DR[C-08 Draft,<br/>L-4 wording]
    end
    RAW --> TR
    TX --> CK
    JU --> CK
    MA --> CK
    SR --> CK
    CK --> OBS
    CK --> KG
    OBS --> FE
    KG --> FE
    DR --> G2{G-2 Approver}
    G2 --> LE[(C-10 Ledger)]
    LE --> TW[L-5 Thesis watcher]
    TW --> AQ[(C-17 Alert queue)]
    OBS --> CV
    KG --> CV
    CV --> AQ
    AQ --> G3{G-3 Disposer}
    WF -.-> SRC
    WF -.-> TR
    WF -.-> FE

    classDef crew fill:#eef,stroke:#446
    classDef human fill:#fee,stroke:#844
    class TR,TX,JU,MA,SR,TW crew
    class G2,G3 human
```

Blue is an LLM step. Red is a named person. The rest is code or a store. L-6, the digest, reads the run log and writes a summary for people; it sits outside this path.

### 3.2 Layers

| Layer | Parts | Who decides | Writes |
|---|---|---|---|
| Control | The workflow, job budgets, the run log (C-12) | Code | Runs (PRIM-010) |
| Collect | Collectors (C-01), the web collector, data admission (C-18) | Code | Source Documents (PRIM-002), raw bytes with a hash |
| Read | Triage, L-1, L-2, L-3 and the second reader | Nobody: every output is checked by code and stored as an Observation | Observations (PRIM-001), refusals |
| Relate | The graph builder | Code | Edges, as Observations of relations |
| Decide | Features (C-05), the trained model (C-06), the risk check (C-07) | The model artefact, code and rules (INV-020, INV-005) | Signals, scores, Risk Assessments |
| Explain | Claims from attributions; L-4 words them with placeholders | Code (INV-023) | Claims, Evidence Links |
| Approve | G-2 | A named person (INV-022) | The ledger (C-10) |
| Watch | L-5, coverage rules, Coverage review | People (G-3) | Alerts (PRIM-019) |
| Learn | The three loops of §8 | People (G-1, G-3, G-4) | Registered versions |

### 3.3 The control workflow: the "chief of staff"

Assumption. Each job is idempotent: a rerun with the same key writes nothing new (ADR-0004). Each job has a token budget. At its budget the job stops and raises an alert. The phase cap is the owner's (BL-005).

| Job | Trigger | Key | Reads | Writes |
|---|---|---|---|---|
| `collect.<source>` | A schedule per source | source, date | An outside source (TB-1) | Raw store |
| `collect.web` | A schedule; templates from the rule registry | template version, date | The search API (TB-1), once chosen | Raw store |
| `triage` | A new raw document | document hash, step version | Raw store | Document type, language, route |
| `read.<step>` | A routed document | document hash, step version, model version | The store as of the run | Observations, refusals |
| `graph.build` | New accepted transcriptions or structured records | observation IDs, builder version | Observations | Edges and facts, appended |
| `features` | Daily | date, feature version | The store and the graph as of `t` | Signals, pillar scores, the composite |
| `score`, `risk`, `draft` | Daily, per market and horizon | date, model version | Signals | Drafts and shadow drafts |
| `watch` | New documents about an open recommendation | recommendation, document hash | The ledger; retrieval as of `t` | Alerts |
| `coverage` | Daily | date, rule version | Run log, store, graph | Alerts |
| `digest` | Daily | date | Run log, audit report | The digest |
| `retrain` | A schedule | data snapshot, configuration | The store as of the snapshot | A Registered model version |

What the workflow never does: ask a model what to run next, add a source, change a template, or promote a model.

### 3.4 The recommender's inputs

Assumption. Each feature is a Signal (PRIM-008): a code version, its parameters, and a `knowable_at` equal to the latest of its inputs.

| Family | Examples | From | Pillar (§6) | Bound by cutoff? | Today |
|---|---|---|---|---|---|
| Price and liquidity | Momentum over 1, 3, 6 and 12 months; volatility; drawdown; traded value; delivery % | NSE prices and delivery; Yahoo | Historical data and outcomes | No | Yes, once corporate actions apply |
| Matured outcomes | The excess return, net of costs, that followed past events of each category | Prices and events, through the shared returns library | Historical data and outcomes | No; knowable only once the horizon ends | Once events and prices are joined |
| Fundamentals | Facts as first reported: growth, margins, accruals | SEC XBRL through `pit_fact` | Financial reporting | No | 60 US companies. India: none. |
| Transcribed facts | Results values, dividends, named customers | L-1 | Financial reporting | No | No document text yet |
| Event flags and news flow | 8-K item and headline flags; attention; novelty | `registry.flag_rule`; news feeds | Recent news | No | Yes, from 2026-12-10 |
| Judged events | Event categories over 30 and 90 days | L-2 with the second reader | Recent news | **Yes** | Headlines from the first sweep |
| Tone | Tone balance and its change | L-2 with the second reader | Sentiment | **Yes** | Headlines from the first sweep |
| Graph | §5.9 | The point-in-time graph | By feature (§5.9) | No, but edges must be dated | Sector and peer only, flagged for survivorship |

F-023 names momentum, liquidity and volatility as the predictors every method agreed on. They need no LLM. Graph and judged features earn their place only if a model with them beats one without, forward (A-011, SC-8, SC-9).

### 3.5 The recommender's output

The structured output already exists: `RecommendationDetail` in the API surface ([doc 10](docs/10-api-surface.md); `src/backend/models/schemas_ledger.py`). This design fills it and adds no field.

| Field | Filled by |
|---|---|
| `instrument`, `market`, `horizon`, `direction` (`buy` only) | Code, from the run and the registered horizon set |
| `terms`: benchmark, cost model, universe and risk policy versions | Code, from the rule registry, frozen at draft |
| `model`: `score`, `rank`, `universe_size` | The trained model, then code |
| `risk` | Code (C-07) |
| `claims[].text` | L-4 with placeholders; code fills the numbers |
| `claims[].evidence` | Code, each link checked (§4.5); graph edges cite their source span |
| `approval` | A named person (G-2). Never a model. |
| `outcome` | The harness (C-11), never generation |

## 4. The crew

### 4.1 The steps

| Step | Doc 05 | Reads | Writes | Code check | Bound by cutoff? | Model (§10.4) |
|---|---|---|---|---|---|---|
| Triage | New (ADR-0022 D2) | Source, form, title, first paragraphs | Document type, language, "about a listed issuer?", one basis paragraph | Enums. Code maps the type to a route by a registered rule. | No | Haiku 5.5 |
| Matcher | L-3 | A mention, its sentence, candidates from the ID map as of `t` | One candidate key, or `none` | The key is one it was given | No | Sonnet 5.5; GPT-6.2 Sol second |
| Transcriber | L-1 | Labelled paragraphs, retrieved for long filings; a fixed field list, edges included | Per field: paragraph, exact quote, or `not_found` | The quote is a verbatim substring. Code parses any number and builds any edge. | No | Sonnet 5.5; Opus 5.5 for long filings; GPT-6.2 Sol second |
| Judge | L-2 | Masked paragraphs; the 22 categories | Events: category, tone, materiality, paragraph, quote | Enums; the quote; code sets `at_or_before_cutoff` | **Yes** | Sonnet 5.5 forward, GPT-6 Luna second; gpt-oss-120b and Gemma 4 for older documents |
| Second reader | As the step it mirrors | The same packet | The same schema, from another model family | As above, then the rule of §4.6 | As the step it mirrors | §10.4 |
| Wording | L-4 | Attributions computed by code, with placeholders | Claim text with placeholders | No digit outside a placeholder | No | Haiku 5.5 |
| Thesis watcher | L-5 | Passages retrieved from new documents; the claims of an open recommendation | Per claim: contradicts, supports or unrelated, with a quote | The quote is in a retrieved passage. Output goes only to the alert queue. | **Yes** | Sonnet 5.5 |
| Digest | L-6 | Tables of the run log and audit, made by code | Headed bullets with placeholders | No digit outside a placeholder | No | Haiku 5.5 |
| Coverage review | New (ADR-0022 D2, D7) | Coverage rows made by code, with keys | Per row: a reason and an action, from enums | Keys are ones it was given. Added only if it beats the coverage rules. | No | Haiku 5.5 |

Not LLM steps: retrieval, the graph builder, graph features, the scorer (C-06), the ranker, the risk check (C-07) and every gate.

### 4.2 Envelope and payload

| Part | Written by | Holds |
|---|---|---|
| Envelope | Code | `call_id`, `run_id`, step, `prompt_version`, `schema_version`, `model_version_id`, `input_hash`, `document_hash`, `document_knowable_at`, `at_or_before_cutoff`, the retrieved set (passage IDs, scores, index snapshot), attempt, tokens, cost, latency, `served_by` (the provider and endpoint OpenRouter reports), `raw_output_hash`, check results |
| Model Version row (PRIM-009) | Code, from the registry | OpenRouter name, dated `canonical_slug`, provider slug and endpoint tag, precision for open weights, the parameters the endpoint supports, maker's cutoff, OpenRouter's `knowledge_cutoff`, `cutoff_used` |
| Payload | The LLM | Categories from enums, exact quotes, paragraph labels, choices from a list it was given. Nothing else. |

The model never writes a time stamp, an offset, an ID or a version. Code knows them better, and a model-written time stamp could leak.

### 4.3 Input packets

Assumption. Built by code from the store, as of the run's time. Paragraphs carry labels, so a quote can be found without the model writing offsets. A packet that holds outside text holds no internal data (§9).

```json
{
  "packet": "triage-in-v1",
  "source": "sec_archive",
  "form": "10-K",
  "title": "Annual report for the fiscal year ended December 31, 2025",
  "paragraphs": [
    { "id": "p1", "text": "[ISSUER] designs and sells ..." },
    { "id": "p2", "text": "Our largest customers are ..." }
  ],
  "types": ["annual_report", "quarterly_report", "current_report", "exchange_announcement",
            "press_release", "news_article", "transcript", "other"],
  "languages": ["en", "hi", "other"]
}
```

```json
{
  "packet": "transcribe-in-v1",
  "document_type": "annual_report",
  "fields": ["major_customer", "subsidiary", "dividend_per_share", "record_date"],
  "paragraphs": [
    { "id": "p7", "text": "Sales to Northwind Retail accounted for 18% of net sales in 2025." }
  ]
}
```

```json
{
  "packet": "matcher-in-v1",
  "market": "US",
  "as_of": "2026-02-20T21:30:00Z",
  "mention": "Northwind Retail",
  "sentence": "Sales to Northwind Retail accounted for 18% of net sales in 2025.",
  "candidates": [
    { "key": "c1", "legal_name": "Northwind Retail Group, Inc.", "tickers": ["NWRG"] },
    { "key": "c2", "legal_name": "Northwind Holdings Corp.", "tickers": ["NWH"] }
  ]
}
```

```json
{
  "packet": "judge-in-v1",
  "market": "IN",
  "document_type": "exchange_announcement",
  "masking": { "issuer": "[ISSUER]", "ticker": "[TICKER]", "people": "[PERSON]" },
  "paragraphs": [
    { "id": "p1", "text": "The Board of [ISSUER] at its meeting held today approved ..." },
    { "id": "p2", "text": "The Board recommended a final dividend ..." }
  ],
  "categories": "the 22 values of research note part 3, fixed in the prompt version"
}
```

```json
{
  "packet": "thesis-in-v1",
  "as_of": "2026-12-10T00:00:00Z",
  "claims": [ { "key": "k1", "text": "Management expects higher volumes this year." } ],
  "passages": [
    { "id": "r1", "document_type": "transcript", "text": "... we no longer expect volume growth ..." }
  ]
}
```

```json
{
  "packet": "coverage-in-v1",
  "as_of": "2026-12-12T00:00:00Z",
  "rows": [
    { "key": "r1", "issuer_key": "i1", "source": "sec_submissions",
      "expected": "10-Q due by 2026-11-10", "received": "none", "days_stale": "32" },
    { "key": "r2", "issuer_key": "i2", "source": "news_rss",
      "expected": "daily", "received": "none for 9 days", "days_stale": "9" }
  ],
  "reasons": ["filing_overdue", "feed_silent", "edges_missing", "sector_thin", "other"],
  "actions": ["check_collector", "check_source_terms", "check_identity", "no_action"]
}
```

The matcher sees short keys, never internal IDs, so it cannot invent one. Its candidates come from the ID map as of `as_of`. The coverage rows carry numbers as strings written by code; the model copies none of them. Every name in these examples is invented.

### 4.4 Output schemas

Assumption. Each output is validated against a JSON schema with `additionalProperties: false`. A value outside an enum is refused (E-41). One schema in full:

```json
{
  "$id": "judge-out-v1",
  "type": "object",
  "additionalProperties": false,
  "required": ["events", "no_event"],
  "properties": {
    "events": {
      "type": "array",
      "maxItems": 10,
      "items": {
        "type": "object",
        "additionalProperties": false,
        "required": ["category", "tone", "materiality", "paragraph", "quote"],
        "properties": {
          "category": { "enum": ["capital_action", "the other 21 values of Q-24"] },
          "tone": { "enum": ["positive", "negative", "neutral", "mixed"] },
          "materiality": { "enum": ["routine", "notable", "major"] },
          "paragraph": { "type": "string" },
          "quote": { "type": "string", "minLength": 3, "maxLength": 400 }
        }
      }
    },
    "no_event": { "type": "boolean" }
  }
}
```

A provider may ignore some keywords of a strict schema. Code validates the whole schema again, and checks that `paragraph` is one of the packet's labels.

The other outputs, by example:

```json
{ "schema": "triage-out-v1", "document_type": "annual_report", "language": "en",
  "about_listed_issuer": "yes", "basis_paragraph": "p1" }
```

```json
{
  "schema": "transcribe-out-v1",
  "fields": [
    { "field": "major_customer", "status": "found", "paragraph": "p7",
      "quote": "Sales to Northwind Retail accounted for 18% of net sales" },
    { "field": "record_date", "status": "not_found" }
  ]
}
```

```json
{ "schema": "matcher-out-v1", "choice": "c1", "basis_quote": "Northwind Retail" }
```

```json
{
  "schema": "judge-out-v1",
  "events": [
    { "category": "capital_action", "tone": "positive", "materiality": "notable",
      "paragraph": "p2", "quote": "The Board recommended a final dividend" }
  ],
  "no_event": false
}
```

```json
{ "schema": "thesis-out-v1",
  "verdicts": [ { "claim_key": "k1", "verdict": "contradicts", "passage": "r1",
                  "quote": "we no longer expect volume growth" } ] }
```

```json
{ "schema": "wording-out-v1",
  "claims": [ { "attribution_key": "a1",
                "text": "Six-month price momentum of {m6} raised the score.",
                "placeholders": ["{m6}"] } ] }
```

```json
{ "schema": "coverage-out-v1",
  "alerts": [ { "row": "r1", "reason": "filing_overdue", "action": "check_collector" } ] }
```

Numbers and edges come from code, never from the model. "18%" lives only inside a quote copied from the source. Code parses it into `share_of_sales` 0.18 and stores it with the edge (INV-020). When the filing names no customer ("Customer A"), L-3 returns `none` and no edge is made.

### 4.5 Checks code runs on every output

| Check | Rule | On failure |
|---|---|---|
| Schema, enum | Validates against the step's schema version | Retry, at most twice (E-45). Then refused and logged. |
| Quote | A verbatim substring of the labelled paragraph or passage, after a fixed whitespace rule. Code records the offsets. | Refused, not retried: a retry of a valid output is a re-roll (INV-012) |
| Choice | The key is one the step was given | Refused |
| Numerals | No digit in L-4 or L-6 text outside a placeholder | Refused |
| Cutoff | `at_or_before_cutoff = document_knowable_at <= cutoff_used`, set by code | Stored, flagged, kept out of training and evaluation (INV-014, E-43) |
| Served by | The provider and endpoint OpenRouter reports match the Model Version row | Refused and logged; an alert |
| Retrieval | Every retrieved passage has `knowable_at <= as_of`; the set is logged | The call is not made |
| Edge and fact | `knowable_at` follows the source's declared rule (§5.7): never before the source's time, nor before the date of the ID map the match used | Refused |
| Evidence | Each link's span exists and its observation's `knowable_at <= as_of` | The claim is refused; the draft is blocked (INV-023) |
| Replay | Raw output and its hash are logged before any check | Replay reads the log and never calls again (INV-025) |

### 4.6 The second reader

Two model families read the same packet. The combining rule is registered before any output is seen, so this is not a re-roll.

| Step | Both agree | They disagree |
|---|---|---|
| L-1 | Both quotes parse to the same value: accepted | `disputed`: kept out of features, sent to the gold-set queue (§8, loop 1) |
| L-2 | A category both found is accepted; tone and materiality when equal | A category only one found is `disputed` |
| L-3 | The same issuer: accepted | `none`: no link and no edge |

A second reading counts only where both readers are eligible: for L-2, after both models' `cutoff_used` (§10.3). It doubles the step's cost, so it starts on a sample to measure the agreement rate.

## 5. The point-in-time knowledge graph

### 5.1 What it is

Assumption. The graph is a view over Observations, read as of a date. It answers "which issuers are linked to this one, as we knew it then?" without asking a model. It is not GraphRAG: no generated summary enters it (Appendix A).

### 5.2 Primitives and data structures

Assumption. Six record types make up the graph and the definitions it feeds. All are insert-only. Each record carries two clocks: `knowable_at`, when the world could have known it, and `recorded_at`, when we wrote it. A correction is a new record that `supersedes` the old one (INV-010).

```mermaid
erDiagram
    GRAPH_TYPE ||--o{ NODE : "is the kind of"
    GRAPH_TYPE ||--o{ EDGE : "is the type of"
    GRAPH_TYPE ||--o{ FACT : "is the measure of"
    NODE ||--o{ EDGE : "starts"
    NODE ||--o{ EDGE : "ends"
    NODE ||--o{ FACT : "is the subject of"
    SIGNAL_DEF }o--o{ GRAPH_TYPE : "reads"
    SNAPSHOT }o--o{ EDGE : "fixes"
    SNAPSHOT }o--o{ FACT : "fixes"
    GRAPH_TYPE {
        string type_id PK
        string family
        string name
        int version
        string pillar
        string record_class
        string knowable_rule
        bool cutoff_bound
        string status
    }
    NODE {
        string node_id PK
        string type_id FK
        string natural_key
        timestamp valid_from
        timestamp valid_to
        timestamp knowable_at
        timestamp recorded_at
    }
    EDGE {
        string edge_id PK
        string edge_key
        string type_id FK
        string from_node FK
        string to_node FK
        timestamp valid_from
        timestamp valid_to
        timestamp knowable_at
        timestamp recorded_at
        string status
    }
    FACT {
        string fact_id PK
        string node_id FK
        string type_id FK
        string value
        string unit
        date period_end
        timestamp knowable_at
        timestamp recorded_at
        string source_document_hash
        string made_by
    }
    SIGNAL_DEF {
        string signal_id PK
        int version
        string pillar
        string direction
        string window
        string code_version
    }
    SNAPSHOT {
        string snapshot_id PK
        timestamp as_of
        string mode
        string records_hash
    }
```

| Record | Holds | Doc 02 | Written by | Examples |
|---|---|---|---|---|
| `graph_type` | The type registry: every node kind, edge type and fact measure, with:<br/>- its version and its pillar<br/>- its class: `structured`, `transcribed`, `judged` or `computed`<br/>- the rule that sets its `knowable_at`<br/>- whether a model's cutoff binds it<br/>- its status: `proposed`, `active` or `retired` | Part of the rule registry | A person proposes it; the owner activates it (G-4) | `edge:customer_of:v1`, `fact:tone:v1` |
| `node` | One thing: an Issuer, an Instrument, a Source Document, a sector or an index | PRIM-003, PRIM-004, PRIM-002; a classification value | Code, from the ID map or the document store | `issuer:…`, `document:sha256:…` |
| `edge` | A relation between two nodes, with its source and span (§5.5) | An Observation (PRIM-001) of a relation | Code only | `customer_of`, `mentions` |
| `fact` | A value about one node: a price, a reported figure, an event, a tone, a matured outcome. It carries its source document, span, period and the step or parser that made it. | An Observation (PRIM-001) | Code. L-1 and L-2 outputs enter only after their checks. | A close; revenue as first reported; `tone` `negative` |
| `signal_def` | How a Signal is computed from the graph as of `t`: the types it reads, hops, window, direction, its one pillar, and the code version | The definition of a Signal (PRIM-008) | A registered trial (INV-012) | `news.attention_30d:v1` |
| `snapshot` | The records a run read: `as_of`, the mode (`live` or `research`, §5.7) and the hash of the record IDs | Part of a Run (PRIM-010) | Code, per run | Replay (INV-025) |

A fact about an issuer that comes from a document, such as a tone, names the issuer as its node and the document as its source. The document is also a node, so "news about this issuer and its customers" is a query on the graph.

Values computed from the graph are not graph records: Signals, pillar scores and the composite. C-05 stores each of them with its `signal_def` version and its snapshot.

### 5.3 Nodes

| Kind | Primitive | Key | From |
|---|---|---|---|
| Issuer | PRIM-003 | The ID map (H-4): SEC CIK; NSE symbol and ISIN | The ID map, by code |
| Instrument | PRIM-004 | The ID map | The ID map, by code |
| Source Document | PRIM-002 | The content hash | The document store (ADR-0003), by code |
| Sector | A classification value | SIC code (US); NSE industry (IN) | Structured sources |
| Index | A list | The index name | Today's lists, until a dated source exists (H-5) |

There are no person nodes in v0. Directors and officers would bring personal data and a new matching problem.

### 5.4 Edges

| Type | From → to | US source | India source | Made by |
|---|---|---|---|---|
| `listed_as` | Issuer → Instrument | The ID map | The ID map | Code |
| `classified_in` | Issuer → Sector | SIC code in SEC submissions, dated by filing | NSE industry, from today's lists (flagged) | Code |
| `member_of` | Instrument → Index | Not collected | Today's Nifty lists (flagged) | Code |
| `customer_of` | Issuer → Issuer | 10-K text: named major customers | Related-party filings, once collected (Q-28) | L-1 quote, L-3 match, code |
| `subsidiary_of` | Issuer → Issuer | 10-K Exhibit 21 | Annual report lists, once collected | L-1 quote, L-3 match, code |
| `owns_stake_in` | Issuer → Issuer | SEC 13D and 13G, which are structured | Shareholding pattern, once collected | Code |
| `related_party_of` | Issuer → Issuer | – | Related-party disclosures, once collected | L-1 quote, L-3 match, code |
| `mentions` | Source Document → Issuer | News, filings | News, announcements | L-3 match, code |
| `filed_by` | Source Document → Issuer | SEC submissions | Exchange filings, once collected | Code |

Peers are not stored. Code derives them from `classified_in` as of `t`. Events and tone found by L-2 are facts about one issuer, with the document as their source, not edges. The graph spreads them along edges when features are computed (§5.9).

**Finding:** a US company must disclose a customer at 10% or more of revenue, but need not name it ([PwC on ASC 280-10-50-42](https://viewpoint.pwc.com/dt/us/en/pwc/accounting_guides/financial_statement_/financial_statement___18_US/chapter_25_segment_r_US/257a_segment_asu_23_07.html), secondary, accessed 2026-12-11). Since 2020, Regulation S-K asks only for material dependence on customers ([17 CFR 229.101](https://www.law.cornell.edu/cfr/text/17/229.101), accessed 2026-12-11). So many links yield no edge, and `customer_of` covers only the customers a filing chooses to name.

### 5.5 The record of an edge

Assumption. Insert-only, with two clocks, like the rest of the store (ADR-0003, ADR-0012).

| Column | Holds |
|---|---|
| `edge_id` | The record's ID |
| `edge_key` | The relation's identity: type, from node, to node. Several records share it over time. |
| `type`, `from_node`, `to_node` | As §5.4 |
| `valid_from`, `valid_to` | When the relation held, as the source states it. `valid_to` is empty while open. |
| `knowable_at` | By the source's declared rule (§5.7): the later of the source's time (its fetch time, for a source without a trusted time) and the date of the ID map the match used |
| `recorded_at` | When we wrote the record |
| `status` | `accepted`, `disputed`, `not_reaffirmed` or `ended` |
| `source_document_hash`, `source_kind` | The Source Document; `structured` or `transcribed` |
| `span` | Paragraph label and offsets, for a transcribed edge |
| `extractor` | The parser version, or the L-1 `call_id` |
| `matcher` | The L-3 `call_id`; empty for a structured edge |
| `second_readers` | The second reader's `call_id`s, if any |
| `attributes` | Values that code parsed from the quote, such as `share_of_sales`, with the quote they came from |
| `supersedes` | The `edge_id` this record corrects, if any |
| `run_id` | The run that wrote it |

An example, written by code:

```json
{
  "edge_id": "e-000123",
  "edge_key": "customer_of:i-supplier:i-customer",
  "type": "customer_of",
  "from_node": "issuer:i-supplier",
  "to_node": "issuer:i-customer",
  "valid_from": "2025-01-01",
  "valid_to": null,
  "knowable_at": "2026-02-20T21:30:00Z",
  "status": "accepted",
  "source_document_hash": "sha256:…",
  "source_kind": "transcribed",
  "span": { "paragraph": "p7", "start": 0, "end": 56 },
  "extractor": "call:L-1:…",
  "matcher": "call:L-3:…",
  "attributes": { "share_of_sales": { "value": "0.18", "parsed_by": "code" } },
  "supersedes": null
}
```

### 5.6 How an edge is made

```mermaid
sequenceDiagram
    participant W as Workflow
    participant T as Triage
    participant X as L-1 Transcriber
    participant M as L-3 Matcher
    participant C as Checks
    participant G as Graph tables
    W->>T: Packet with source, form and first paragraphs
    T-->>C: Type, language, about a listed issuer
    C->>W: Route by a registered rule
    W->>X: Labelled paragraphs and the field list
    X-->>C: Field major_customer with paragraph and quote
    C->>C: Quote is verbatim, offsets recorded
    W->>M: The name in the quote, candidates from the ID map as of t
    M-->>C: One candidate key, or none
    C->>G: Append the edge, knowable_at by the source's rule, recorded_at now
    Note over C,G: A refused check or none makes no edge
```

### 5.7 Reading the graph as of a date

Assumption.

**When a record becomes knowable.** Each type declares its rule in `graph_type`.

| Source | `knowable_at` |
|---|---|
| A regulator's filing (SEC) | Its acceptance time |
| An exchange announcement | The exchange's time stamp, once Q-28 confirms it |
| A news feed, a web page | The fetch time |
| A transcribed or matched record | The later of its source's time and the date of the ID map the match used |
| A computed fact, such as a matured outcome | The latest `knowable_at` of its inputs, and never before its horizon ends (INV-014) |

So an SEC filing from 2020 that is fetched and transcribed in 2027 is knowable from its acceptance in 2020, and recorded in 2027.

**Two modes.**

| Mode | Reads the records with | Used by |
|---|---|---|
| `live` | `knowable_at <= t` **and** `recorded_at <= t` | Runs that make drafts: what the system actually knew |
| `research` | `knowable_at <= t` | Backtests and trials. A record with `recorded_at > t` was backfilled. A result that uses one is research, never performance (RB-4). |

**The rule for `as_of = t`**, the same for nodes, edges and facts:

1. For each key (`edge_key`, or the node and measure of a fact), take the latest record that the mode admits.
2. It holds at `t` if its `status` is `accepted`, `valid_from <= t`, and `valid_to` is empty or later than `t`.
3. A `disputed` record never holds. A `not_reaffirmed` edge holds only if the feature's registered rule allows it (§11, decision 12).

An example: one supplier, one customer.

| Date | Event | What a read as of that date sees |
|---|---|---|
| 2025-06-01 | The relation already holds, but no filing says so yet | No edge. The FY2025 10-K is not yet filed. |
| 2026-02-20 | The FY2025 10-K names the customer at 18% of net sales | From here: `customer_of`, `valid_from` 2025-01-01, `share_of_sales` 0.18 |
| 2027-02-18 | The FY2026 10-K does not name it | A new record, `not_reaffirmed`, knowable from 2027-02-18. The customer may have fallen below 10%, so nothing is ended. |
| 2027-05-02 | A news article says the contract ended in April 2027 | It goes through Triage, L-1 and L-3 like any document. If accepted: a new record, `ended`, `valid_to` 2027-04-30, knowable from the fetch. |

A backtest dated 2025-06-01 never sees the 2026 edge, even though `valid_from` is earlier. That is the look-ahead through edges that the best-known stock-graph paper did not guard against (Appendix A).

### 5.8 Identity

The ID map (H-4) is the graph's backbone. Every node key comes from it, and L-3 chooses only among its candidates as of `t`. A ticker change is a new `listed_as` record. A merger ends edges and starts new ones, each dated by its filing. The MCP's `graph` schema (557 companies, 54 sectors) is a scratch store: the product graph lives in the store (C-02), behind `as_of`.

### 5.9 Graph features

Assumption. Code computes each feature as of `t`, and each feature set is a registered trial (INV-012).

| Feature | Definition | Edges | Bound by cutoff? | Risk |
|---|---|---|---|---|
| Sector momentum | Mean 6-month return of the other issuers in the sector | `classified_in` | No | Today's lists carry survivorship (H-5) |
| Peer momentum | The same, within one index and sector | `classified_in`, `member_of` | No | The same |
| Customer momentum | Mean 1-month return of an issuer's customers, weighted by `share_of_sales` where a quote gives it, else equal | `customer_of` | No | Few named customers. **Finding:** customer returns predict supplier returns ([Cohen and Frazzini, 2008](https://doi.org/10.1111/j.1540-6261.2008.01379.x)), but that 1.55% a month is a long-short result, and a replication finds it smaller after publication ([Pinchuk, 2023](https://arxiv.org/abs/2301.11394)). |
| Linked events | L-2 adverse events at customers, suppliers and related parties in the last 30 days | `customer_of`, `related_party_of` | **Yes**, through L-2 | Only inside the judgement window |
| Ownership change | New 13D or 13G filings on the issuer in the last 90 days | `owns_stake_in` | No | US only, once collected |
| **Not features in v0** | Degree, centrality, counts of co-mentions | – | – | They measure how much we collected, and collection follows the news (INV-011) |

Each feature belongs to one pillar (§6.2): sector, peer and customer momentum to historical data and outcomes; linked events to recent news; ownership change to financial reporting.

A graph neural network stays at rung 3. It needs its own ADR and must beat rung 2 forward first (ADR-0009).

### 5.10 Checks on the graph

| Check | Rule | On failure |
|---|---|---|
| No edge from memory | Every edge has a structured source or a verified quote and a match | Refused |
| No early edge | `knowable_at` is at or after its source's | Refused |
| Disputed edges | Kept, never used by a feature | – |
| Survivorship | An edge from today's lists carries the flag; a feature that uses it carries it too | Reported with every trial |
| Churn | Edges added or ended per day, by source, against a registered band | An alert (C-17) |
| Orphans | An edge whose node left the ID map | An alert |
| Replay | A graph snapshot is named by the hash of its records up to `t` | – |

### 5.11 Storage

Assumption. Tables in PostgreSQL (ADR-0003, Accepted), insert-only, read through `as_of`. Two hops, such as a customer's customer, are one recursive query. No graph database in v0: it would be a new tool, needing its own ADR. §5.12 gives the scale.

### 5.12 Expanding the graph

Assumption. The graph grows by adding rows, never by changing old ones.

| Change | How | Who |
|---|---|---|
| A new node kind, edge type or fact measure | A new `graph_type` row, `proposed`, with its schema, class, pillar and `knowable_at` rule, and a builder version. It is tried on a sample, then made `active`. | The owner activates it (G-4) if it feeds a signal |
| A new version of a type | A new row. Old records keep their version, and readers name the version they read. | As above |
| A new source | Data admission (C-18), with its terms read (ADR-0006) and its `knowable_at` rule declared | The owner |
| A new signal | A `signal_def` row with its one pillar and its direction, as a registered trial (INV-012) | The owner activates it (G-4) |
| A new pillar | The weights move from a quarter to a fifth | The owner (G-4), with an amendment of ADR-0022 D13 |
| A retired type | Its status becomes `retired` and its records stay. The signals that read it are retired first. | The owner |
| A backfill of a new type | Allowed for `structured` and `transcribed` records, which are checked against their source. A `judged` record counts only after the model's cutoff (INV-014). Each backfilled record carries the date we wrote it as its `recorded_at`. | Code, once the type is active |

**Scale**, our arithmetic. About 560 instruments × 250 trading days × 10 measures is about 1.4 million price facts a year. Edges and document facts add less. That fits PostgreSQL with:

- partitions by the month of `knowable_at`
- indexes on `(edge_key, knowable_at)` and `(node_id, type_id, knowable_at)`
- a daily "as of" table for fast reads, which is derived from the records, rebuilt at will and never the record

If the graph outgrows that, a graph database may mirror it as a carrier, under its own ADR. PostgreSQL stays the record.

### 5.13 Build plan

Assumption. Each step waits on what its last column names. §10.7 places these steps among the model trials.

| Step | Delivers | Pillar | Needs |
|---|---|---|---|
| 1 | The six record types; the "as of" reads in both modes; nodes from the ID map; `listed_as` and `classified_in` edges | – | ADR-0022 and ADR-0004 accepted; the ID map (H-4) |
| 2 | Price and volume facts; matured outcomes from the shared returns library | Historical data and outcomes | Licensed history (ADR-0006); corporate actions (H-3) |
| 3 | XBRL facts as first reported, and filing events. Then L-1 facts, with `customer_of` and `subsidiary_of` edges. | Financial reporting | The SEC contact (§11, decision 10); the L-1 trial |
| 4 | News documents as nodes; `mentions` edges by L-3; event facts by rules, then L-2 categories | Recent news | The Triage, L-3 and L-2 trials |
| 5 | Tone facts by L-2, forward; gpt-oss over filings after 30 Sep 2024 | Sentiment | Q-24, Q-25, Q-27 |
| 6 | `signal_def` rows for each pillar; the rung 0 composite, in shadow | All four | The gold-set gates (Q-26); a spend cap |
| 7 | The web collector; signals that travel along edges; one rung 1 and one rung 2 model per pillar | All four | Q-42; data licensed for training (RB-6) |

## 6. The four pillars, in equal parts

The owner's direction (prompt #117): sentiment, historical data and outcomes, recent news, and financial reporting carry equal weight. ADR-0022 D13 records it. What follows is a proposal (Assumption) unless it is labelled otherwise.

### 6.1 The pillars

| Pillar | Weight | The question | Graph records it reads | Example signals | Class | Bound by cutoff? |
|---|---|---|---|---|---|---|
| Sentiment | 1/4 | How do the issuer and the press speak of it? | `tone` facts from L-2 on news, filings and transcripts; `mentions` and relation edges | Tone balance over 30 days; tone weighted by materiality over 90 days; tone against the issuer's own last year; tone at linked issuers | Judged | **Yes** |
| Historical data and outcomes | 1/4 | What did prices do, and what followed similar moments before? | Price and volume facts; matured outcome facts; `classified_in` and `customer_of` edges | Momentum over 1, 3, 6 and 12 months; volatility; drawdown; liquidity; the matured excess return after past events of the same category; sector, peer and customer momentum | Structured, computed | No |
| Recent news | 1/4 | What has happened lately, and how much attention is there? | News Source Documents; `mentions` edges; event facts | Events by category over 7 and 30 days; attention against the issuer's own baseline; novelty; events at linked issuers | Rule; judged for categories | Categories only |
| Financial reporting | 1/4 | What did the company report, as first reported? | XBRL and transcribed facts; filing events; `customer_of`, `subsidiary_of` and `owns_stake_in` edges | Growth; margin change; accruals; a restatement flag; filing lateness; customer concentration; ownership change | Structured, transcribed | No |

### 6.2 One signal, one pillar

- Each `signal_def` names exactly one pillar. The type registry refuses a signal with none, or with two.
- Each kind of information counts in one pillar only, so none counts twice:
  - tone, in sentiment
  - event categories and attention, in recent news
  - reported figures, in financial reporting
  - prices and matured outcomes, in historical data and outcomes
- A signal that travels along an edge keeps the pillar of what travels. Customer momentum is historical, events at linked issuers are news, and tone at linked issuers is sentiment.
- **"Outcomes", as proposed.** The excess return, net of the cost model, that followed past events and past states. The shared returns library computes it, and it is knowable only once its horizon has matured (INV-014).
  - Our own recommendations' outcomes are not inputs. They are the evaluation's record (INV-024), and they reach the model only through retraining (§8, loop 2).
  - The owner confirms this reading (§11, decision 13).

### 6.3 From signals to one score

```mermaid
flowchart LR
    G[(Graph as of t)] --> SG[Signals by code,<br/>each in one pillar]
    SG --> RK[Rank each signal<br/>across the universe]
    RK --> S[Sentiment score]
    RK --> H[Historical data and<br/>outcomes score]
    RK --> N[Recent news score]
    RK --> F[Financial reporting score]
    S --> C[Composite:<br/>the mean of the four]
    H --> C
    N --> C
    F --> C
    C --> R[Rank, top-N cap,<br/>risk check, draft]
```

1. Code ranks each signal across the universe as of `t`: a percentile from 0 to 1, in the direction its `signal_def` fixes.
2. Code makes each pillar's score from its signals.
   - At rung 0 it is the mean of their ranks, with no fitted parameter.
   - At rungs 1 and 2 it is one trained model per pillar, on the label of ADR-0008 D4. Its output is ranked in turn.
3. The composite is the mean of the four pillar scores: `composite = (S + H + N + F) / 4`, each between 0 and 1.
4. The path of ADR-0008 D4 follows: the rank within the universe, the top-N cap, the risk check, the draft, the approver.
5. Code turns the four pillar scores and their leading signals into attributions. L-4 words them, with every number in a placeholder (INV-020, INV-023).

The equal weights hold at every rung. Each composite rule is a frozen Model Version (PRIM-009), and each is a registered trial (INV-012).

### 6.4 A missing pillar

| Rule | For | Against |
|---|---|---|
| **Neutral and flagged, with at least three of four** (proposed). A missing pillar scores 0.5, and the draft shows which one was missing. An issuer with fewer than three pillars is not ranked. | The weights stay equal, and most names stay in the universe | A neutral score pulls the composite to the middle |
| All four required | Clean | Ranks only the names that are covered, and coverage follows the news (INV-011) |
| Reweight over the pillars present | Uses what exists | The weights are no longer equal |

The rule is fixed before any test, as part of the trial (§11, decision 14).

### 6.5 What equal weights cost, and how we will know

- **For** (Assumption). There is no fitted mix, so the mix cannot be overfitted to a backtest. Each pillar's share is known and can be shown to a reader.
- **Against** (Assumption). The pillars differ in what they say about the label, in noise and in coverage. Equal weights ignore those differences.
- **Equal weights are not equal influence.** A pillar whose scores sit close together moves the ranking less, for example sentiment while most names are neutral. Code reports each pillar's share of the composite's spread in every run.
- **A challenger.** An unconstrained model on the same signals runs in shadow, as a registered trial. Its forward record against the composite is reported to the owner. No result changes the weights by itself (INV-027). Only the owner does, at G-4 (§11, decision 15).
- Under ADR-0008 D4, the composite must still beat the naive baselines of rung 0 forward before it can be a champion.

### 6.6 Depth today, and when the composite can be tested

| Pillar | US | India | Earliest date with depth |
|---|---|---|---|
| Historical data and outcomes | 60 names, Yahoo bars | NSE from 2010 | 2010, once corporate actions apply and a licensed dataset exists (ADR-0006) |
| Financial reporting | XBRL facts as filed, 60 companies | None | US: as deep as the XBRL facts. India: none. |
| Recent news | Headlines from 2026-12-10 | Headlines from 2026-12-10 | 2026-12-10, unless a licensed archive is bought |
| Sentiment | As news. Filings from 30 Sep 2024 once their text is collected, within gpt-oss's window. | As news | 2026-12-10 for news |

So all four pillars exist only from 2026-12-10, and only for the 60 US names. Indian names have three pillars at most, so they are ranked with financial reporting neutral and flagged until Indian filings are collected.

The plan:

1. Register the composite and its rule for a missing pillar now, before any test.
2. Run it forward, in shadow, as the pillars fill. Shadow drafts are never issued and always scored (ADR-0008 D6).
3. A backtest over history can test only the pillars that have depth. It is research, never performance (RB-4).

## 7. Collection

### 7.1 Sources and their routes

| Source | Collector | Route | `knowable_at` | State |
|---|---|---|---|---|
| NSE prices, delivery, indices | C-01 | Code only | Assumed next IST midnight | Collected (MCP) |
| SEC submissions and XBRL facts | C-01 | Code only | Acceptance time | Collected, 60 companies |
| SEC filing text (10-K, 10-Q, 8-K, Exhibit 21) | C-01, with a declared contact | Triage, then L-1, L-2, L-3 | Acceptance time | Not collected (F-019) |
| SEC 13D and 13G | C-01 | Code: `owns_stake_in` | Acceptance time | Not collected |
| News feeds | C-01 | Triage, then L-2 and L-3 | Feed publish time, or the fetch if later | Collected (MCP) |
| NSE and BSE announcements | C-01, once terms allow | Triage, then L-1, L-2, L-3 | The exchange's time stamp (Q-28) | Not collected; NSE controls use (F-020) |
| Web search results | The web collector (§7.2) | Triage, then L-1, L-2, L-3 | Fetch time | Waits on Q-42 |

Every source passes data admission (C-18) with its terms read before the first pull (ADR-0006, ST-003).

### 7.2 The web collector

Assumption. Code runs it, never a model.

| Rule | Why |
|---|---|
| Queries come from fixed templates in the rule registry. Adding or changing a template is a rule change (G-4), after the source's terms are read. | A model cannot choose where to look (INV-027), and every query is a registered choice (INV-012) |
| A template's slots take only public identifiers from the ID map: legal name, ticker, ISIN, filing form. Code checks each slot against the map. | No internal data, draft or model output leaves in a query (RB-1, RB-6) |
| A result is stored as raw bytes with a content hash and the fetch time. Its `knowable_at` is the fetch time. | Pages are edited and re-dated, and search date filters are often not robust ([Paleka et al., 2025](https://arxiv.org/abs/2506.00723), accessed 2026-12-11) |
| No backfill. A query never asks for the past. | A web result is knowable only from its fetch (INV-010) |
| A result is a document like any other: Triage, then L-1, L-2 and L-3, then checks | One path, one set of checks |
| A domain allow-list per template; rate limits; the site's terms are respected | ADR-0006; TB-1 |
| OpenRouter's `web` plugin and `:online` are refused by code | **Finding:** they add web search results inside a model call ([web search](https://openrouter.ai/docs/guides/features/plugins/web-search), (R) 2026-12-12). That is a search tool inside the call (ADR-0008). |

Templates, for example:

| Template | Slots | Looks for |
|---|---|---|
| `contract-v1` | legal name | Announced customer and supplier contracts |
| `ownership-v1` | legal name, ticker | Stake purchases and sales reported in news |
| `filing-mirror-v1` | ticker, filing form | Copies of filings, used only to find the regulator's own link |

A web result never replaces a regulator's filing. Where a filing exists, the edge cites the filing.

## 8. Learning loops

```mermaid
flowchart LR
    subgraph L1["Loop 1 · reading quality"]
        D1[Disputed outputs,<br/>gold-set misses] --> H1{People label}
        H1 --> P1[New prompt or schema<br/>version, registered]
        P1 --> M1[Measured on the gold set]
        M1 --> U1[Used only if it passes]
    end
    subgraph L2["Loop 2 · the model"]
        R2[Scheduled retraining,<br/>matured labels only] --> V2[Registered, validated<br/>by the harness]
        V2 --> G1{G-1 Promoter}
    end
    subgraph L3["Loop 3 · coverage"]
        C3[Coverage rules] --> A3[(Alert queue)]
        A3 --> G3{G-3 Disposer}
        G3 --> O3{Owner: new source<br/>or template, G-4}
    end
```

| Loop | What improves | Who closes it | Record |
|---|---|---|---|
| 1 Reading quality | Prompts and schemas of each step | People label; a new version runs only if it passes its gold set (SC-8, Q-26) | The trial registry; the gold set |
| 2 The model | The trained model | G-1, a named Promoter (ADR-0008 D6). A label counts only once its horizon has matured (INV-014). | The model registry (C-12) |
| 3 Coverage | Sources and templates | G-3 disposes of each alert; the owner adds a source after its terms are read (ADR-0006), and G-4 approves a change to the universe | The alert queue (C-17); the rule registry |

Forbidden, by ADR-0022 D8 and INV-027:

- a model that edits its own prompt, schema, sources, templates, thresholds or features
- any automatic promotion
- training on labels whose horizon has not matured
- a model that decides which documents to read next

## 9. Security

### 9.1 Three ingredients

An LLM is dangerous when it holds private data, reads untrusted content and has a way out, all at once. Assumption: the design removes the way out from every call, and keeps the first two apart where it can.

| Ingredient | Where it would be | How it is cut |
|---|---|---|
| A way out | A tool, a plugin, a network call, an output that triggers a job | No call has a tool or a plugin. An output is data: it reaches only a schema check, then a store or the alert queue. |
| Untrusted content | Filings, news, web pages | Read only by Triage, L-1, L-2, L-3 and L-5. Their packets carry public text and public ID-map candidates. |
| Private data | Drafts, attributions, run logs | Read only by L-4 and L-6, whose packets carry no outside text. **Exception:** L-5 sees an open recommendation's claims beside new passages. Its output goes only to the alert queue. |

A prompt injection in a document can at worst produce a wrong enum or a wrong choice. The checks bound it: a quote must be verbatim and a choice must come from the list. The second reader and the gold set catch the rest.

### 9.2 STRIDE

For TB-1 (outside sources → collectors), TB-2 (source text and LLM steps, the provider and OpenRouter included) and TB-3 (processes → records). Each answer needs a test when the code is built (E-114).

| Letter | Answer |
|---|---|
| S | A web page cannot pose as a filing: a filing's identity comes from the regulator's index, not a search result. L-3 chooses only from the ID map. `served_by` must match the Model Version row. |
| T | Observations and edges are insert-only. Each edge stores its quote's span and the source's hash. Prompts, schemas and templates are versioned in the registry, and no model can write to it. |
| R | Every call logs its model version, `served_by`, raw output hash and run. Every edge names its extractor and matcher calls. Every gate names its person. |
| I | Templates take public identifiers only. Every call asks for zero data retention and denies data collection. Only public documents and our own operational records reach a provider (doc 05 §4). The OpenRouter keys live in `.env` and the vault only (E-75). |
| D | Job budgets, the phase cap (BL-005), web rate limits, and the second reader on a sample. Alerts are batched in the digest so a flood does not bury a person. |
| E | No tools, no plugins, no loop. An output cannot start a job, change a template or promote a model. Promotion happens only at G-1. The management key, which can create keys and change budgets, never sits where jobs run. |

## 10. Models from OpenRouter

### 10.1 Why OpenRouter, and how a call is pinned

Assumption. OpenRouter gives one interface to several model families, so a second reader from another family costs no second contract, and open weights need no hosting. It is a carrier, not a record: the Model Version names the maker's model, so moving a step to the maker's own SDK changes one module (ADR-0005 D1).

**Finding** ((R), 2026-12-11; [provider routing](https://openrouter.ai/docs/features/provider-routing)):

- By default, `allow_fallbacks` is true and `require_parameters` is false.
- Default routing picks the provider by price and performance.
- A `quantizations` filter, `zdr` and `data_collection: "deny"` exist.

So an unpinned call can move provider, or silently drop a parameter.

A request, as the interface would send it:

```json
{
  "model": "anthropic/claude-sonnet-5.5",
  "messages": [ { "role": "system", "content": "prompt judge-v1" },
                { "role": "user", "content": "the judge-in-v1 packet" } ],
  "response_format": {
    "type": "json_schema",
    "json_schema": { "name": "judge_out_v1", "strict": true, "schema": { "$ref": "judge-out-v1" } }
  },
  "provider": {
    "only": ["google-vertex"],
    "allow_fallbacks": false,
    "require_parameters": true,
    "zdr": true,
    "data_collection": "deny"
  },
  "max_tokens": 800
}
```

| Rule | Why |
|---|---|
| Send only the parameters the endpoint supports. Claude 5.5 takes no `temperature` and no `seed` on any endpoint listed (Finding, 2026-12-12). | With `require_parameters: true`, an unsupported parameter leaves no endpoint and the call fails |
| Open weights: add `quantizations: ["bf16"]`, `temperature: 0` and a `seed` | Fixes the precision; makes repeat calls closer. Replay still reads the log. |
| Read back the provider and endpoint that served the call (the response, or `GET /api/v1/generation`) and compare with the row | A mismatch is refused (§4.5) |
| Never an alias (`~…-latest`), a `:free` or `:online` variant, or a `plugins` field | An alias can change at any time; a plugin is a tool |
| `:batch` only for Triage, L-1 and L-3, with the provider logged | A batch may move between providers. Checked output tolerates that; a judgement does not. |

**Not verified:** whether `only` takes a provider slug such as `google-vertex` or an endpoint tag such as `google-vertex/global`. The read-back check holds either way. Check the docs before the interface is built.

**Keys.** **Finding:** an OpenRouter management key "cannot be used to make API calls to OpenRouter's completion endpoints". It creates and rotates keys and sets budgets ([management keys](https://openrouter.ai/docs/guides/overview/auth/management-api-keys), (R) 2026-12-12). So calls use an ordinary API key, `LLM_API_KEY`, created with a credit limit. That limit makes the phase's spend cap mechanical (BL-005). The management key stays on the owner's machine (§9.2, E).

### 10.2 What the catalog shows

**Finding** ((R), 2026-12-12). From OpenRouter's public [models API](https://openrouter.ai/api/v1/models), each model's `endpoints` list and the [ZDR endpoint list](https://openrouter.ai/api/v1/endpoints/zdr), read without a key. 466 models, 1,061 endpoints with zero data retention. "Strict" means the endpoint lists `structured_outputs`, not only `response_format`. USD per million tokens.

| Model | Endpoint | Strict schema | Zero data retention | Precision | Price in / out | Dated slug |
|---|---|---|---|---|---|---|
| `anthropic/claude-haiku-5.5` | Google Vertex | Yes | Yes | – | 0.10 / 0.50 | Not read |
| | Amazon Bedrock | No | Yes | – | 0.10 / 0.50 | |
| | Anthropic, Azure | Yes | No | – | 0.10 / 0.50 | |
| `anthropic/claude-sonnet-5.5` | Google Vertex | Yes | Yes | – | 2 / 10 | `…-20260928` |
| | Amazon Bedrock | No | Yes | – | 2 / 10 | |
| `anthropic/claude-opus-5.5` | Google Vertex | Yes | Yes | – | 4 / 20 | Not read |
| `anthropic/claude-fable-5.2` | Anthropic, Vertex, Azure | Yes | **No endpoint** | – | 8 / 40 | Not read |
| `openai/gpt-6.2-sol` | OpenAI, Azure | Yes | Yes | – | 2 / 10 | `…-20261117` |
| `openai/gpt-6-luna` | OpenAI | Yes | Yes | – | 0.10 / 0.50 | Not read |
| `openai/gpt-oss-120b` | DeepInfra `bf16` | Yes | Yes | bf16 | 0.037 / 0.17 | Undated |
| `openai/gpt-oss-20b` | DeepInfra `bf16` | Yes | Yes | bf16 | 0.03 / 0.14 | Not read |
| `google/gemma-4-26b-a4b-it` | CoreWeave `bf16` | Yes | Yes | bf16 | 0.10 / 0.30 | `…-20260403` |
| | Parasail `bf16` | Yes | Yes | bf16 | 0.13 / 0.40 | |
| `google/gemma-4-26b-a4b-it:free` | – | No | – | – | 0 | – |

Open-weight models run on many endpoints, from fp4 to bf16 and fp16. gpt-oss-120b has 20 endpoints, with input prices from 0.03 to 0.35. The same name can mean different numerics, so the precision is pinned.

### 10.3 Cutoffs and eligible windows

`cutoff_used` follows the margin proposed under Q-25: the stated month's end plus one quarter. Not yet set. The windows are our arithmetic, to 2026-12-12.

| Model | Maker's stated cutoff | OpenRouter `knowledge_cutoff` | `cutoff_used` | Judgements count on documents after it; window to date |
|---|---|---|---|---|
| Claude Haiku, Sonnet and Opus 5.5 | Jun 2026 ((R), 2026-12-11, [models overview](https://platform.claude.com/docs/en/models/overview)) | Empty | 30 Sep 2026 | About 10 weeks |
| GPT-6.2 Sol | 1 Jun 2026 (not re-read) | Empty | 30 Sep 2026 | About 10 weeks |
| GPT-6 Luna | 18 May 2026 (not re-read) | Empty | 31 Aug 2026 | About 15 weeks |
| gpt-oss-120b and -20b | Jun 2024 (model card, not re-read) | 2024-06-30 | 30 Sep 2024 | About 26 months |
| Gemma 4 26B | Jan 2025 (Google, not re-read) | Empty | 30 Apr 2025 | About 19 months |

D11 of ADR-0022 needs the maker's value. OpenRouter's field is a second source, so a disagreement raises an alert. The three "not re-read" cutoffs must be read at the maker's page before their rows are registered (E-47).

### 10.4 The line-up

Assumption. Candidates for trials (ADR-0022 D10). Each pairing of a model with a step is a registered trial on that step's gold set before it is used.

| Role | Model | Endpoint | Price in / out | Why |
|---|---|---|---|---|
| Triage | `anthropic/claude-haiku-5.5` | Google Vertex | 0.10 / 0.50 | Cheapest Claude with a strict schema and zero data retention. Its output is checked, so it serves history too. |
| L-3 Matcher | `anthropic/claude-sonnet-5.5` | Google Vertex | 2 / 10 | A false match is the costly error |
| L-3 second reader | `openai/gpt-6.2-sol` | OpenAI | 2 / 10 | Another family, same price class |
| L-1 Transcriber | `anthropic/claude-sonnet-5.5` | Google Vertex | 2 / 10 | The quote check makes history safe |
| L-1, long or hard filings | `anthropic/claude-opus-5.5` | Google Vertex | 4 / 20 | Escalation on a registered rule: length, or a refused first pass |
| L-1 second reader | `openai/gpt-6.2-sol` | OpenAI | 2 / 10 | On a sample first |
| L-2 Judge, forward | `anthropic/claude-sonnet-5.5` | Google Vertex | 2 / 10 | Best reader, about 10 weeks of window. Haiku 5.5 is a challenger in the trial. |
| L-2 second reader, forward | `openai/gpt-6-luna` | OpenAI | 0.10 / 0.50 | Cheap; another family |
| L-2 Judge, older documents | `openai/gpt-oss-120b` | DeepInfra, bf16 | 0.037 / 0.17 | About 26 months of window. gpt-oss-20b is a challenger. |
| L-2 second reader, older documents | `google/gemma-4-26b-a4b-it` | CoreWeave, bf16 | 0.10 / 0.30 | Another family; eligible from 30 Apr 2025 |
| L-5 Thesis watcher | `anthropic/claude-sonnet-5.5` | Google Vertex | 2 / 10 | Forward only |
| L-4 Wording, L-6 Digest | `anthropic/claude-haiku-5.5` | Google Vertex | 0.10 / 0.50 | Numbers come from code; zero data retention matters, as these packets are internal |
| Coverage review | `anthropic/claude-haiku-5.5` | Google Vertex | 0.10 / 0.50 | Only if it beats the coverage rules |
| Retrieval | PostgreSQL full-text search | – | – | Code, no cutoff. Embeddings only if recall needs them (§10.5). |
| Predictor (C-06) | Not an LLM: rung 1 linear, rung 2 gradient-boosted trees, graph features included (ADR-0009) | – | – | INV-020 |

Documents before 30 Sep 2024 get no judgement from this line-up. Point-in-time models such as ChronoGPT's yearly vintages ([He, Lv, Manela, Wu](https://arxiv.org/abs/2502.21206)) are not on OpenRouter, and would need our own hosting.

**Configuration.**

- The line-up is in `.env.example` as `LLM_<ROLE>_MODEL`, `LLM_<ROLE>_ENDPOINT` and, for open weights, `LLM_<ROLE>_QUANT`, with two challengers for the evaluation. The owner's `.env` holds the same lines (prompt #119).
- The routing rules of §10.1 are fixed in code, not in the environment, so no setting can turn off zero data retention.
- Once the model registry (C-12) exists, it is the record, and a variable only selects a registered Model Version.

### 10.5 Not chosen, and why

| Model or option | Why not |
|---|---|
| Claude Fable 5.2 | No endpoint with zero data retention; twice the price of Opus 5.5 |
| Claude on Amazon Bedrock | Zero data retention, but `response_format` only: no strict schema |
| GPT-6.2 and 6.3 Astra; Claude Mythos 5.x | Two to two and a half times the price of Opus 5.5, for steps that are checked or narrow |
| Gemini 4 (Neon, Hydrogen, Carbon, Argon), DeepSeek V4.x, Qwen 3.7 and 3.8, Mistral Large 4 | No cutoff in the catalog, and none read at the maker's page here. E-47 refuses them unless Q-25 adopts a fallback. |
| Older Qwen3 models (2507) | The catalog gives a cutoff, but it is OpenRouter's value. D11 needs the maker's. |
| `:free` variants | No strict schema (Gemma 4 `:free` lists `response_format` only); free endpoints' data terms not read |
| Embedding models (Qwen3-Embedding 4B and 8B, BGE-M3, text-embedding-3) | No cutoff in the catalog. For forward retrieval the encoder's cutoff does not bind, but E-47 still asks for one. For retrieval over history it binds ([Brini, 2026](https://arxiv.org/abs/2611.14325), preprint). Full-text search comes first. |
| OpenRouter's batch API for judgements | A batch may move between providers |

### 10.6 Cost, our arithmetic

Assumption: the token counts per call. Prices are the endpoints' (§10.2). OpenRouter adds a fee on credit purchases, 5.5% per its [FAQ](https://openrouter.ai/docs/faq) (read 2026-12-11, not re-read). Reasoning tokens, if a model uses them, add to output.

| Step and model | Tokens in / out per call | USD per call | USD per 1,000 calls |
|---|---|---|---|
| Triage, Haiku 5.5 | 1,500 / 100 | 0.0002 | 0.20 |
| L-3, Sonnet 5.5 | 800 / 50 | 0.0021 | 2.10 |
| L-1, Sonnet 5.5, one filing section | 8,000 / 600 | 0.022 | 22.00 |
| L-1, Opus 5.5, one filing section | 8,000 / 600 | 0.044 | 44.00 |
| L-2, Sonnet 5.5 | 2,000 / 200 | 0.006 | 6.00 |
| L-2 second reader, GPT-6 Luna | 2,000 / 200 | 0.0003 | 0.30 |
| L-2, gpt-oss-120b on DeepInfra | 2,000 / 200 | 0.000108 | 0.11 |
| L-2, Gemma 4 26B on CoreWeave | 2,000 / 200 | 0.00026 | 0.26 |
| L-5, Sonnet 5.5 | 3,000 / 150 | 0.0075 | 7.50 |
| L-4 or L-6, Haiku 5.5 | 1,000 / 200 | 0.0002 | 0.20 |

A second reader from GPT-6.2 Sol costs the same as Sonnet 5.5 on L-1 and L-3, so it doubles those steps. The spend cap for a phase is the owner's (BL-005, OQ-014).

### 10.7 Trials, and the order of work

Each candidate on each step is a registered trial (INV-012), measured against criteria fixed before any call.

| Criterion | Measured on | Pass |
|---|---|---|
| Accuracy against the rule baseline | The step's gold set (BL-111; research note part 4.2) | Paired McNemar win, p < 0.05, above the floor of Q-26 |
| Schema-valid on the first attempt | Every call | Above a rate the owner sets |
| Quote verified | L-1, L-2, L-5 | Above a rate the owner sets |
| False match | L-3 | Below the ceiling of Q-26 |
| Edge precision | A gold set of edges from filings, labelled by people | Above a rate the owner sets |
| Retrieval recall at k | A retrieval gold set | Above a rate the owner sets |
| Served-by mismatches | Every call | Zero |
| Agreement with the second reader | Paired steps | Reported; it sets the reader's cost |
| Cost and latency per 1,000 documents | Every call | Inside the cap of BL-005 |

The order of work, once ADR-0022 and ADR-0005 are accepted, OpenRouter's terms are read and a cap is set:

1. **Tier 4 on price features**, the floor every other part must beat (rungs 0 and 1; BL-205, BL-304), once a licensed dataset exists.
2. **Graph tables and nodes from the ID map.** Then `classified_in` edges from SIC codes, dated by filing, and from today's lists, flagged. Then sector and peer features, as a registered trial.
3. **L-3 on headlines**: Sonnet 5.5 against GPT-6.2 Sol.
4. **Triage on headlines and 8-K records.**
5. **L-2 on headlines and 8-K records**, against `registry.flag_rule`.
6. **L-1 on SEC 10-K text**, with a declared contact (§2.3 point 7). Major customers and Exhibit 21 give the first transcribed edges. Then a customer momentum trial.
7. **Coverage tables and rules**; Coverage review only if it beats them.
8. **The web collector**, after Q-42.
9. **Retrieval for L-5 and long filings**: full-text search first.

## 11. Decisions for the owner

Decided in prompt #116: the reshaped form, and models chosen from OpenRouter. Asked in prompt #117: four pillars in equal parts.

| # | Decision | Item | Blocks |
|---|---|---|---|
| 1 | Accept or amend ADR-0022. Accepting it amends ADR-0005 D2. | Q-41 | Everything here |
| 2 | Read OpenRouter's terms, including what it keeps of a prompt, and set a spend cap for the phase, as a credit limit on the API key used for calls | Q-41; BL-005; OQ-014 | Any call |
| 3 | Choose a web search API, or none | Q-42 | The web collector |
| 4 | Accept or amend the stack ADRs still open: 0004, 0005, 0006 and 0009 | Q-06 | Building anything |
| 5 | Choose the judgement model with the eligible window in view | Q-27 | L-2, L-5 |
| 6 | Set how `cutoff_used` is fixed, and what a model with no published cutoff gets: refused, as E-47 reads today, or its release date plus the margin | Q-25 | Most new models; every embedding model |
| 7 | Accept or amend the 22 event categories, `tone` and `materiality` | Q-24 | The L-2 schema |
| 8 | Set the gold-set gates, edge precision and retrieval recall included | Q-26, Q-05 | SC-8 for every step |
| 9 | Get written answers from NSE and BSE, and read every source's terms. Until then nothing trains. | Q-28; ST-003 | Any trained model; Indian edges |
| 10 | Name the contact the SEC collector declares. The value lives in `.env`, never in the repository. | New | L-1 on SEC text; US edges |
| 11 | Choose a dated source for sectors and index membership, or accept the survivorship flag | New; H-5 | Sector and peer features |
| 12 | Say whether a `not_reaffirmed` edge may feed a feature, and for how long | New | Customer momentum |
| 13 | Confirm what "outcomes" means in the historical pillar: matured market outcomes after past events and states (proposed), not our own recommendations' outcomes | New | The historical pillar |
| 14 | Choose the rule for a missing pillar: neutral and flagged, with at least three of four (proposed); all four required; or reweighting | New | The composite |
| 15 | Say in advance what forward result, if any, would make you change the equal weights | New | G-4 on the weights |

Decisions 10 to 15 have no Q-item yet. They go to `docs/open-questions.md` if this proposal moves into `/docs`.

## 12. What was not done

| Not done | Why |
|---|---|
| No model was called, downloaded or signed up for. No spend. OpenRouter's public catalog was read without a key: the models, endpoints, ZDR and embeddings lists, and the web search page. | ADR-0022 and ADR-0005 are Proposed |
| OpenRouter's terms, and what it keeps of a prompt, were not read | Q-41 |
| The maker's cutoffs for GPT-6.x, gpt-oss and Gemma 4 were not re-read. Claude's were, on 2026-12-11. | §10.3 |
| The value form of `provider.only` was not checked against the docs | §10.1 |
| The MCP was not run. Every volume in §2 is as its author documented it. | Not installed on this machine |
| No graph, index or job was built. The record layout and the reading rule are a design. | A proposal; code waits on the `dl-code` preconditions |
| The token counts of §10.6 are assumed, not measured | No call was made |
| No pillar signal or composite was computed or tested | No data pull; the pillars lack depth (§6.6) |
| No evidence was sought for or against equal weights | Prompt #117 set them as a direction; §6.5 says how they will be measured |
| Doc 05, doc 09 and ADR-0005 were not changed | They change only once the owner accepts ADR-0022 |
| `.env` was not read. The model lines were appended to it without opening it, so the name the owner gave the management key was not checked against `OPENROUTER_MANAGEMENT_KEY`. | E-75, E-76 |
| `recommender.md` has no doc number and is not in the README register | Kept in the root, at the owner's request |
| The uncommitted drafts of local prompts #54 to #56, including the only copy of a data-store plan, still sit in `stash@{0}` on `feature/versioning-stacked`. Restore them with `git switch feature/versioning-stacked`, then `git stash pop`. | Not touched |

## Appendix A. How we got here

### A.1 Three mental models

Prompt #113 compared three models, each in its common form and in the form our invariants allow.

| Model | Common form | Our form | Role in this design |
|---|---|---|---|
| A · Tiered workflow | A team of LLM agents: analysts, a bull and bear debate, a trader, risk and a manager ([Xiao et al., 2024](https://arxiv.org/abs/2412.20138)) | Single-call steps checked by code; a trained model decides; rules check risk; a named person approves | **The spine** (§3, §4) |
| B · Retrieval-augmented generation | Passages retrieved per stock; an LLM reads them and recommends | Retrieval as a reading aid, point in time, the retrieved set logged | **A tool** inside L-5 and L-1 on long filings (§10.4) |
| C · Graph | A knowledge graph and a graph neural network that ranks stocks ([Feng et al., 2019](https://arxiv.org/abs/1809.09441)) | A point-in-time graph whose features a trained model uses | **The feature and identity layer** (§5) |

**Evidence**, accessed 2026-12-11:

- TradingAgents was tested for about three months, on three reported stocks, without transaction costs.
- Over 2004 to 2024, with commission, buy-and-hold beat the LLM strategies ([FINSABER](https://arxiv.org/abs/2505.07078), F-002).
- The returns of five agent systems fell by 50% to 72% after the model's training cutoff ([Profit Mirage](https://arxiv.org/abs/2510.07920)).
- A re-run over 2025, net of costs, ended below buy-and-hold. Its authors propose LLMs as "auditable information interfaces" that feed separate calibration and risk modules, which is our form ([Alpha Illusion](https://arxiv.org/abs/2605.16895), preprint).
- On FinanceBench, GPT-4-Turbo with a retrieval system answered wrongly or refused on 81% of questions ([Islam et al., 2023](https://arxiv.org/abs/2311.11944)).
- The best-known stock-graph model applied a 2018 Wikidata dump and the current industry list to 2013 to 2017. It kept only stocks that survived the whole period, and ignored costs ([Feng et al., 2019](https://arxiv.org/abs/1809.09441); our reading).
- GraphRAG has an LLM summarise communities of a graph ([Edge et al., 2024](https://arxiv.org/abs/2404.16130)). Its summaries have no span to check, so it is not used.
- For our form: trees on price features did best in the largest comparison (F-023).

### A.2 The chief of staff, as stated and as built

Prompt #114 asked for the merits and demerits of a chief of staff that uses a crew of agents to search and triage data, from the MCP and the web, and builds a point-in-time knowledge graph in a self-learning loop. Prompt #116 chose the reshaped form.

| As stated | The problem | As built here |
|---|---|---|
| A chief of staff, an LLM that orchestrates | An agent loop: ADR-0008; a model choosing what to collect (INV-027) | The workflow (§3.3); coverage rules and alerts (§8, loop 3) |
| A crew of agents with tools | Tools, memory and a loop; no replay (INV-025); trials that cannot be counted (INV-012) | Single-call steps with fixed prompts and schemas (§4) |
| Searching the MCP | A model with access to internal and licensed data | Code reads the store through `as_of` and builds packets (§4.3) |
| Web search | Not point in time (INV-010, INV-014); prompt injection and data leaks (TB-1, TB-2) | A collector run by code, from fixed templates, forward only (§7.2) |
| A knowledge graph | Edges from a model's memory (INV-023); coverage that follows the news (INV-011) | Edges and facts only from quotes or structured sources, each dated by its source's rule and by when we recorded it; degree is not a feature (§5) |
| A self-learning loop | Self-modification and unregistered trials (INV-012, INV-027) | Three loops, each closed by a named person (§8) |
