# Recommender: three mental models, and the one we propose

Status: **Proposal for review.** It decides nothing and is not an ADR · Prompts #112 and #113, 2026-12-11; §3.6 from prompts #114 and #115, 2026-12-12 · Cut from `dev` at `04642f4` · Kept in the root for now, at the owner's request · Depends on: [01](docs/01-epistemics.md), [02](docs/02-ontology.md), [05](docs/05-architecture.md), [ADR-0005](docs/adr/0005-model-provider.md), [ADR-0006](docs/adr/0006-data-sources.md), [ADR-0008](docs/adr/0008-ai-central-mlops.md), [ADR-0009](docs/adr/0009-ml-tooling.md), [research note](docs/research-qualitative-sources.md), [local-data MCP](tools/local-data-mcp/DOCUMENTATION.md)

Labels as in doc 01. **Finding**: sourced, with URL, accessed 2026-12-11. **Assumption**: ours, including every design proposal. **Open question**: the owner's to answer.

## 0. In brief

| # | Result | Where |
|---|---|---|
| 1 | Three mental models are compared: **A**, the tiered workflow we have (often drawn as a team of agents); **B**, retrieval-augmented generation (RAG); **C**, a graph of companies and their links. | §3 |
| 2 | They are not rivals at one level. A is a control structure: who reads and who decides. B is a way to find text for a reader. C is a way to hold how companies relate. | §3.4 |
| 3 | In their common forms, A and B let an LLM pick the stock. That breaks INV-020 and INV-027, and ADR-0008 already rejected it. C's common form, a graph neural network, is allowed, but only as rung 3 of the model ladder. | §3.1 to §3.3 |
| 4 | Evidence for the common forms is weak. The best-known tiered agent framework was tested for about three months, without costs. Re-tests find returns fall after the model's cutoff and end below buy-and-hold net of costs. RAG over filings answered 81% of FinanceBench questions wrongly or not at all. | §3.1 to §3.3 |
| 5 | **Verdict: A is the spine. C is the next layer. B is a tool inside two reading steps.** A trained model decides, rules check and a named person approves. Graph features are the next feature family after prices and fundamentals. Point-in-time retrieval serves the thesis watcher and long filings. It never decides. | §3.5 |
| 6 | A fourth line of thought: a chief of staff whose agents search the MCP and the web and build a point-in-time graph in a self-learning loop. As stated, it breaks ADR-0008 and several invariants, and web search gives no point-in-time history. Reshaped, it is A with a collection front end and C's graph. Code schedules, single calls triage and transcribe, every edge needs a quote, the web is collected forward only, and a person approves each new source and each promotion. | §3.6 |
| 7 | Each LLM step has a code-built input packet and a code-checked output. The LLM writes only categories, quotes and choices from a list. Code finds offsets, parses numbers and stamps versions. | §4 |
| 8 | The data today: NSE prices from 2010, SEC filing records and facts for 60 US companies, recent headlines, and a sector graph of 557 companies. There is **no document text and there are no supply links**. Every source records training permission as `unknown`, so no model may be trained on it yet (RB-6). | §2 |
| 9 | **The model's cutoff decides the model per role.** Checked work (matching, transcription) takes the most accurate model. Judgements count only after the cutoff: Claude 5.5 leaves about 10 eligible weeks; gpt-oss and Gemma 4 leave about two years. | §5.1 |
| 10 | Proposed line-up: Claude for the primary steps, GPT-6.x as a second reader, open weights for history, Qwen3 embeddings for retrieval. No time-series foundation model. Nothing is decided; any non-Claude model needs ADR-0005 amended. | §5 |
| 11 | Fourteen decisions for the owner, most already open as Q-items. | §6 |

## 1. A conflict, stated first

CLAUDE.md says to stop and say so when a task conflicts with a doc. This one does, in part.

| The request | The docs | Resolution here |
|---|---|---|
| "Tiered multi-agentic workflow" | ADR-0008 (Accepted): no agent loop; an LLM step is one call with a fixed prompt, a fixed schema and no tools. Doc 02 deletes "agent" and "autonomous" from the glossary. | Model A keeps the tiers and moves the authority. Each "agent" is a single-call step that code runs and checks. No LLM calls another, holds memory or uses a tool. |
| A RAG model; a graph model | INV-020, INV-027: generative models read, code computes, and no model has authority. ADR-0008 rejected "an LLM agent picks the stocks" (option B). | Both are judged by the same rule: allowed where they read or supply features, refused where an LLM decides. |
| Models from Hugging Face and OpenRouter | ADR-0005 (Proposed) names Claude for all LLM steps. A new tool starts as a Proposed ADR. No sign-up or spend before acceptance. | §5 is research only. Nothing was signed up for, called or downloaded. |

## 2. Where we stand

### 2.1 In step with `dev`

| Item | State |
|---|---|
| Work branch | Cut from `origin/dev` at `04642f4` (prompt #112). Fetched again for prompt #113: `dev` had not moved, so the branch is current. |
| Local `dev` | Fast-forwarded to `04642f4` |
| Earlier local work | The uncommitted drafts of local prompts #54 to #56 (`0020-versioning-strategy.md`, `0021-data-store-plan.md` and edits to the state files) sit in `stash@{0}` on `feature/versioning-stacked`. Restore them with `git switch feature/versioning-stacked`, then `git stash pop`. `dev` now uses 0020 and 0021 for other ADRs. **The data-store plan exists only in that stash.** |

### 2.2 The collector: the local-data MCP

Finding (read in `tools/local-data-mcp` on `dev`). A read-only MCP server over a local Postgres database. Collectors save public files; a loader rebuilds the tables; a `pit` schema serves "as of" reads with two clocks and insert-only triggers.

| Fact | Value | Note |
|---|---|---|
| Tools | 53 registered in `server.py` | The README says 43. The README is stale. |
| Schemas | `explore`, `pit`, `registry`, `ops`, `graph`, `build` | `build` is where derived work goes |
| Point-in-time read | `pit.obs_as_of(t)`; `pit_*` tools; `pit_leak_check` | Matches INV-010 in spirit. A scratch store, not C-02. |
| Graph | `graph.company`, `graph.sector`, `graph.edge`: 557 companies in 54 sectors | Sectors come from today's index lists and SIC codes. **No supplier-customer links are loaded**; there is no automatic source. |
| Licence record | `training_allowed = unknown` for every source | `admission_report` fails the licence test, honestly |
| Use the author states | "A short training project, not a commercial product." | DOCUMENTATION §15 |
| On this machine | No `data/raw`, no Docker, no `.mcp.json` | Not installed here. Nothing below was checked against a live database. |

### 2.3 Data sources and history

As documented by the MCP's author (DOCUMENTATION §2 to §6, ROADMAP). Not verified here.

| Source | What is saved | Depth | Two clocks | Use |
|---|---|---|---|---|
| NSE daily prices | Raw OHLC, volume, every series | From 2010, about 2,200 trading days | `knowable_at` **assumed** next IST midnight | Price and liquidity features, once corporate actions are applied (H-3) |
| NSE delivery, indices, F&O | Delivery %, index PE/PB, option chains | Saved days only | Assumed | Liquidity features. F&O as a feature only. |
| NSE delisted list; Nifty lists | Delisting dates; today's constituents | Current lists | Fetch time | Dead names, partly (H-1). Today's lists carry survivorship (H-5). |
| Yahoo chart (unofficial) | Daily bars, splits, dividends | Nifty 500 and 60 US names | Assumed | Corporate actions; cross-check |
| SEC submissions | Form, 8-K items, acceptance time | About 108,000 records, 60 companies | **Yes** | Rule events; the L-2 baseline |
| SEC company facts (XBRL) | Facts as filed; restatements as new rows | 60 companies | **Yes** | US fundamentals |
| Google News RSS, Yahoo search-news | Headlines, source, time seen | From the first sweep (collector committed 2026-12-10) | Feed publish time | L-2 and L-3 input. The ticker link is a search match, often wrong. |
| **Not collected** | Filing text, NSE and BSE announcements, transcripts, bonus and rights actions, past index membership, supply links | – | – | NSE and BSE refuse automated clients. SEC archive text needs a declared contact. |

Two conflicts inside the MCP's docs: ROADMAP H-6 says "5 saved NSE days", DOCUMENTATION about 2,200; ROADMAP H-2 says SEC facts cover "Apple only", DOCUMENTATION 60 companies. The ROADMAP looks stale.

### 2.4 What the data means for the design

| # | Point | Consequence |
|---|---|---|
| 1 | No document text is stored | Transcription (L-1) and retrieval (model B) have almost nothing to read yet |
| 2 | The headline-to-ticker join is the weakest link | Name matching (L-3) is the first useful LLM step |
| 3 | `registry.flag_rule` labels 8-K items and headline patterns | That is the SC-8 baseline judgement (L-2) must beat |
| 4 | `quant.py` computes downside measures with unfitted weights | Candidate measures for a Risk Policy (PRIM-017). Registering one is G-4. |
| 5 | Every source is `training_allowed = unknown` | No model is trained on this data (RB-6). Steps can be built and measured on it as exploration data. |
| 6 | The graph has sectors from today's lists and no supply links | Model C starts with sector and peer features, flagged for survivorship, until dated sources exist |
| 7 | The MCP is a session tool | In the pipeline no LLM calls an MCP tool. Code reads the store through `as_of`. |
| 8 | SEC requests send a browser-style user agent with no company name or contact (`collect.py`) | Below what SEC asks of automated clients (F-019). The fix needs a contact in configuration, the owner's choice. |

## 3. Three mental models

A mental model here answers three questions: what reads the evidence, what decides, and where the evidence lives. Each model is shown in its common form, then in the form our invariants allow. §3.6 tests a fourth line of thought against the three.

### 3.1 Model A: the tiered workflow (what exists)

**Common form.** A tiered team of LLM agents, as in TradingAgents ([Xiao et al., 2024](https://arxiv.org/abs/2412.20138)). Analyst agents read fundamentals, news, sentiment and prices. Bull and bear researchers debate. A trader agent decides. Risk agents review. A manager agent approves.

**Our form.** The tiers stay. Authority moves out of the LLMs. This is the design of doc 05 and of the first version of this file.

| Tier | Common multi-agent form | Our form | Who decides |
|---|---|---|---|
| 1 Collect | Tool calls at run time | Collectors store raw files; the store keeps two clocks | Code |
| 2 Read | Analyst agents write reports | Single-call steps: triage, match, transcribe, judge, each checked by code | Nobody: output is an Observation |
| 3 Argue | Bull and bear agents debate | No debate. A second reader from another model family may read the same packet; a rule fixed in advance combines the two. | A registered rule |
| 4 Decide | A trader agent picks | Features, then a trained, frozen classifier scores; code ranks | The model artefact and code (INV-020) |
| 5 Check risk | A risk agent reviews | Risk measures against the active Risk Policy; top-N cap; a breach blocks | Rules (INV-005) |
| 6 Explain | Agents write the rationale | Code turns attributions into claims; an LLM words them with placeholders | Code (INV-023) |
| 7 Approve | A manager agent approves | A named Approver | A person (G-2, INV-022) |
| 8 Watch | – | A thesis watcher raises alerts | A person (G-3) |

```mermaid
flowchart TB
    subgraph T1["Tier 1 · Collect · code"]
        CO[Collectors] --> ST[(Point-in-time store)]
    end
    subgraph T2["Tiers 2 and 3 · Read · single-call LLM steps"]
        RD[Triage, match, transcribe, judge,<br/>second reader]
    end
    subgraph T4["Tiers 4 to 6 · Decide and explain · trained model, code, rules"]
        FE[Features] --> SC[Score and rank] --> RK[Risk check, top-N] --> CL[Claims and evidence]
    end
    subgraph T7["Tiers 7 and 8 · Approve and watch · people"]
        AP{G-2 Approver} --> LE[(Ledger)]
        LE --> TW[Thesis watcher] --> DI{G-3 Disposer}
    end
    ST --> RD
    RD --> ST
    ST --> FE
    CL --> AP
```

| | |
|---|---|
| Strengths | Every invariant has a home. Scores are reproducible from an artefact hash. Probabilities can be calibrated (SC-10). Most of it is already designed (doc 05) and the store can feed tiers 1, 2 and 4 today. |
| Weaknesses | Many parts. The approver can become the bottleneck (A-004). The LLM steps may add nothing over prices and fundamentals (A-011). |
| Evidence | For the common form: reported gains of LLM investing strategies weaken over long, wide tests (F-002), and static Q&A skill does not carry over to trading (F-003). TradingAgents itself was tested for about three months on three reported stocks, with no transaction costs ([Xiao et al.](https://arxiv.org/abs/2412.20138)). Over 2004 to 2024 with commission, buy-and-hold beat the LLM strategies, whose earlier tests had run three to eight months ([FINSABER](https://arxiv.org/abs/2505.07078), F-002). Returns of five agents fell by 50% to 72% after the model's training cutoff ([Profit Mirage](https://arxiv.org/abs/2510.07920)). A re-run over 2025, net of costs, ended below buy-and-hold. Its authors propose LLMs as "auditable information interfaces" that feed separate calibration and risk modules, which is our form ([Alpha Illusion](https://arxiv.org/abs/2605.16895), preprint). For our form: trees on price features did best in the largest comparison (F-023). |

### 3.2 Model B: retrieval-augmented generation

**Common form.** Filings and news are cut into passages and indexed by embedding. For each stock, the system retrieves the top passages and an LLM reads them and writes a recommendation with citations.

**Our form.** Retrieval is a reading aid, never a decider. The index is point-in-time, and the retrieved set is part of the logged input.

```mermaid
flowchart LR
    Q[Code: one question,<br/>one instrument, as_of] --> RE[Retriever: keep passages<br/>knowable at or before as_of, then rank]
    IX[(Passage index with<br/>knowable_at and document hash)] --> RE
    RE --> K[Top passages, logged with scores]
    K --> LM[One LLM call:<br/>categories and quotes]
    LM --> CK{Code: quotes are in<br/>the retrieved passages}
```

| | |
|---|---|
| Where it helps | The thesis watcher (L-5): for each claim of an open recommendation, retrieve the new passages that bear on it. Transcription (L-1) on long filings: retrieve the section that holds the fields. Drafting: retrieve candidate evidence for a claim, which code then checks. An analyst's read-only questions on the workbench. |
| Strengths | Scales to long documents. The evidence is the passage, so INV-023 comes naturally. |
| Weaknesses | A missed passage fails silently, so retrieval needs its own gold set (recall at k). The index leaks the future unless every passage carries `knowable_at` and every query filters on it. The embedding model has a cutoff like any model: a backtest retriever needs an encoder that read nothing written after each passage's date ([Brini, 2026](https://arxiv.org/abs/2611.14325), preprint). Approximate search can return a different set after a rebuild, so replay needs the logged set and a pinned index snapshot. Retrieval does not stop an LLM using its memory (F-001). |
| Common form fails because | The last step is an LLM's choice: unrepeatable (INV-025), not calibrated, and memory cannot be told from skill (INV-014). On FinanceBench, GPT-4-Turbo with a retrieval system answered wrongly or refused on 81% of questions ([Islam et al., 2023](https://arxiv.org/abs/2311.11944), abstract). Search date filters are often not robust, and a retriever's ranking can itself draw on later knowledge ([Paleka et al., 2025](https://arxiv.org/abs/2506.00723)). |
| Today | No document text, so almost nothing to index |

GraphRAG ([Edge et al., 2024](https://arxiv.org/abs/2404.16130)) has an LLM summarise communities of a graph built from text. Its summaries are generated text with no span to check. It is not proposed.

### 3.3 Model C: a graph of companies and their links

**Common form.** A knowledge graph of issuers, sectors, suppliers, customers and owners. A graph neural network learns from the graph and prices to rank stocks ([Feng et al., 2019](https://arxiv.org/abs/1809.09441)).

**Our form.** A point-in-time graph. Every node and edge carries `valid_from`, `valid_to`, `knowable_at` and the source document. Code computes graph features as of each date, and the trained model of tier 4 uses them. A graph neural network is a rung 3 candidate (ADR-0008 D4), only if rung 2 is beaten forward.

```mermaid
flowchart LR
    S1[Structured sources:<br/>sector codes, index membership,<br/>ownership filings] --> G[(Point-in-time graph:<br/>edges with knowable_at<br/>and a source)]
    S2[L-1 transcribed disclosures:<br/>major customers, related parties,<br/>each with a quote] --> G
    G --> GF[Code: graph features as of t]
    GF --> M[Trained model, tier 4]
    G -. rung 3 only .-> GN[Graph neural network]
```

| | |
|---|---|
| Features it adds | Sector and peer momentum. Customer momentum: customer returns predict supplier returns ([Cohen and Frazzini, 2008](https://doi.org/10.1111/j.1540-6261.2008.01379.x)). Their 1.55% a month is a long-short result, and shorting is out of scope; a replication finds the effect smaller after publication ([Pinchuk, 2023](https://arxiv.org/abs/2301.11394)), as F-005 would predict. Event spread: adverse events at a company's suppliers or customers in the last 30 days. Links between names on one list. |
| Where the edges come from | US: 10-K text, read by L-1 with a quote. But a company must disclose a customer at 10% or more of revenue without having to name it ([PwC on ASC 280-10-50-42](https://viewpoint.pwc.com/dt/us/en/pwc/accounting_guides/financial_statement_/financial_statement___18_US/chapter_25_segment_r_US/257a_segment_asu_23_07.html), secondary). Since 2020, Regulation S-K asks only for material dependence on customers ([17 CFR 229.101](https://www.law.cornell.edu/cfr/text/17/229.101)). Many links are therefore unnamed ("Customer A") and yield no edge. India: related-party filings, once collected (Q-28). Ownership: SEC 13D, 13G and 13F, which are structured. Sectors: SIC codes and index lists, dated by fetch. |
| Strengths | A published, economically argued signal that does not need an LLM's judgement. The issuer and instrument ID map (H-4) is already a graph, so the work is shared. Edges have a source, so claims stay traceable. |
| Weaknesses | **Look-ahead through edges**: a link known today was not known then. Today's sector lists carry survivorship. India has few machine-readable links. A neural network's attributions are weaker than a tree's (INV-023). The best-known graph model for stocks applied a 2018 Wikidata dump and the current industry list to 2013 to 2017, kept only stocks that survived the whole period, and ignored costs ([Feng et al., 2019](https://arxiv.org/abs/1809.09441); our reading of the paper). No independent re-test with dated graphs and costs was found. |
| Today | 557 companies in 54 sectors, from current lists. No supply links. |

### 3.4 Side by side

Assumption (our judgement against the docs). "Breaks" names the invariant broken.

| Criterion | A · Tiered workflow | B · RAG | C · Graph |
|---|---|---|---|
| What it is | A control structure | A way to find text | A way to hold relations |
| Who picks, common form | LLM agents. **Breaks** INV-020, 027. | The LLM. **Breaks** INV-020, 027. | A neural network. Allowed as a frozen model, at rung 3. |
| Who picks, our form | Trained model, code, rules, a named person | Nothing: it feeds L-1 and L-5 | The trained model; the graph supplies features |
| Point in time (INV-010, 014) | Every read takes `as_of` | Only with `knowable_at` on every passage and a dated embedding model | Only with `knowable_at` on every edge |
| Replay (INV-025) | Call log; artefact hash | Logged retrieved set; pinned index and embedding revision | Graph snapshot hash; features by code |
| Evidence (INV-023) | Claims from attributions, links checked | Strong: the passage is the evidence | Each edge has a source; a neural network's attributions are weak |
| Test against a benchmark; calibration (SC-5, SC-9, SC-10) | Yes | Common form: no. Our form: through the features it helps make. | Features: yes. Neural network: yes, but needs much more data. |
| Data today | Enough to start: prices, SEC facts, headlines | Almost none: no document text | Sectors only, from today's lists |
| Published evidence | Common form: short tests without costs; returns fall after the model's cutoff; below buy-and-hold net of costs. Our form: trees on price features did best (F-023). | Common form: 81% wrong or refused on FinanceBench; date filters leak | Customer momentum is real but long-short and smaller after publication; graph-network gains were reported without costs and on graphs built with later knowledge |
| Main risk | Approval bottleneck; LLM steps add little | Silent misses; leakage through the index or the model's memory | Look-ahead through edges; thin links for India |
| Build cost | Medium; mostly designed | Medium: chunking, index, a retrieval gold set | Medium to high: edge extraction and a dated graph |

### 3.5 Verdict

Assumption (proposal). Asked which is better as the recommender, **A in our form**. It is the only one in which a trained model decides, rules check and a named person approves, so it is the only one that fits every invariant as it stands. B and C fail as deciders. Each adds something A lacks, so each gets a bounded role.

| Rank | Model | Role | Why | When |
|---|---|---|---|---|
| 1 | A · Tiered workflow | **The spine**: control, authority, gates | Fits every invariant; reproducible; testable; mostly designed | Now |
| 2 | C · Graph | **A feature and identity layer** under tier 4 | A published signal with no LLM judgement in it; shares work with the ID map | After price and fundamental features: sector and peer first, supply links once L-1 extracts them from filing text |
| 3 | B · RAG | **A retrieval tool** inside L-5 and L-1 on long filings | Scales reading; makes evidence natural. Never the decider. | Once document text is collected |

What would change the verdict: if graph features beat price features forward by the registered margin, C moves up within tier 4 (still not a decider). If the LLM steps add nothing (A-011 refuted), tier 2 shrinks to name matching and the spine stands without judgements.

### 3.6 A fourth line of thought: a chief of staff with a crew of agents

Prompt #114 asked for the merits and demerits of this idea: a chief of staff uses a crew of agents to search and triage data from sources in the tool registry or the MCP, and from the web, and builds a point-in-time knowledge graph in a self-learning loop. Assumption (our judgement against the docs) throughout, except where a source is cited.

**In short.** As stated, it is A's common form, aimed at collection instead of at the pick. It breaks ADR-0008 and several invariants, and web search cannot give point-in-time history. Its strongest part, the point-in-time graph, is model C, and it survives. Reshaped, most of the merit stays. What goes is the agents' autonomy, which is what the rules exist to stop.

The tool registry, `.claude/skills/tool-picker/tools.md`, records decisions about tools. It is not a data source. Our sources are ADR-0006 and the MCP's per-source licence record (§2.3).

**Merits**

| Part | Merit |
|---|---|
| A crew searching inside and outside | Fills the gaps of §2.4 faster than one collector per source: no document text, no supply links, Indian announcements blocked |
| A chief of staff | One coordinator: one schedule, one budget, one log |
| Triage | A cheap model screens and an expensive model reads only what passes. Cost falls. |
| Web search | Catches events that no licensed feed carries |
| A point-in-time knowledge graph | The right structure. "Who is exposed to this event" becomes a query, not an LLM's guess. It is model C (§3.3) and shares work with the ID map (H-4). |
| A self-learning loop | Errors are found and fixed, extraction improves against gold sets, and coverage gaps show |
| As a whole | It fits the AI-at-the-centre direction of ADR-0008 |

**Demerits**

| Problem | Why it matters | Rule |
|---|---|---|
| A chief of staff and agents with tools is an agent loop | ADR-0008 allows one call with a fixed prompt, a fixed schema and no tools. Doc 02 deletes "agent" and "autonomous" from the glossary. A superseding ADR would be needed. | ADR-0008, ADR-0004 |
| Choosing what to collect is policy | What is collected shapes the universe and the evidence. A model may propose a source. It may not decide one. | INV-027, G-4 |
| Web search is not point in time | Pages are edited, deleted and re-dated. Search date filters are often not robust ([Paleka et al., 2025](https://arxiv.org/abs/2506.00723)). A web fact is knowable only from the moment we fetched it. Web search works forward and cannot fill history, so a backtest built on it is contaminated. | INV-010, INV-014 |
| Edges from a model's memory | An agent that "knows" a supplier link writes an edge with no source span. Before the model's cutoff, that edge leaks the future. | INV-023, INV-014 |
| Coverage follows outcomes | Agents search where the news is: winners, failures, scandals. The graph grows densest where returns were extreme, and any feature built on it carries that selection. | INV-011 |
| No replay | Each run takes another path: other queries, other pages, another order. The web changes beneath it. | INV-025 |
| Trials cannot be counted | Each path is a new trial, and searching again is a re-roll in disguise | INV-012, E-45 |
| Self-learning is self-modification | A loop that rewrites its own prompts, sources or thresholds is an unregistered stream of trials, and last month's drafts came from a system that no longer exists. If it learns from returns, only labels whose horizon has matured may feed it. | INV-012, INV-014, INV-027 |
| Prompt injection and data leaks | Agents would hold the three dangerous ingredients together: private data (licensed MCP data, drafts), untrusted content (web pages) and a way out (search queries). One page can steer an agent to put internal data into its next query, or to poison the graph. | TB-1, TB-2, RB-1, RB-6 |
| Licences | A web page's terms are unread. NSE controls use of its data (F-020). A search API is a vendor and needs an ADR. | ADR-0006 |
| Spend | An agent loop multiplies calls against a cap set per phase | ADR-0005, BL-005 |
| It cannot be measured | A gold set tests a step: fixed input, expected output. A path through the web has no fixed input. | – |
| Weak evidence | The returns of published agent systems fell after the model's cutoff and ended below buy-and-hold net of costs (§3.1) | – |

**Reshaped: the merits, inside the rules**

```mermaid
flowchart LR
    W[Code workflow on a schedule,<br/>ADR-0004] --> K[Collectors C-01:<br/>licensed feeds, the MCP,<br/>web search by fixed template]
    K --> R[(Raw store:<br/>bytes, hash, fetch time)]
    R --> T[Triage: one call]
    T --> X[L-1 transcribe, L-3 match:<br/>each edge with a quote]
    X --> G[(Point-in-time graph:<br/>append only)]
    G --> F[Code: features as of t]
    F --> M[Trained model, tier 4]
    W -.-> V[Advisory call:<br/>coverage gaps]
    V --> Q[Alert queue C-17]
    Q --> P{Named person}
    P -. new source, terms read .-> K
```

| As stated | Reshaped |
|---|---|
| A chief of staff, an LLM that orchestrates | A code workflow on a schedule (ADR-0004), plus one advisory call, like L-6, that lists coverage gaps as alerts in C-17. A named person disposes of each (G-3) and approves any new source after its terms are read (ADR-0006). |
| A crew of agents | The single-call steps of §4.2: L-1 to L-6, Triage and the Second reader |
| Agents query the MCP | Code reads internal data with `as_of`. Each call gets a fixed packet, so it can be replayed. |
| Web search | A collector (C-01, behind TB-1) with fixed, registered query templates built from public identifiers only. It stores raw bytes with a hash, dates each fetch, and collects forward only. A vendor ADR and the terms come first. No internal data enters a query. |
| A knowledge graph | An edge exists only with a quoted source span: L-1 transcribes, L-3 matches, code checks (E-41). Its `knowable_at` is the latest of the source, the match and the fetch. It is never written from a model's memory, and it is append-only. It feeds features and identity. |
| A self-learning loop | Three loops are allowed. (1) People label disputes and gold sets, and a changed prompt is a new registered version. (2) Retraining runs on a schedule and a named person promotes (ADR-0008 D6, G-1). (3) Coverage-gap alerts go to a person. Forbidden: any self-editing of prompts, sources or thresholds, and any automatic promotion. |

**What it means for the verdict.** The reshaped form leaves §3.5 as it stands: A's spine, with a collection front end and C's graph. It adds two parts, a web collector and an advisory coverage call. Both are new and wait on the owner (§6, decisions 13 and 14).

| Option | What it keeps | What it costs |
|---|---|---|
| 1 · The reshaped form (proposed) | Coordination, triage, wider coverage, the graph and improvement over time, all inside the rules | Autonomy. Every new source and every promotion waits on a person. |
| 2 · Agents as a research tool, outside the pipeline | Open-ended search for people. A finding becomes a proposed source, a hypothesis to register or an intake item. It never becomes a feature or a graph edge. | A sandbox to run, with no internal or licensed data inside it |
| 3 · An ADR that supersedes ADR-0008 for bounded agents | The idea as stated | That ADR must first answer replay, trial counting, injection, data leaks and point in time. None has an answer today. |

## 4. The proposed design: A, with C and B in their roles

### 4.1 Shape

Blue is an LLM step. Green is a graph or retrieval part, run by code. Red is a named person. The rest is code or a store.

```mermaid
flowchart LR
    PIT[(Store, read with as_of)] --> PK[Code: build input packet]
    GR[(Point-in-time graph)] --> PK
    IX[(Passage index)] --> RT[Code: retrieve as of t]
    RT --> PK
    PK --> TR[Triage]
    PK --> MA[L-3 Matcher]
    PK --> TX[L-1 Transcriber]
    PK --> JU[L-2 Judge]
    PK --> SR[Second reader]
    TR --> CK{Code: schema, quote,<br/>enum and cutoff checks}
    MA --> CK
    TX --> CK
    JU --> CK
    SR --> CK
    CK -->|pass| OB[(Observations and edges,<br/>with model version and quote)]
    CK -->|fail| RJ[(Refused, logged)]
    OB --> PIT
    OB --> GR
    PIT --> FE[C-05 Features, graph features included]
    GR --> FE
    FE --> SC[C-06 Trained model scores,<br/>code ranks]
    SC --> RK[C-07 Risk check, top-N cap]
    RK --> DR[C-08 Draft]
    DR --> WO[L-4 Wording]
    WO --> DR
    DR --> G2{G-2 Named approver}
    G2 --> LE[(C-10 Ledger)]
    LE --> TW[L-5 Thesis watcher,<br/>fed by retrieval]
    TW --> AQ[(C-17 Alert queue)]
    AQ --> G3{G-3 Named disposer}

    classDef crew fill:#eef,stroke:#446
    classDef aux fill:#efe,stroke:#464
    classDef human fill:#fee,stroke:#844
    class TR,MA,TX,JU,SR,WO,TW crew
    class GR,IX,RT aux
    class G2,G3 human
```

L-6, the operations digest, reads the run log and audit report and writes a summary for humans. It sits outside this path.

### 4.2 The steps

| Step | Doc 05 | ADR-0008 D3 task | Reads | Writes | Code check | Bound by cutoff? |
|---|---|---|---|---|---|---|
| Triage | New. No ID yet. | Document triage | Title, source, form, first paragraphs | Document type, language, "about a listed issuer?" | Enums. Code maps type to route by a registered rule. | No |
| Matcher | L-3 | Match names to issuers | A mention, its sentence, candidates from the ID map | One candidate key, or `none` | Key is one it was given | No |
| Transcriber | L-1 | Field extraction with a source span | Labelled paragraphs, retrieved for long filings; a fixed field list, including major customers | Per field: paragraph, exact quote, or `not_found` | Quote is a verbatim substring. Code parses any number, and builds any graph edge. | No |
| Judge | L-2 | Event classification | Masked paragraphs; the 22 categories | Events: category, tone, materiality, paragraph, quote | Enums; quote; code sets `at_or_before_cutoff` | **Yes** |
| Second reader | New. No ID yet. | As L-1 or L-2 | The same packet | The same schema, from another model family | As above, then the rule of §4.6 | As the step it mirrors |
| Wording | L-4 | Drafts | Code-computed attributions with placeholders | Claim text with placeholders | No digit outside a placeholder | No |
| Thesis watcher | L-5 | Flags | Retrieved passages from new documents; the claims of an open recommendation | Per claim: contradicts, supports or unrelated, with a quote | Quote is in a retrieved passage. Output goes only to the alert queue. | **Yes** |
| Digest | L-6 | Drafts | Code-made tables of the run log and audit | Headed bullets with placeholders | No digit outside a placeholder | No |

Retrieval and graph features are code, not LLM steps. Not an LLM step either: the scorer (C-06), the ranker, the risk check (C-07) and every gate.

### 4.3 Envelope and payload

| Part | Written by | Holds |
|---|---|---|
| Envelope | Code | `call_id`, `run_id`, step, `prompt_version`, `schema_version`, `model_version_id` (registry row: provider, model ID, pinned revision, `cutoff_used`), `input_hash`, `document_hash`, `document_knowable_at`, `at_or_before_cutoff`, the retrieved set (passage IDs, scores, index snapshot, embedding revision), attempt, tokens, cost, latency, `raw_output_hash`, check results |
| Payload | The LLM | Categories from enums, exact quotes, paragraph labels, choices from a list it was given. Nothing else. |

The research note's draft schema (§3.3) has the LLM write `model_version`, `document_knowable_at` and span offsets. This proposal moves all three into the envelope. Code knows them better, and a model-written timestamp could leak.

### 4.4 Structured inputs

Assumption. Built by code from the store, as of the run's time. Paragraphs carry labels so a quote can be found without the model writing offsets.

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
  "categories": "the 22 values of research note §3.2, fixed in the prompt version"
}
```

```json
{
  "packet": "matcher-in-v1",
  "market": "IN",
  "mention": "Reliance Inds",
  "sentence": "Reliance Inds shares rose after the results.",
  "candidates": [
    { "key": "c1", "legal_name": "Reliance Industries Limited", "tickers": ["RELIANCE"] },
    { "key": "c2", "legal_name": "Reliance Power Limited", "tickers": ["RPOWER"] }
  ]
}
```

```json
{
  "packet": "thesis-in-v1",
  "as_of": "2026-12-10T00:00:00Z",
  "claims": [ { "key": "k1", "text": "Management expects higher volumes this year." } ],
  "passages": [
    { "id": "r1", "document_type": "results_transcript", "text": "... we no longer expect volume growth ..." }
  ]
}
```

The matcher sees short keys, never internal IDs, so it cannot invent one. Code chooses the passages for the thesis watcher by retrieval as of `as_of`, and logs them in the envelope.

### 4.5 Structured outputs

Assumption. Each is validated against a JSON schema with `additionalProperties: false`. A value outside an enum is refused (E-41).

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
{
  "schema": "transcribe-out-v1",
  "fields": [
    { "field": "dividend_per_share", "status": "found", "paragraph": "p2",
      "quote": "Rs 10 per equity share", "unit_quote": "Rs" },
    { "field": "major_customer", "status": "found", "paragraph": "p7",
      "quote": "Sales to Northwind Retail accounted for 18% of net sales" },
    { "field": "record_date", "status": "not_found" }
  ]
}
```

```json
{ "schema": "matcher-out-v1", "choice": "c1", "basis_quote": "Reliance Inds" }
```

```json
{
  "schema": "thesis-out-v1",
  "verdicts": [
    { "claim_key": "k1", "verdict": "contradicts", "passage": "r1",
      "quote": "we no longer expect volume growth" }
  ]
}
```

```json
{
  "schema": "wording-out-v1",
  "claims": [
    { "attribution_key": "a1", "text": "Six-month price momentum of {m6} raised the score.",
      "placeholders": ["{m6}"] }
  ]
}
```

Numbers and edges come from code, never from the model. "10" lives only inside a quote copied from the source; code parses it and stores an Observation of class `transcribed` (INV-020). A `major_customer` quote names a customer as the filing does. L-3 matches that name to an issuer, and code writes the edge with the filing's `knowable_at`. When the filing names no customer, L-3 returns `none` and no edge is made. The customer names in these examples are invented.

### 4.6 Checks code runs on every output

| Check | Rule | On failure |
|---|---|---|
| Schema, enum | Validates against the step's schema version | Retry, at most twice (E-45). Then refused and logged. |
| Quote | Verbatim substring of the labelled paragraph or passage, after a fixed whitespace rule. Code records the offsets. | Refused, not retried: a retry of a valid output is a re-roll (INV-012) |
| Choice | The matcher's key is one it was given | Refused |
| Numerals | No digit in L-4 or L-6 text outside a placeholder | Refused |
| Cutoff | `at_or_before_cutoff = document_knowable_at <= cutoff_used`, set by code | Stored, flagged, kept out of training and evaluation (INV-014) |
| Retrieval | Every retrieved passage has `knowable_at <= as_of`; the set is logged | The call is not made |
| Edge | An edge's `knowable_at` is the later of its source's and its match's | Refused if it would be visible before its source |
| Evidence | Each link's span exists and its observation's `knowable_at <= as_of` | The claim is refused; the draft is blocked (INV-023) |
| Replay | Raw output and its hash are logged before any check | Replay reads the log and never calls again (INV-025) |

**The second reader.** Two model families read the same packet. The combining rule is registered before any output is seen, so this is not a re-roll.

| Step | Both agree | They disagree |
|---|---|---|
| L-1 | Both quotes parse to the same value: accepted | `disputed`: kept out of features, sent to the gold-set queue |
| L-2 | A category both found is accepted; tone and materiality when equal | A category one reader found is `disputed` |
| L-3 | Same issuer: accepted | `none`: no link and no edge |

It doubles cost, so it starts on a sample to measure the agreement rate.

### 4.7 The recommender's inputs

Assumption. Each feature is a Signal (PRIM-008): a code version, its parameters, and `knowable_at` equal to the latest of its inputs.

| Family | Examples | From | Bound by cutoff? | Today |
|---|---|---|---|---|
| Price and liquidity | Momentum over 1, 3, 6 and 12 months; volatility; drawdown; traded value; delivery % | NSE prices and delivery; Yahoo | No | Yes, once corporate actions apply |
| Fundamentals | Facts as first reported: growth, margins, accruals | SEC XBRL through `pit_fact` | No | 60 US companies. India: none. |
| Graph (model C) | Sector and peer momentum; customer momentum; adverse events at linked companies | The point-in-time graph | No; edges must be dated | Sector and peer only, flagged for survivorship |
| Rule events | 8-K item and headline pattern flags over 90 days | `registry.flag_rule` | No | Yes |
| Judged events | Counts by category and tone over 30 and 90 days | L-2 with the second reader | **Yes** | Headlines from the first sweep |
| Transcribed facts | Results values and dividends | L-1 | No | No document text yet |

F-023 names momentum, liquidity and volatility as the predictors every method agreed on. They need no LLM. Graph and judged features earn their place only if a model with them beats one without, forward (A-011, SC-8, SC-9).

### 4.8 The recommender's output

The structured output already exists: `RecommendationDetail` in the API surface ([doc 10](docs/10-api-surface.md); `src/backend/models/schemas_ledger.py`). This proposal fills it and adds no field.

| Field | Filled by |
|---|---|
| `instrument`, `market`, `horizon`, `direction` (`buy` only) | Code, from the run and the registered horizon set |
| `terms`: benchmark, cost model, universe and risk policy versions | Code, from the rule registry, frozen at draft |
| `model`: `score`, `rank`, `universe_size` | The trained model, then code |
| `risk` | Code (C-07) |
| `claims[].text` | L-4 with placeholders; code fills the numbers |
| `claims[].evidence` | Code, each link checked (§4.6) |
| `approval` | A named person (G-2). Never a model. |
| `outcome` | The harness (C-11), never generation |

## 5. Models

Research only. Two research sessions read Hugging Face cards, OpenRouter's catalog and docs, vendor pages and arXiv abstracts on 2026-12-11. Rows marked **(R)** were re-read at the source by this session; the rest were not. Model names after mid-2026 come only from those pages. Prices and rankings move often.

### 5.1 The cutoff decides the model per role

Assumption, from INV-014, E-43 and ADR-0006 §4.

| Role | Output checked against the source? | Cutoff matters? | So prefer |
|---|---|---|---|
| L-1, L-3, Triage | Yes | No; history may be backfilled | The most accurate model |
| L-2, L-5 | No: a judgement | **Yes** | The longest eligible window: an older stated cutoff, weights that can be pinned |
| L-4, L-6 | Numbers come from code | No | The cheapest model that passes |
| Retrieval embeddings | The passages are checked; what was missed is not | Forward use: no. Over history: **yes**, because a later encoder ranks with later knowledge. | A pinned revision; for backtests, an encoder dated before the decision |

Eligible window today, with the margin the research note proposes: the stated month's end plus one quarter (Q-25, not yet set). Our arithmetic.

| Model | Stated cutoff | `cutoff_used` | Eligible for judgement |
|---|---|---|---|
| Claude Opus, Sonnet and Haiku 5.5 **(R)** | Jun 2026 | 30 Sep 2026 | About 10 weeks |
| OpenAI GPT-6.2 Sol; GPT-6 Luna | 1 Jun 2026; 18 May 2026 | 30 Sep 2026; 31 Aug 2026 | About 10 to 14 weeks |
| Gemma 4 (open weights) | Jan 2025 | 30 Apr 2025 | About 19 months |
| OLMo 3 (open weights, open data) | Dec 2024 | 31 Mar 2025 | About 20 months; the only cutoff we can audit |
| gpt-oss-20b and -120b; Phi-4 | Jun 2024 | 30 Sep 2024 | About 26 months |
| ChronoGPT and ChronoBERT vintages | 31 Dec of each year, 1999 to 2024 | The vintage before the decision date | Backtests from 2000 to 2025, by construction |
| Qwen 3.x and 4, Gemini 4 Neon and Hydrogen, DeepSeek V4, Kimi K3.1, Mistral Large 4, Granite 4, Sarvam | **Not published** | None | **None.** E-47 refuses them for every step unless Q-25 adopts a fallback such as the release date. |

For the news we hold, nearly every model is past its cutoff: the collector dates from 2026-12-10. The cutoff starts to bind once document history is backfilled. A frontier model gives the best judgements and the shortest history; an older open model gives about two years at lower quality. Which matters more is for the gold set to show (Q-27).

### 5.2 OpenRouter, seen from replay

| Fact | Implication |
|---|---|
| `allow_fallbacks` defaults to `true`, `require_parameters` to `false`; default routing picks by effective cost, throughput, latency and reliability. **(R)** [provider routing](https://openrouter.ai/docs/features/provider-routing) | Pin `only: [one provider]`, `allow_fallbacks: false`, `require_parameters: true`, or the provider can change and a schema can be silently ignored |
| Structured-output support "is determined per endpoint", and "exact compliance is not guaranteed on every endpoint". **(R)** [structured outputs](https://openrouter.ai/docs/features/structured-outputs) | Validate every output in code (§4.6) |
| A `quantizations` filter exists **(R)**. Open-weight models run on 13 to 63 endpoints, from int4 to bf16. | Pin the precision too, or the same name means different numerics |
| `-latest` aliases "can change at any time"; `canonical_slug` is dated. [latest resolution](https://openrouter.ai/docs/guides/routing/routers/latest-resolution) | Never use an alias; log the model the response names |
| `GET /api/v1/generation` returns cost, tokens and the provider that served the call. [get a generation](https://openrouter.ai/docs/api-reference/get-a-generation) | Enough for the INV-025 log |
| `zdr` and `data_collection: deny` exist **(R)**. ZDR leaves Claude only on Vertex, Bedrock or Azure, and Bedrock lacks structured output. [ZDR](https://openrouter.ai/docs/features/zdr) | Claude with ZDR and strict schemas narrows to Vertex or Azure |
| Batch is "typically 50%" cheaper and may move a batch between providers. [batch](https://openrouter.ai/docs/guides/features/batch-api) | Not pinned; not for judgements |
| Prices pass through; 5.5% on credit purchases. [FAQ](https://openrouter.ai/docs/faq) | About the provider's price plus 5.5% |

Anthropic states: "Every Claude model ID is a pinned snapshot, including the dateless IDs used from the 4.6 generation on." **(R)** [models overview](https://platform.claude.com/docs/en/models/overview). This answers an item ADR-0005 lists as unverified, and part of U-12.

Assumption: OpenRouter suits a comparison bench, several candidates on one gold set under one key. Production steps are simpler to pin through direct provider APIs or our own hosting. Either way it is a new vendor and needs an ADR.

### 5.3 Hosted models

From OpenRouter's catalog and the vendors' pages. USD per million tokens, input and output.

| Model | Price | Stated cutoff | Open weights | Finance evidence | Fit |
|---|---|---|---|---|---|
| Claude Opus 5.5 **(R)** | 4 / 20 | Jun 2026 | No | Vals Finance Agent 67.85 | Long or hard filings |
| Claude Sonnet 5.5 **(R)** | 2 / 10 | Jun 2026 | No | Vals Finance Agent 67.28 | Primary transcriber, matcher, thesis watcher |
| Claude Haiku 5.5 **(R)** | From 0.10 / 0.50 | Jun 2026 | No | Artificial Analysis finance 44 | Triage, wording, digest; forward judgements |
| OpenAI GPT-6.2 Sol | 2 / 10 | 1 Jun 2026 | No | Artificial Analysis finance 57 | Second reader |
| OpenAI GPT-6 Luna | 0.10 / 0.50 | 18 May 2026 | No | – | Cheap second reader |
| Google Gemini 4 Neon | 3 / 15 | Not published | No | Leads the Vals Finance Index, 68.31 | Blocked by E-47 |
| DeepSeek V4 Pro | 0.55–1.98 / 1.65–5.94 | Not published | Yes, MIT | – | Blocked by E-47 |
| Mistral Large 4 | 0.7 / 2.1 | Not published | Yes, modified MIT | Vals Finance Agent 61.72 | Blocked by E-47 |
| gpt-oss-120b | 0.03–0.35 / 0.15–0.95 | Jun 2024 | Yes, Apache 2.0 plus a usage policy | Artificial Analysis finance 8 | Long window, weak; must pass the gold set |

Benchmarks: [Vals Finance Index](https://vals.ai/benchmarks/finance_index) and [Vals Finance Agent v2.1](https://vals.ai/benchmarks/fabv2-1) (both 9 Dec 2026), [Artificial Analysis finance index](https://artificialanalysis.ai/indexes/finance-and-accounting) (undated). **None covers Indian filings, 8-K judgements or our 22 categories.** They rank candidates for a trial and do not replace the gold set (SC-8).

### 5.4 Open weights on Hugging Face

**Language models for self-hosted steps.** vLLM's constrained decoding takes a JSON schema or a `choice` list, which matches a fixed enum ([vLLM](https://docs.vllm.ai/en/latest/features/structured_outputs.html)).

| Model | Size, context | Licence | Cutoff | Fit |
|---|---|---|---|---|
| [google/gemma-4-26B-A4B-it](https://huggingface.co/collections/google/gemma-4) (also 12B) | 26B mixture of experts, about 4B active; 256K | Apache 2.0 | Jan 2025 | Best balance of quality, licence and window |
| [openai/gpt-oss-20b](https://huggingface.co/openai/gpt-oss-20b) | 21B, about 4B active; 131K | Apache 2.0 plus a usage policy (not read) | Jun 2024 | Longest window among capable models |
| [allenai/OLMo-3-1125-32B](https://huggingface.co/allenai/OLMo-3-1125-32B) | 32B; 65K | Apache 2.0 | Dec 2024, data public | The only auditable cutoff; weaker |
| [numind/NuExtract3](https://huggingface.co/numind/NuExtract3) | About 4B | Apache 2.0 | Not published | Extraction-tuned, verbatim-string fields; blocked by E-47 as it stands |
| [microsoft/phi-4](https://huggingface.co/microsoft/phi-4) | 14B; 16K | MIT | Jun 2024 | Cheap; English only |

**Point-in-time models for backtests** ([He, Lv, Manela, Wu](https://arxiv.org/abs/2502.21206)): [manelalab ChronoBERT and ChronoGPT](https://huggingface.co/manelalab), MIT, yearly vintages 1999 to 2024, about 1.5B parameters, English only, `trust_remote_code` (pin the revision and review the code). [DatedGPT](https://huggingface.co/datedgpt/datedgpt-2024-base) states no licence, so it is blocked.

**Retrieval and matching** (model B, and narrowing L-3 candidates): [Qwen3-Embedding-0.6B or 4B](https://huggingface.co/Qwen/Qwen3-Embedding-8B) with [Qwen3-Reranker](https://huggingface.co/Qwen/Qwen3-Reranker-4B) (Apache 2.0), and [BGE-M3](https://huggingface.co/BAAI/bge-m3) sparse vectors (MIT) for lexical matching. The leaderboard ranks on the cards are the vendors' claims from 2025. For forward use the encoder's cutoff does not bind. For retrieval over history, and for any embedding used as a feature, it does (INV-014). Point-in-time encoders for earnings calls, with yearly cutoffs from 2010 to 2024, are reported in [Brini, 2026](https://arxiv.org/abs/2611.14325) (preprint; weights not checked).

**Graph** (model C): no model is needed for rungs 1 and 2. Graph features are code. A graph neural network is rung 3 and needs its own ADR (ADR-0009, Consequences).

**Finance classifiers: mostly licence traps.** ProsusAI/finbert is CC BY-NC-SA. The yiyanghkust FinBERTs state no licence. Most sentiment models are trained on Financial PhraseBank (CC BY-NC-SA 3.0). SEC-BERT and FiNER-139 are share-alike. Assumption: a cheap tone classifier, if wanted, is a ChronoBERT vintage fine-tuned on labels we own.

**Time-series foundation models: do not use in v0.** A pre-registered test of Chronos-2, TimesFM 2.5, Moirai 2, TiRex and Chronos-Bolt found 0 of 160 cells beat a no-change forecast ([Upadhyay](https://arxiv.org/abs/2611.12141)). Off-the-shelf models trail tree ensembles on daily excess returns ([Rahimikia, Ni, Wang](https://arxiv.org/abs/2511.18578)). Their pretraining mixes undated financial series, so no cutoff can be fixed (INV-014).

**Tabular challengers to the tree model**, pretrained on synthetic data only: [Mitra](https://huggingface.co/autogluon/mitra-classifier) (Apache 2.0) and [TabPFN v2](https://huggingface.co/Prior-Labs/TabPFN-v2-reg) (Apache 2.0 plus attribution). TabPFN 2.5 is non-commercial.

**Indian languages**: [Sarvam-30B](https://huggingface.co/sarvamai/sarvam-30b) (Apache 2.0; no published cutoff, so blocked by E-47) and [IndicBERTv2](https://huggingface.co/ai4bharat/IndicBERTv2-MLM-only) (MIT) as a base for a Hindi classifier. The quote check always runs on the original text.

### 5.5 Proposed line-up

Assumption. Every cell is a candidate for a trial. Claude rows fit ADR-0005 as proposed; every other row needs it amended (§6, decision 4).

| Role | Primary | Second reader | For documents before mid-2026 |
|---|---|---|---|
| Triage | Claude Haiku 5.5 | – | Gemma 4 12B, self-hosted |
| L-3 Matcher | Claude Sonnet 5.5 | GPT-6.2 Sol | Not needed: checked against the ID map |
| L-1 Transcriber, edges included | Claude Sonnet 5.5; Opus 5.5 for long filings | GPT-6.2 Sol, or Gemma 4 | Not needed: the quote check makes backfill safe |
| L-2 Judge | Claude Sonnet or Haiku 5.5, forward only | GPT-6 Luna | gpt-oss-20b or Gemma 4, pinned; ChronoGPT vintages before 2025 |
| L-5 Thesis watcher | Claude Sonnet 5.5, fed by retrieval | – | Not needed: forward only |
| L-4 Wording, L-6 Digest | Claude Haiku 5.5 | – | – |
| Retrieval | Qwen3-Embedding-0.6B and Qwen3-Reranker, with BGE-M3 sparse; code decides | – | Pinned revision |
| Predictor (C-06) | Not an LLM: rung 1 linear, rung 2 gradient-boosted trees, graph features included (ADR-0009) | Challenger: Mitra or TabPFN v2 | – |
| Time-series foundation model | None in v0 | – | – |

### 5.6 A trial fixed before any call

Assumption. Each candidate on each step is a registered trial (INV-012).

| Criterion | Measured on | Pass |
|---|---|---|
| Accuracy against the rule baseline | The step's gold set (BL-111; research note §4.2) | Paired McNemar win, p < 0.05, above the floor of Q-26 |
| Schema-valid on the first attempt | Every call | Above a rate the owner sets |
| Quote verified | L-1, L-2, L-5 | Above a rate the owner sets |
| False match | L-3 | Below the ceiling of Q-26 |
| Retrieval recall at k | A retrieval gold set: claim, document, the passages that bear on it | Above a rate the owner sets |
| Re-identification under masking | L-2 | Reported, not a gate |
| Agreement with the second reader | Paired steps | Reported; it sets the reader's cost |
| Cost and latency per 1,000 documents | Every call | Inside the cap of BL-005 |

Order of work, by what the store can feed today:

1. **Tier 4 on price features**, the floor every other part must beat (rungs 0 and 1; BL-205, BL-304), once a licensed dataset exists.
2. **L-3 on headlines.** The data exists, and a false match is the costly error.
3. **L-2 on headlines and 8-K records**, against `registry.flag_rule`.
4. **Graph features from sectors and peers**, flagged for survivorship, as a registered trial.
5. **L-1 on SEC filing text**, with a declared contact (§2.4 point 8), including major-customer edges.
6. **Retrieval for L-5 and long filings**, once document text exists.

## 6. Decisions for the owner

A decision with no Q-item is new. It goes to `docs/open-questions.md` if this proposal moves into `/docs`.

| # | Decision | Item | Blocks |
|---|---|---|---|
| 1 | Accept the verdict of §3.5: A as the spine, C as a feature layer, B as a retrieval tool. Or choose another. | New | §4 |
| 2 | Confirm that each "agent" is a single-call step ordered by code. A team of agents that decides needs an ADR that supersedes ADR-0008. | New | §1 |
| 3 | Add Triage and the Second reader to doc 05 §2.2, and retrieval and the graph as components, or drop them | New | §4.2 |
| 4 | Accept or amend ADR-0005 to allow more than one provider behind the one interface: direct providers, an aggregator such as OpenRouter, self-hosted open weights, or a mix | Q-06 | Any trial in §5 |
| 5 | Choose the judgement model with the eligible window in view | Q-27 | L-2, L-5 |
| 6 | Set how `cutoff_used` is fixed and the margin, and what a model with no published cutoff gets: refused, as E-47 reads today, or its release date plus the margin | Q-25 | L-2, L-5; every unpublished cutoff in §5.1 |
| 7 | Accept or amend the 22 event categories, `tone` and `materiality` | Q-24 | L-2 schema |
| 8 | Set the gold-set gates, retrieval recall included | Q-26, Q-05 | SC-8 for every step |
| 9 | Get written answers from NSE and BSE, and read every source's terms. Until then nothing trains. | Q-28; ST-003 | Any trained model; Indian graph edges |
| 10 | Name the contact the SEC collector declares. The value lives in `.env`, never in the repository. | New | L-1 on SEC text; US graph edges |
| 11 | Choose a dated source for sectors and index membership, or accept the survivorship flag on graph features | New; H-5 | Model C |
| 12 | Set a spend cap for a model trial | BL-005; OQ-014 | §5.6 |
| 13 | Choose a form for the chief of staff of §3.6: the reshaped form (proposed), agents as a research tool outside the pipeline, or an ADR that supersedes ADR-0008 for bounded agents | New | §3.6 |
| 14 | Decide whether to collect from web search at all. If yes: a vendor ADR, its terms read, fixed query templates built from public identifiers, and forward collection only. | New; ST-003 | The web collector of §3.6 |

## 7. What was not done

| Not done | Why |
|---|---|
| No model was called, downloaded or signed up for. No spend. | ADR-0005 and ADR-0006 are Proposed |
| The MCP was not run. Every volume in §2 is as its author documented it. | Not installed on this machine |
| Model facts come from research sessions' page reads. Only rows marked (R) were re-read here. Unpublished cutoffs, Hindi quality, the live MTEB ranks and several licence texts were not verified. | §5 |
| No graph, index or retrieval was built or measured. Model B and C judgements are from the literature and the docs. | A proposal |
| Not found: an independent re-test of graph-network gains with dated graphs and costs, or a paper on look-ahead in stock-graph construction. The graph look-ahead point rests on our reading of one paper. Cohen and Frazzini say customers had to be named; the current ASC 280 text says not, and the pre-2020 S-K wording was not read. | Gaps in the literature search |
| §3.6 adds no new research. Its findings are those already cited in §3.1 and §3.2. | Prompt #114 asked for an analysis of an idea, not a search |
| No doc, ADR, storyboard file or code was changed. The only other change is the prompt log. | The owner asked for a proposal in the root |
| `recommender.md` has no doc number and is not in the README register. Moving it into `/docs` would need both, a trace in 07 and the new items in open-questions. | Kept in the root for now, at the owner's request |
