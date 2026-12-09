# Research note: qualitative sources, timestamps, event categories and gold sets

Status: **Proposed**. A research output for issue #32. The owner has not reviewed it. It decides nothing · Last updated: 2026-12-08 · Depends on: [01](01-epistemics.md), [02](02-ontology.md), [05](05-architecture.md), [ADR-0006](adr/0006-data-sources.md), [ADR-0008](adr/0008-ai-central-mlops.md), [ADR-0012](adr/0012-data-schema-and-repository-layout.md)

This note answers the four phases of issue #32. It feeds ADR-0006, ST-003, ST-102, ST-104, ST-108, ST-111, ST-113 and the open term T-10. Where part of it becomes build work, that part becomes a story in the storyboard first (E-82).

## 0. How to read this note

### 0.1 Labels

| Label | Meaning here |
|---|---|
| **Finding** | Sourced. Carries a URL. Every URL in this note was accessed on **2026-12-08**. |
| **Assumption** | Ours. Includes every design proposal and every inference. A proposal stays an assumption until the owner accepts it. |
| **Open question** | Undecided. Listed in §7 and in [open questions](open-questions.md). |

### 0.2 Status of each finding (E-92)

| Mark | Meaning |
|---|---|
| **R** | The page itself was read. |
| **S** | Only a search-result summary was seen. Not read at the source. |
| **N** | Not confirmed. Not found, or inferred. |

Two limits apply to **R**.

- The fetch tool summarises an HTML page through a small model. A quote from an HTML page is as the tool returned it. For PDFs the text was extracted locally and read.
- **No page of nseindia.com or bseindia.com was read.** BSE answered HTTP 403 and NSE timed out. Every claim about an NSE or BSE site is **S** or **N**, or comes from a mirror of an exchange notice.

### 0.3 Method and guardrails

| Guardrail | How it was kept |
|---|---|
| No bulk download, scraping or sign-up (ADR-0006) | Pages and a hand-picked handful of filings were read. No dataset, zip or CSV was downloaded. No vendor was registered with. |
| sec.gov fair access (F-019) | About 35 requests, one at a time bar one batch of three. The fetcher could not declare a User-Agent. Nothing was blocked. |
| No licensed data committed (E-103) | Only this note and its tables are committed. No sample of a document is kept. |
| No LLM spend (INV-020, INV-027) | Research used a search tool and page reads only. No LLM call was made as evidence. |
| Training cutoff noted where the study depends on it (INV-014) | §4.4. |

### 0.4 Result in brief

| # | Result | Where |
|---|---|---|
| 1 | EDGAR stamps a second-precision **acceptance time** on every filing. It does not stamp the first moment a filing is visible on sec.gov. Proposed US rule: `knowable_at = max(acceptance time, filing date at 06:00 ET)`. | §2.2 |
| 2 | The two US time fields are not alike. The header gives Eastern time. The API gives UTC. The company-facts API and the quarterly data sets differ in whether they carry a time at all. | §2.1 |
| 3 | India has four clocks on one filing: the letter date, the event time, the exchange-received time and the exchange-disseminated time. Only the last two are exchange stamps. No exchange page was read, so the field names are unconfirmed. | §2.1 |
| 4 | An Indian earnings-call transcript may be filed up to five working days after the call. Using the call date as its `knowable_at` would leak up to a week. | §2.2 |
| 5 | **No public term read permits or bars model training for any source.** Every source needs a written answer from its licensor before training (RB-6, ST-003). | §1.5 |
| 6 | An 8-K item number, a form type or an exchange category already labels many events by rule. That is a free baseline that an LLM judgement must beat (SC-8). | §3.4 |
| 7 | A first set of 22 event categories is proposed. T-10 is answered as a draft, not closed. | §3 |
| 8 | 200 items cannot support a pass or fail gate on 22 categories. A 95% interval on 0.90 accuracy at n = 200 is 0.851 to 0.934. A paired win over a baseline needs a gap of about 7 to 8 points. | §4.3 |
| 9 | The newest Claude models state a June 2026 cutoff. With the proposed margin, about ten weeks of documents are eligible today. Sonnet 5, with a January 2026 cutoff, has about seven months. This bears on ADR-0005. | §4.4 |
| 10 | Every study read finds the look-ahead effect gone after the cutoff. Stated cutoffs are not exact, and entity masking does not stop a model from naming the company. | §4.5 |

## 1. Phase 1: source catalogue

The tables give, per source: access, format, volume, licence posture and value. **Value** uses four uses: **(a)** transcribed facts (L-1), **(b)** categorical judgements (L-2), **(c)** name matching (L-3), **(d)** thesis watch (L-5) (doc 05 §2.2).

Licence posture is a record for ST-003. This note decides nothing about it.

```mermaid
flowchart LR
    P[Primary and free<br/>EDGAR, exchange filings] --> A[Collect forward]
    V[Paid and aggregated<br/>transcripts, news] --> B[Licence read first]
    A --> C[Admission tests C-18]
    B --> C
    C --> D[(Point-in-time store)]
    D --> L[L-1 to L-3]
```

### 1.1 United States

| Source | Access | Format | Volume | Value | St. | URL |
|---|---|---|---|---|---|---|
| 10-K annual report. Due 60, 75 or 90 days after year end by filer size | Free. 10 requests a second. A declared User-Agent. | Inline XBRL (HTML plus tags) | 7,799 issuers filed an annual report (10-K, 10-KT, 20-F, 40-F) in the year to 2026-Q2. Counts issuers, not filings. | a, b, c | R | [form](https://www.sec.gov/files/form10-k.pdf); [issuers](https://www.sec.gov/data-research/statistics-data-visualizations/reporting-issuers); [XBRL](https://www.sec.gov/structureddata/osd-inline-xbrl.html) |
| 10-Q quarterly report. Due 40 or 45 days after quarter end | As above | Inline XBRL | 10-Q, 10-K, 20-F and 40-F together: 28,497 in 2025. An aggregator, basis unclear. | a, b, c | R | [form](https://www.sec.gov/files/form10-q.pdf); [OTC Markets](https://blog.otcmarkets.com/2026/02/18/edgar-online-2025-filing-trends/) |
| 8-K current report. Due four business days after the event | As above | Inline XBRL cover page. Text, HTML and exhibits (EX-99.1 holds press releases). | 8-K and 6-K together: 96,947 in 2025. An aggregator. About 8,000 a month. | a, b, c, d | R | [form](https://www.sec.gov/files/form8-k.pdf); [OTC Markets](https://blog.otcmarkets.com/2026/02/18/edgar-online-2025-filing-trends/) |
| DEF 14A proxy. Feeds 10-K Part III | As above | HTML. Format and deadline not confirmed. | 14,370 definitive proxies in 2025. An aggregator. | a, b | N | [OTC Markets](https://blog.otcmarkets.com/2026/02/18/edgar-online-2025-filing-trends/) |
| Forms 3, 4, 5. Form 4 is due the second business day | As above | XML (structured) | Insider forms 3, 4, 5 and 144: 220,755 in 2025. An aggregator. | a (no LLM needed) | R | [form 4](https://www.sec.gov/files/form4.pdf); [OTC Markets](https://blog.otcmarkets.com/2026/02/18/edgar-online-2025-filing-trends/) |
| Schedules 13D and 13G. 13F within 45 days of quarter end | As above | 13D and 13G are structured XML from 2024-12-18. 13F format not confirmed. | 13F: 42,614 in 2025. An aggregator. | a (no LLM needed) | R | [fact sheet](https://www.sec.gov/files/33-11253-fact-sheet.pdf); [13F](https://www.sec.gov/files/form13f.pdf) |
| 6-K, 20-F, 40-F (foreign issuers). 20-F due four months after year end | As above | 20-F and 40-F in Inline XBRL | Within the annual-report count above | a, b | R | [6-K](https://www.sec.gov/files/form6-k.pdf); [20-F](https://www.sec.gov/files/form20-f.pdf) |
| NT 10-K and NT 10-Q (Form 12b-25 late notice). Extends the due date by 15 or 5 calendar days | As above | Text | Not found | b (late filing as an event) | R | [form](https://www.sec.gov/files/form12b-25.pdf) |
| Amendments (10-K/A and others) | As above | Same as the original | Not found | a | R | [sample](https://www.sec.gov/Archives/edgar/data/320193/000119312510012091/0001193125-10-012091-index.htm) |

Licence posture, all SEC rows (**Finding**, R):

- The SEC says information on sec.gov "may be copied or further distributed ... without the SEC's permission". The page has no explicit copyright or public-domain statement. [privacy page](https://www.sec.gov/about/privacy-information)
- Fair access is a limit, not a licence: 10 requests a second, a declared User-Agent, "download only what you need". [accessing EDGAR data](https://www.sec.gov/search-filings/edgar-search-assistance/accessing-edgar-data)
- The SEC does not allow "botnets or automated tools to crawl the site". One page says "unclassified" bots. No SEC statement on AI or machine-learning use was found.
- Copyright of third-party text inside an exhibit (an issuer's press release, a wire's text) is a separate point. Needs counsel.
- EDGAR Next (mandatory 2025-09-15) needs a login for filers, not for readers: "No login is necessary" to view public filings. The FAQ is silent on `data.sec.gov`. [FAQ](https://www.sec.gov/submit-filings/improving-edgar/edgar-next-improving-filer-access-account-management/edgar-next-frequently-asked-questions)

### 1.2 India

No page of NSE or BSE was read. Rows rest on SEBI circulars, mirrors of exchange notices, law-firm notes and vendor pages.

| Source | Access | Format | Volume | Value | St. | URL |
|---|---|---|---|---|---|---|
| Corporate announcements under LODR Reg 30 (NSE and BSE) | Free to view. Exchange terms on automated collection: see below. Paid feeds exist. | PDF. XBRL follows within 24 hours. Scanned PDFs need OCR. Language: no rule found. | No official figure for announcements. About 4,650 BSE-listed and 2,891 NSE-listed companies. | a, b, c, d | S | [BSE products](https://www.bseindia.com/market_data_products.html?flag=eod); [BSE notice 2023-12-08](https://ca2013.com/wp-content/uploads/2023/12/BSE_Circular_08.12.2023.pdf) |
| Financial results, Reg 33. Quarterly in 45 days, annual in 60. Integrated filing from the quarter to 2024-12-31. | As above | PDF and XBRL | As above | a, b | R | [master circular](https://nsdl.com/nsdl/2026-05/03_SEBI_Circular_dated_January_30_2026.pdf); [Reg 33](https://ca2013.com/lodr-regulation-33/) |
| Shareholding pattern, Reg 31 (21 days after quarter end). It has a field for shares pledged by promoters. | As above | Structured filing | As above | a (no LLM needed) | R | [Reg 31](https://ca2013.com/lodr-regulation-31/) |
| Pledge and encumbrance, SAST Reg 31 (promoter, 7 working days). Substantial holders, SAST Reg 29 (2 working days). | As above | Exchange pages | Not found | a (no LLM needed) | R | [SAST 31](https://ca2013.com/toc-regulation-31/); [SAST 29](https://ca2013.com/toc-regulation-29/) |
| Insider trades, PIT Reg 7 (Form C to the exchange within 2 trading days of the company's receipt) | As above | Exchange pages | Not found | a (no LLM needed) | R | [PIT 7](https://ca2013.com/pit-regulation-7/) |
| Annual report, Reg 34 (to the exchange within 21 working days of the AGM) | As above | PDF, often large | Not found | a, b, c | R | [Reg 34](https://ca2013.com/lodr-regulation-34/) |
| Earnings-call audio and transcript, Reg 30 Schedule III Part A | As above | Audio. Transcript as PDF. English. | Not found | a, b, d | R (mirror) | [Reg 30](https://ca2013.com/lodr-regulation-30/) |
| Credit rating rationale (agency sites, and exchange system feeds since 2025-08-02) | Free on the agency site | Crisil: an HTML page dated to the day. ICRA and CARE: PDF. | Not found | a, b, d | R (Crisil); S (ICRA, CARE) | [Crisil sample](https://www.crisil.com/mnt/winshare/Ratings/RatingList/RatingDocs/SBICardsandPaymentServicesLimited_October%2014_%202025_RR_380769.html); [system-driven feed](https://taxguru.in/sebi/nse-implements-system-driven-disclosure-ratings.html) |
| SEBI orders (11 categories, including SAT, adjudication, settlement) | Free | Not visible | Not found | b | R (index) | [SEBI orders](https://www.sebi.gov.in/enforcement/orders.html) |

Archive depth: BSE states historical corporate data from 2006 on a paid product page (**S**). Free-search depth is not confirmed. A company keeps filings on its website for five years (Reg 30(8)) (**R**). A rating agency keeps its disclosures for ten years (**S**).

Licence posture, India (**Finding** unless marked):

| Source | What the public terms say | St. | URL |
|---|---|---|---|
| NSE website terms | Bars scraping. The phrase "systematic or automated data collection" was relayed by search. The page was not read. | S | [terms](https://www.nseindia.com/nse-terms-of-use) |
| NSE Data Usage and Sharing Policy (3 Oct 2024) | Market data moves only under "Relevant Agreements". No machine-learning, derived-data or display terms visible in the summary. | R (summary) | [summary](https://teamleaseregtech.com/updates/article/35757/nse-issued-the-data-usage-and-data-sharing-policy) |
| NSE research data (corporate announcements and shareholding listed) | Research use "strictly limited to academic and non-commercial use". A request form is needed. | S | [page](https://www.nseindia.com/static/research/initiatives-data-for-research) |
| NSE paid corporate data | Announcements, shareholding and fundamentals by SFTP after 8 PM IST daily. Point-in-time stamps not stated. | S | [page](https://www.nseindia.com/market-data/corporate-data-subscription) |
| BSE website terms and data products | "All rights reserved". No scraping clause seen. Paid corporate data direct or through vendors. Outside India the licensor is Deutsche Börse. | S | [disclaimer](https://bseindia.com/static/fpi/Disclaimer.aspx); [products](https://www.bseindia.com/market_data_products.html?flag=eod) |
| SEBI website policy | Reproduction free "after taking proper permission". Attribution required. Silent on automated access. | R | [policy](https://www.sebi.gov.in/website-policy.html) |

This repeats and extends ADR-0006 "Licence reading, first pass". The earlier conclusion holds: **no Indian exchange data is pulled or used for training** until the owner has the signed terms (RB-6, OQ-011).

### 1.3 Earnings-call transcripts, press releases and news (both markets)

Paid and aggregated sources. Every row needs counsel. A row marked N means the clause was not found.

| Source | Cost class | Coverage start | Timestamp as exposed | Licence posture on training and reuse | Value | St. | URL |
|---|---|---|---|---|---|---|---|
| Seeking Alpha transcripts | Free recent, paid history | Not found | Target: 6 hours after a one-hour call. A date only. | Terms: personal, non-commercial use. Bars robots and data mining. No AI clause. | a, b | R | [transcripts](https://about.seekingalpha.com/transcripts); [terms](https://about.seekingalpha.com/terms) |
| Motley Fool transcripts | Free | Not found | One date, no time | Clauses not located | a, b | R (listing); N (clauses) | [listing](https://www.fool.com/earnings-call-transcripts/) |
| Quartr API | Paid, contact sales | Not stated. 65 markets. | 95% of transcripts within 45 minutes of call end. Raw and edited versions are separate records. | Internal-use and redistribution terms are separate. Search summaries say "non-transferable and non-sublicensable" and a training bar in the redistribution terms. PDFs would not decode. | a, b, c | R (docs); S (terms) | [data overview](https://quartr.com/docs/data-overview); [terms](https://quartr.com/terms-of-service) |
| FactSet transcripts | Paid | 2003 (events from 2000). A marketplace listing says 1999 for North America. | Datasets "include all historical revisions" | Not read | a, b, c | S; R (listing) | [AWS listing](https://aws.amazon.com/marketplace/pp/prodview-flqwt3rygvdda) |
| LSEG transcripts | Paid | 2001, over 10,200 companies. India not named. | "Real-Time (Delayed)". No field names. | As reproduced by AlphaSense: display, reproduction or derivative works "expressly prohibited" without permission. Internal use allowed. | a, b, c | R | [LSEG](https://www.lseg.com/en/data-analytics/financial-data/company-data/events/earnings-transcripts-briefs/transcripts-database); [terms](https://www.alpha-sense.com/3p-terms) |
| S&P machine-readable transcripts | Paid | 2004. Over 13,600 entities. | Not found | Not read | a, b, c | S | [marketplace](https://marketplace.spglobal.com/en/datasets/machine-readable-transcripts-(45)) |
| AlphaSense | Paid | Not found | Not found | Terms of 2026-06-05: bars scraping, bars use with a third-party AI tool or LLM, assignment needs written consent. One customer addendum: "Licensee may not use the Data to Train any AI Tool". | a, b | R | [terms](https://www.alpha-sense.com/terms/) |
| Financial Modeling Prep | Paid | Not found | Not found | Pages returned 403. Terms not read. | a, b | S | [FAQ](https://site.financialmodelingprep.com/faqs) |
| Visible Alpha transcripts | Paid | Not found | Not found | Not found | – | N | – |
| Indian company transcripts (Reg 30) | Free | Voluntary from 2021-04-01, mandatory from 2022-04-01 | Filing time at the exchange | Exchange terms apply. Not stated for training. | a, b, d | R (mirror) | [Reg 30](https://ca2013.com/lodr-regulation-30/) |
| Trendlyne, AlphaStreet (Indian transcripts) | Free to view | Not found | Not found | Trendlyne bars a "searchable, machine-readable database" without consent. Screener bars "any commercial purpose". StockEdge bars "scrape, spider, or crawl". | a, b | R (terms); S (hosting) | [Trendlyne](https://trendlyne.com/terms); [Screener](https://www.screener.in/guides/terms); [StockEdge](https://www.stockedge.com/Terms) |
| PR Newswire | Free to read | Not found | RSS `pubDate` in UTC. Two samples ended ":00" seconds, so probably the minute. | Terms (2023-09-01) bar robots, data mining and "training a machine learning or artificial intelligence (AI) system". Its Nov 2025 marketing says content is "equally accessible for AI training". The terms bind. | a, b, c, d | R | [terms](https://www.prnewswire.com/terms-of-use/); [RSS](https://www.prnewswire.com/rss/news-releases-list.rss) |
| Business Wire | Free to read | Not found | Minute precision in aggregators (EDT) | Page returned 403. Summaries: use limited to submitting, RSS and reading. | a, b | S | [terms](https://www.businesswire.com/terms-of-use) |
| GlobeNewswire | Free to read | Not found | Not found | Customer terms bar "spiders" or "bots". No AI clause. Reader terms not found. | a, b | R | [terms](https://portal.notified.com/terms-conditions/en) |
| LSEG and Reuters news | Paid | 1996 (1987 in other sources) | Milliseconds, UTC. "Point-in-time" claimed. | Not stated on the page. Summaries: Thomson Reuters general terms restrict AI training. | b, d | R (LSEG); S (terms) | [LSEG](https://www.lseg.com/en/data-analytics/financial-news-service/machine-readable-news) |
| Factiva | Paid | Not found | Not found | A university library says text and data mining "is not permitted for Factiva". Dow Jones says 8,000 sources are licensed for generative AI. Training rights not stated. | b, d | R | [library](https://www.ub.uzh.ch/en/ueber-die-ub/news/database-factiva.html) |
| Bloomberg | Paid | Not found | Not found | Bars scrapers and data mining. Content "may not be used to construct a database of any kind". | b, d | R | [terms](https://www.bloomberg.com/notices/tos/) |
| RavenPack (via WRDS) | Paid | 2000 | "Point-in-time records" claimed. Versioning not described. | Terms not found | b, d | R | [WRDS](https://wrds-www.wharton.upenn.edu/pages/about/data-vendors/ravenpack/) |
| GDELT | Free | Events 1979. Knowledge graph from 2013-04-01. | Keyed on when an item was "found", not published. Updates every 15 minutes. | "Unlimited and unrestricted use for any academic, commercial, or governmental use". No named licence. AI not addressed. Publisher text rights remain. | b, d | R | [about](https://www.gdeltproject.org/about.html); [data](https://www.gdeltproject.org/data.html) |
| Benzinga | Paid | Not found | Fields not found | A reseller's schedule (2026-09-21) bars use "to train generalized AI models". Benzinga's own marketing says its data is licensed for AI. The direct contract was not read. | b, d | R (schedule) | [schedule](https://www.firecrawl.dev/terms/third-party-data/benzinga/C-1.0.0) |
| Massive (formerly Polygon.io) news | Paid | 2016, "sparse before late April 2021" | `published_utc` is the publisher's time, to the second. No field records when it reached the vendor. | Not read | b, d | R | [docs](https://massive.com/docs/rest/stocks/news) |
| Tiingo news | Free and paid tiers | Up to 1995 (enterprise only). Others get 3 months. | `publishedDate` is the source's claim. `crawlDate` is the vendor's ingest time, UTC. | Free, Power and Commercial tiers are "Internal Use Only". Only Enterprise has history and redistribution. No AI clause found. | b, d | R | [docs](https://www.tiingo.com/documentation/news); [products](https://www.tiingo.com/products/news-api) |
| Alpha Vantage news sentiment | Free and paid | Not found | Query times in minutes. Response format not found. "Powered by data from the GDELT Project". | Personal, non-commercial unless agreed in writing (summary) | b | R (docs); S (terms) | [docs](https://www.alphavantage.co/documentation/) |
| Marketaux | Free to paid | Not stated | Not found | Site terms (2021): "personal, non-commercial use". "We may assign any or all of our rights". Terms may not cover the API. | b | R | [terms](https://www.marketaux.com/tos) |
| Indian publishers (Economic Times, Business Standard, Moneycontrol, Mint) | Free and paywalled | Not found | Not found | Fetches blocked. A third-party summary says Mint bars automated scraping. | b, d | N | – |

Context for the licence reading (**Finding**, needs counsel, not legal advice):

- *Thomson Reuters v. Ross*: on 2026-09-29 the Third Circuit affirmed that copying Westlaw headnotes to train a non-generative legal search tool was not fair use. It said generative AI training was not decided. [Ballard Spahr](https://www.ballardspahr.com/insights/alerts-and-articles/2026/10/third-circuit-addresses-fair-use-in-ai-training-but-leaves-generative-ai-questions-unresolved) (R)
- *ANI v. OpenAI*, Delhi High Court: on 2026-07-24 a single judge refused an interim injunction and held, prima facie, that storing works for LLM training fell within fair dealing under s.52(1)(a). The suit continues. An appeal is reported; reports disagree on the next hearing date. [Legal Republic](https://www.legalrepublic.in/high-courts/delhi-hc/ani-media-openai-copyright-interim-injunction-delhi-hc-2026/) (R)

### 1.4 Which source serves which use

Assumption (our reading of §1.1 to §1.3). Y fits. P fits in part.

| Source class | a. Facts | b. Judgement | c. Names | d. Thesis watch | Main point-in-time weakness |
|---|---|---|---|---|---|
| SEC periodic reports and 8-K | Y | Y | Y | Y | After 5:30 pm ET the filing date is the next day. The first public moment is not stamped. |
| SEC ownership forms and 13D, 13G, 13F | Y (structured) | P | Y | P | A 10 pm cut-off for some forms. Structured, so a rule reads them. |
| Indian exchange announcements | Y | Y | Y (exchange symbol) | Y | Four clocks on one filing. XBRL copy follows the PDF by up to 24 hours. |
| Indian transcripts and presentations | Y | P | Y | Y | Up to five working days after the call. |
| Vendor transcripts | Y | P | Y | P | Call time is not posting time. An edited transcript replaces a raw one. |
| Wire press releases | Y | Y | Y | Y | Minute-level stamps. The 8-K copy can come later. |
| Vendor news | P | Y | P | Y | Published time versus ingest time. Syndicated duplicates. Re-scored history. |
| Publisher pages | P | Y | P | Y | Edits after publication. Undated updates. Paywalls. |
| GDELT | P | P | P | P | Found time, not publication time. |

### 1.5 Hand-off to ST-003 and ADR-0006

Assumption. The owner decides. This table lists the question for each source and what the public terms already say. A blank answer is the work of ST-003.

| Source group | Collect | Train | Derive | Display | Transfer to a buyer | What the public terms say |
|---|---|---|---|---|---|---|
| SEC EDGAR | Yes, under fair access | Not addressed | Not addressed | Public information, may be redistributed | Not addressed | §1.1. Exhibit copyright needs counsel. |
| NSE announcements and data | Bars automated collection (S) | Not stated | Policy says derived data shared outside needs a separate agreement (ADR-0006) | Policy governs redistribution | Not stated | §1.2. Written answer needed. |
| BSE announcements and data | No scraping clause seen (S) | Not stated | Not stated | "All rights reserved" | Not stated | §1.2. Written answer needed. |
| SEBI pages | Permission by mail | Not stated | Not stated | With attribution | Not stated | §1.2 |
| Vendor transcripts | By contract | Bars found at AlphaSense, and in snippets for Quartr and LSEG | LSEG bars derivatives | By contract | Written consent at AlphaSense. Non-transferable at Quartr (S). | §1.3 |
| Wires | Bars bots at PR Newswire and GlobeNewswire | PR Newswire bars training | Not stated | Not stated | PR Newswire may assign its own rights | §1.3 |
| News vendors | By contract | Bars or limits at Factiva, Bloomberg, Benzinga resellers | Bloomberg bars a database | By contract | Not found | §1.3 |
| GDELT | Open | Open, AI not addressed | Open | Open, with citation | Open | §1.3. Publisher text rights remain. |

### 1.6 Comparison and order of work

Assumption. A free primary source first, a paid source only after its terms are read.

| Priority | Source | Why | Blocked by |
|---|---|---|---|
| 1 | SEC EDGAR: 8-K, 10-K, 10-Q | Free, second-precision stamps, item numbers that label events by rule, a stated fair-access limit | Nothing in the licence. Collector needs ST-102. |
| 2 | SEC ownership forms | Structured. No LLM needed. | As above |
| 3 | Indian exchange filings and transcripts | The only primary route for India | Written terms from NSE and BSE (RB-6, OQ-011) |
| 4 | Wire releases and 8-K EX-99.1 | Earliest public text for results | Terms for PR Newswire, Business Wire, GlobeNewswire |
| 5 | Vendor transcripts and news | Coverage and speed | Licence read and a vendor chosen by admission test (ST-004) |

## 2. Phase 2: timestamp study (two clocks)

The schema has two clocks. `event_at` is when it happened. `knowable_at` is when it became public to us. A `source_document` also carries `published_at` and `retrieved_at` (ADR-0012; doc 02 PRIM-001, PRIM-002).

### 2.1 The clocks, per source

Finding unless marked. Access date 2026-12-08.

| Source | Field that gives public availability | Precision and zone | Other dates inside the document (not the public time) | St. | URL |
|---|---|---|---|---|---|
| EDGAR filing, header page | `ACCEPTANCE-DATETIME` | Second. **Eastern time.** One December filing: header `20261203183515`, API `2026-12-03T23:35:15.000Z`. | `FILED AS OF DATE` (the official filing date, may be next day); `CONFORMED PERIOD OF REPORT` (end of the period; for an 8-K, the date of the earliest event) | R | [header sample](https://www.sec.gov/Archives/edgar/data/320193/000114036126046868/0001140361-26-046868-index-headers.html) |
| EDGAR submissions API | `acceptanceDateTime` | Second. UTC (`Z`). Updated in real time, delay "under a second". | `filingDate` and `reportDate` are dates only. `items` holds 8-K item codes. Field names come from a live response; the SEC page lists none. | R | [API page](https://www.sec.gov/search-filings/edgar-application-programming-interfaces) |
| EDGAR company-facts API | `filed` | **Date only.** No time. | `end` (period end), `fy` and `fp` (describe the filing, not the fact's period) | R (one concept) | [concept sample](https://data.sec.gov/api/xbrl/companyconcept/CIK0000320193/us-gaap/AccountsPayableCurrent.json) |
| Financial Statement Data Sets (SUB table) | `accepted` ("acceptance date and time") and `filed` (date) | Second. Zone not stated. | `period` (balance sheet date). `prevrpt` is TRUE when the filing was later amended. As filed, uncorrected. Posted quarterly from 2009. Reprocessed in December 2024. | R | [documentation](https://www.sec.gov/files/financial-statement-data-sets.pdf) |
| EDGAR first appearance on sec.gov | **No stamp.** The SEC says: "There is no timestamp to indicate when filing content is first available on sec.gov". Lag is often minutes and "we don't guarantee and cannot predict this lag". | – | – | R | [FAQ](https://www.sec.gov/about/webmaster-frequently-asked-questions) |
| BSE announcement | Exchange-received time and exchange-disseminated time, with a "Time Taken" column. Exact labels not verified. A 2017 article gives the gap as 2 to 10 seconds in most cases. | Second (S) | Letter date. Event or meeting time: since BSE Notice 20230714-34 (2023-07-14) every Reg 30 PDF must state the date and time of occurrence. | S; R (notice, article) | [BSE page](https://bseindia.com/stock-share-price/purple-finance-ltd/purplefin/544191/corp-announcements); [notice](https://ca2013.com/wp-content/uploads/2023/07/BSE_Circular-14.07.2023.pdf); [article](https://www.millenniumpost.in/business/now-investors-get-updates-on-bse-listed-cos-round-the-clock-236912) |
| NSE announcement | A "Broadcast Date" on the listing. NSE's debt database shows "Broadcast Date/Time" and "EXCHANGE DISSEMINATION TIME". The equity announcement fields are unknown. | Unknown | Letter date. Occurrence time as for BSE. | S | [NSE debt page](https://streamer.nseindia.com/companies-listing/debt-centralised-database) |
| Indian XBRL copy | Its own dissemination time | Unknown | – | R | [BSE notice](https://ca2013.com/wp-content/uploads/2023/12/BSE_Circular_08.12.2023.pdf) |
| Credit rating rationale (Crisil) | A date line, no time of day | Day, India time | – | R | [sample](https://www.crisil.com/mnt/winshare/Ratings/RatingList/RatingDocs/SBICardsandPaymentServicesLimited_October%2014_%202025_RR_380769.html) |
| Wire release (PR Newswire RSS) | `pubDate` | Minute (two samples), UTC | The release's own dateline | R | [RSS](https://www.prnewswire.com/rss/news-releases-list.rss) |
| Vendor transcript | Quartr: 95% within 45 minutes of call end. Seeking Alpha: target 6 hours. | Not stated | The call date and time | R | [Quartr](https://quartr.com/docs/data-overview); [Seeking Alpha](https://about.seekingalpha.com/transcripts) |
| Vendor news | Massive: publisher's `published_utc`, to the second. Tiingo: `publishedDate` (source's claim) and `crawlDate` (ingest, UTC). | Second | – | R | [Massive](https://massive.com/docs/rest/stocks/news); [Tiingo](https://www.tiingo.com/documentation/news) |

**Finding (R).** EDGAR hours are 06:00 to 22:00 ET on weekdays. A live submission accepted at or before 17:30 ET gets that day's filing date. Most later ones get a filing date of 06:00 ET the next business day and "will not be disseminated by EDGAR until the next business day". Forms 3, 4, 5 and 144 have a 22:00 cut-off. [status page](https://www.sec.gov/page/edgar-how-do-i-determine-status-my-filing)

**Finding.** The sources disagree on which forms have the 22:00 cut-off. 17 CFR 232.13(a)(4) and the SEC's fact sheet add Schedules 13D, 13G and 14N. The status page omits them. [eCFR copy](https://www.law.cornell.edu/cfr/text/17/232.13) (R). The status page may be stale.

**Finding (R).** Three hand-picked samples. No bulk read.

| Filing | Filing date | Accepted | Period of report | Page |
|---|---|---|---|---|
| Apple 8-K, Items 2.02 and 9.01 (0000320193-24-000120) | 2024-10-31 | 2024-10-31 16:30:25 | 2024-10-31 | [index](https://www.sec.gov/Archives/edgar/data/320193/000032019324000120/0000320193-24-000120-index.htm) |
| Apple 10-K/A (0001193125-10-012091) | 2010-01-25 | 2010-01-25 16:25:58 | 2009-09-26 | [index](https://www.sec.gov/Archives/edgar/data/320193/000119312510012091/0001193125-10-012091-index.htm) |
| An 8-K with an EX-99.1 (0001193125-22-290051) | 2022-11-21 | 2022-11-21 17:14:05 | – | [index](https://www.sec.gov/Archives/edgar/data/746838/000119312522290051/0001193125-22-290051-index.html) |

None of the three was accepted after 17:30, so the next-day rule was **not seen in a sample**. The seeded leak test in §2.4 must include one.

### 2.2 The `knowable_at` rules

Assumption (proposal). For ST-102 and ST-104 to review.

**General rules, all sources.**

| Rule | Text |
|---|---|
| G1 | `published_at` is the earliest public time that the source itself stamps, in UTC. A stamp is trusted only if it comes from the source's own system, not from a copy. |
| G2 | A date with no time becomes the end of that date in the source's zone. A minute becomes the end of that minute. The rule is conservative: it can only delay `knowable_at`. |
| G3 | **Forward collection:** `knowable_at = max(published_at, retrieved_at)`. We cannot have used a document before we had it. |
| G4 | **Backfill:** `knowable_at = published_at` as G1 and G2 give it. `retrieved_at` is today and must not be used, or all history becomes knowable today. The row is marked as backfilled. |
| G5 | An amendment, a corrigendum, an addendum, a revised or re-uploaded filing, an edited transcript and an XBRL copy is **a new record** with its own `published_at`. The original is never touched (INV-010). A read at an earlier `as_of` sees the original. |
| G6 | Store UTC. Convert Eastern times with a time-zone database. The header's "EST" label and the API's `Z` suffix differ; summer (EDT) labelling is unverified. |
| G7 | `event_at` is the time the event happened where the source says so (a meeting end, an event of record). It is never used as `knowable_at`. |

**Per source.**

| Source | `published_at` (G1) | `knowable_at` for backfill (G4) | New-record triggers (G5) |
|---|---|---|---|
| EDGAR filing | `acceptanceDateTime` (UTC) | `max(acceptance time, filing date at 06:00 ET)`. This is the acceptance time for an ordinary same-day filing, and the next business day at 06:00 ET for one accepted after 17:30. | 10-K/A, other amendments, a post-acceptance correction (the draft dissemination spec has `<CORRECTION>`, `<DELETION>`, `<TIMESTAMP>` tags), a later filing that restates a figure |
| EDGAR Forms 3, 4, 5, 144 and 13D, 13G | `acceptanceDateTime` | The acceptance time (22:00 cut-off, same-day dissemination). Verify the list of forms: §2.1. | Amendments |
| EDGAR XBRL facts | The `acceptanceDateTime` of the filing named by `accn`. Never the `filed` date alone. | As the filing | One row per filing. A later filing's value is a new record. |
| Financial Statement Data Sets | `accepted` | As the filing. Convert to UTC once the zone is confirmed. | `prevrpt = TRUE` marks a superseded submission |
| BSE and NSE announcement | The exchange-**disseminated** time. Not the received time: it is earlier, and using it would leak a few seconds. | Same. If only a "broadcast date" exists, the end of that date in India time. | Corrigendum, addendum, revised results, re-upload, the XBRL copy (up to 24 hours after the PDF), a revised board-meeting date |
| Indian earnings-call transcript | The disseminated time of the filing that carries the transcript. **Never the call date.** | Same. Audio is due within 24 hours (before the next trading day, if earlier). The transcript is due within five working days. | A re-filed transcript |
| Indian pledge, insider, holder filings | The disseminated time of the exchange page | Same | An amendment |
| Credit rating rationale | The date line, as the end of that day in India time (G2). If the exchange system feed gives a time, use the later of the two. | Same | A revised rating |
| Wire release | The wire's `pubDate` (UTC), as the end of the minute | Same. If the 8-K EX-99.1 for it was accepted earlier, use the earlier. | A correction release |
| Vendor transcript | The vendor's posted or created time, if exposed. Otherwise the call end plus the vendor's longest stated lag (6 hours at Seeking Alpha). | As G4 | Raw and edited versions are separate records |
| Vendor news | The later of the publisher's time and the vendor's first-ingest time, where both are exposed (Tiingo). Otherwise the publisher's time plus a lag the owner sets. | As G4 | Every edit. A syndicated copy is a duplicate: keep the earliest. |
| SEBI orders | The upload date, end of that date, if the page gives one. The order date is `event_at`. | Same | A corrigendum |

Two points need the owner.

- **Tension with doc 05.** E-22 says `knowable_at` is "the real retrieval or publication time". Doc 05 §2.1 says a late collection records `knowable_at` as the real retrieval time. G3 and G4 read the two together: retrieval time for forward collection, publication time for backfill. The text of doc 05 §2.1 does not say the second half. See Q-23.
- **Rows on the new fields.** ST-102 lists `event_at`, `knowable_at`, class and a bias flag. A `source_document` also stores `published_at`. The raw stamp and the kind of stamp (acceptance, dissemination, publisher, date only, vendor) are not stored by ADR-0012. A reviewer of an observation needs them. Where they live is a decision for ST-102 (Q-23).

### 2.3 Amendments, late filings and corrections: how each maps

Finding for the facts. Assumption for the mapping.

| Case | Fact (R unless marked) | Mapping |
|---|---|---|
| EDGAR 10-K/A | A corrected filing is a new filing. "The original filing with the error and the filing with the correction/amendment typically both remain on EDGAR." Deletion only "in very rare and unusual circumstances". [guide](https://www.sec.gov/submit-filings/filer-support-resources/how-do-i-guides/correct-or-delete-filing) | A new `source_document` and new observations. A restated value is a new record (INV-010; doc 02 PRIM-001). |
| EDGAR removed filing | Removals on a later business day do not appear in earlier daily indexes. Full and quarterly indexes are rebuilt weekly on Saturday to reflect removals. [accessing data](https://www.sec.gov/search-filings/edgar-search-assistance/accessing-edgar-data) | Keep our raw copy and its hash. Record the removal as a later event. Never delete (INV-010). |
| EDGAR bulk files | `companyfacts.zip` and `submissions.zip` are "recompiled and republished nightly". The page does not say old copies are kept. | Assumption: each night overwrites. The project must keep its own dated copies. |
| EDGAR facts API | Rows for one period appear once per filing (original 10-K filed 2009-10-27, 10-K/A filed 2010-01-25). One concept, one company. | Take the filing, not the fact, as the unit. |
| Late US filing | Form 12b-25 (NT 10-K, NT 10-Q) extends the due date by 15 or 5 calendar days. | The notice is itself an event (`other_material` or a category for late filing). The report keeps its own time. |
| Confidential treatment | The EDGAR exhibit omits the information. The full copy goes to the SEC on paper. [CT page](https://www.sec.gov/corpfin/confidential-treatment-applications) | Nothing to read. Record that the exhibit is redacted. |
| Indian corrigendum or addendum | Seen in practice. No exchange or SEBI rule on how it is recorded was found. (S, N) | A new record linked to the original, by G5. |
| Indian revised results | Reg 33 allows revised pro-forma results within two months of a board direction. A voluntary revision under s.131 is a Part A event with a 12-hour deadline. [Reg 33](https://ca2013.com/lodr-regulation-33/) | A new record. Category `restatement_or_impairment`. |
| Indian late filing | An explanation of delay is required. Fines apply per instance (Rs 10,000 for a late Reg 29 intimation). [master circular](https://www.sebi.gov.in/sebi_data/attachdocs/jul-2023/1689087475880.pdf) | Late is recorded as late. The filing's disseminated time stands. |
| Indian clock for a deadline | Time limits: 30 minutes after a board meeting closes (3 hours if after trading hours), 12 hours for an event inside the company, 24 hours otherwise. The clock starts when an officer becomes aware through "credible and verifiable channels". [Annexure 18A](https://nsdl.com/nsdl/2026-05/03_SEBI_Circular_dated_January_30_2026.pdf) | The deadline is a rule, not a stamp. Use only the stamp. Compare the two as a data-quality check. |
| Indian XBRL twin | The XBRL copy follows the PDF by up to 24 hours. | A second record. Its `published_at` is its own. |

### 2.4 Review against ST-102 and ST-104

Assumption. Seeded cases for the ST-104 leak test (INV-010, E-33). Each is a fixture built by hand from a public page, with no licensed content kept.

| # | Fixture | A read at this `as_of` must |
|---|---|---|
| 1 | A filing accepted at 17:45 ET, filing date next business day | Exclude it until the next business day 06:00 ET |
| 2 | A Form 4 accepted at 21:30 ET | Include it after 21:30 ET the same day |
| 3 | A 10-K and its 10-K/A | Return the original before the amendment's time, both after |
| 4 | An 8-K with an EX-99.1 and a wire release a minute earlier | Use the earlier time for the release text |
| 5 | An Indian announcement with received time 10:00:00 and disseminated time 10:00:07 | Exclude it at 10:00:03 |
| 6 | An Indian transcript with call date Monday and filing Friday | Exclude it Monday to Friday |
| 7 | A PDF and its XBRL copy 20 hours later | The XBRL-derived values are excluded until their own time |
| 8 | A date-only stamp | Exclude it until the end of that date |
| 9 | A header time in EDT and one in EST | Convert to the same UTC rule |

What ST-102 must decide (Q-23): where the raw stamp and its kind live; whether a backfill marker is a column or derived from `retrieved_at - published_at`; whether `event_at` for an Indian filing is read from the exchange or transcribed from the PDF (L-1).

## 3. Phase 3: event categories (closes T-10 as a draft)

### 3.1 Design rules

Assumption (proposal). For the owner to review. A change to the schema after acceptance is a rule change (G-4).

| Rule | Reason |
|---|---|
| Categorical only. No category carries a number the LLM writes. | INV-020 |
| One document can hold several events. The output is a set of (category, cited span) pairs. | A board outcome can hold results, a dividend and a management change. |
| Every pair carries a cited span that exists in the document. Code checks it. | E-41, INV-023 |
| Each pair carries the model version, the document's `knowable_at` and a flag for a document at or before the cutoff. | E-43, INV-014 |
| Level one only in v0. A category lists what it includes. No subtype is output. | A small schema is testable. A subtype can be added later through G-4. |
| An unknown event goes to `other_material`. A non-event goes to `routine_compliance`. The model is never forced to pick a wrong category. | Forced choices poison a gold set. |
| Where the source carries a code that fixes the category, a rule labels it and no LLM call is spent. | §3.4 |

### 3.2 The categories

Examples are invented sentences, not quotations.

| Category | Definition | Example | Counter-example |
|---|---|---|---|
| `periodic_results` | The document announces or reports results for a period. | "The board approved the unaudited results for the quarter." | A notice of the date of the call. This is `scheduled_event_notice`. |
| `guidance_change` | The company states, raises, lowers or withdraws a forward statement about its own results or business. | "Management now expects full-year volumes to be lower than it said earlier." | A description of last quarter with no forward statement. This is `periodic_results`. |
| `management_change` | A director or senior officer joins, leaves or changes role. | "The finance chief resigned with effect from 31 March." | A director's pay table in a proxy. Not an event. |
| `auditor_change` | A statutory or independent auditor is appointed, resigns or is replaced. | "The company dismissed its auditor and engaged another." | An audit report with an unmodified opinion. This is `periodic_results`. |
| `restatement_or_impairment` | Earlier financial statements should not be relied on, results are revised, or an impairment is recorded. | "Previously issued statements should no longer be relied upon." | Routine depreciation in a results note. |
| `capital_action` | A dividend, a buyback, a split or bonus, or an issue of equity or debt. | "The board declared an interim dividend." | A dividend history table in an annual report. |
| `default_or_distress` | A default, an acceleration, a bankruptcy or insolvency step, or doubt about continuing as a going concern. | "The company failed to pay interest due on a bond." | A new loan. This is `capital_action`. |
| `merger_acquisition_or_disposal` | An acquisition, a disposal, a merger, a demerger or a scheme of arrangement. | "The company completed the purchase of a subsidiary." | A plant closure. This is `restructuring_or_closure`. |
| `restructuring_or_closure` | A plant closure, a layoff programme, an exit from a business. | "The company will close two plants and cut staff." | A one-off maintenance shutdown. This is `incident_or_disruption`. |
| `contract_or_award` | Entry into or end of a material agreement, or a major customer award. | "The company signed a five-year supply agreement." | A routine purchase order not material to the company. `routine_compliance`. |
| `related_party_transaction` | A transaction with a promoter, director, subsidiary or other related party. | "The company approved a loan to a group company." | A transaction between unrelated parties. |
| `regulatory_action` | A regulator opens an inquiry, issues an order, or imposes a penalty. | "The regulator fined the company for a disclosure lapse." | A court case between private parties. This is `litigation`. |
| `litigation` | A lawsuit, an arbitration, a judgment or a settlement. | "A court dismissed the claim against the company." | A regulator's order. This is `regulatory_action`. |
| `credit_rating_action` | A rating agency assigns, upgrades, downgrades or withdraws a rating, or changes an outlook. | "The agency revised the rating of the bonds to a lower grade." | A company's statement about its own credit quality. |
| `pledge_or_encumbrance` | A holder pledges, invokes or releases shares. | "Promoters pledged additional shares with a lender." | A sale of shares. This is `holder_or_insider_transaction`. |
| `holder_or_insider_transaction` | An insider or substantial holder buys or sells, or crosses a threshold. | "A director sold shares on the open market." | A pledge. This is `pledge_or_encumbrance`. |
| `listing_or_control_change` | A delisting notice, a trading suspension, a change in control, a change to the charter, or a shareholder vote outcome. | "The exchange notified the company of non-compliance with a listing rule." | A routine annual meeting notice. `scheduled_event_notice`. |
| `incident_or_disruption` | A cyber incident, a fire, a natural event, a strike or an operational stoppage. | "A fire halted production at one facility." | A planned closure. `restructuring_or_closure`. |
| `product_or_approval_event` | A product approval, a refusal, a trial result, a recall or an inspection outcome. | "The regulator approved the company's drug." | A product launch with no regulatory step. `other_material`. |
| `scheduled_event_notice` | A notice of a future call, meeting, vote or presentation. | "The company will hold its results call on 14 May." | The call itself. `periodic_results` or `guidance_change`. |
| `routine_compliance` | A routine certificate, a newspaper-publication notice, a statutory form with no new fact. | "A certificate under the depositories regulations for the quarter." | A late filing notice. A late filing is `other_material` unless another category fits. |
| `other_material` | An event the company calls material that no category above fits. | – | Anything that fits another category. |

Tone and materiality are two further fields, both categorical.

| Field | Values | Rule |
|---|---|---|
| `tone` | `positive`, `negative`, `neutral`, `mixed` | A judgement of the document's effect on the holder of the share, as the document states it. Defined with examples per category in the labelling guide. |
| `materiality` | `routine`, `notable`, `major` | An ordinal label. Anchored in guidance, not a number. For India the schedule's deemed-material list is an anchor. |

### 3.3 Draft schema

Assumption. One record per (document, event). Code validates it. A value outside a list is refused (E-41).

```json
{
  "document_hash": "sha256:...",
  "events": [
    {
      "category": "one of the 22 values",
      "tone": "positive | negative | neutral | mixed",
      "materiality": "routine | notable | major",
      "span": { "start": 0, "end": 0 }
    }
  ],
  "model_version": "pinned model id",
  "prompt_version": "id",
  "document_knowable_at": "UTC timestamp, copied by code",
  "at_or_before_cutoff": false
}
```

The span is an offset into the stored document. Code checks that it exists. The LLM writes no number except the span offsets, which code re-derives and verifies from the quoted text.

### 3.4 Where each category comes from, and the rule-based baseline

Finding for the item and form facts (R, [Form 8-K](https://www.sec.gov/files/form8-k.pdf)). Assumption for the mapping. Indian paragraph numbers of Schedule III are not given: the SEBI text of Parts B to D was not read (N). Paragraph names come from secondary pages.

| Category | United States: code on the document | India: where it appears | Labelled by rule? |
|---|---|---|---|
| `periodic_results` | 10-K, 10-Q, 8-K Item 2.02 | Reg 33 results; the board outcome; integrated filing | Yes, by form type, Item and exchange category |
| `guidance_change` | 8-K Items 2.02, 7.01; transcripts | Presentations; transcripts | No |
| `management_change` | 8-K Item 5.02 | Part A: change in directors and key managerial persons | Yes for the form. The kind of change is a judgement. |
| `auditor_change` | 8-K Item 4.01 | Part A: resignation of the statutory auditor | Yes |
| `restatement_or_impairment` | 8-K Items 4.02, 2.06 | Part A: voluntary revision of financial statements | Yes |
| `capital_action` | 8-K Items 3.02, 2.03, 8.01 | Part A and B: dividends, buyback, fund raising | Partly |
| `default_or_distress` | 8-K Items 1.03, 2.04 | Part A: default, insolvency | Yes |
| `merger_acquisition_or_disposal` | 8-K Item 2.01 | Part A: acquisition, scheme of arrangement | Yes |
| `restructuring_or_closure` | 8-K Item 2.05 | Part A: closure, disruption | Partly |
| `contract_or_award` | 8-K Items 1.01, 1.02 | Part A: agreements; Part B: orders received | Partly |
| `related_party_transaction` | Proxy and 10-K disclosures. No 8-K item. | Reg 23 filings | No |
| `regulatory_action` | 8-K Item 8.01 | Part A: action by a regulator | No |
| `litigation` | 8-K Item 8.01; 10-K legal proceedings | Part A: litigation (72 hours from receipt) | No |
| `credit_rating_action` | Rare in US filings | Part A item 3: rating, 24 hours | Yes for India |
| `pledge_or_encumbrance` | Proxy and 10-K text | SAST Reg 31; shareholding pattern field | Yes for India |
| `holder_or_insider_transaction` | Forms 3, 4, 5, 13D, 13G, 13F | SAST Reg 29; PIT Reg 7 | Yes (structured) |
| `listing_or_control_change` | 8-K Items 3.01, 3.03, 5.01, 5.03, 5.07 | Delisting; voting results | Yes |
| `incident_or_disruption` | 8-K Item 1.05 (due four business days after the company *determines* the incident is material) | Part A: disruption of operations | Partly |
| `product_or_approval_event` | 8-K Items 7.01, 8.01 | Announcements | No |
| `scheduled_event_notice` | 8-K Items 7.01, 5.08 | Reg 29 prior intimation (two working days) | Partly |
| `routine_compliance` | – | Many routine certificates | Partly |
| `other_material` | 8-K Item 8.01 | Part D | No |

**Consequence (Assumption).** The baseline that an L-2 judgement must beat (SC-8) is not a strawman. For 8-Ks the Item number labels many events. For Indian filings the exchange's own category labels do so. A keyword or bag-of-words classifier is the baseline for the rest. An LLM earns its place only where the rule is silent: 8-K Items 7.01 and 8.01, transcripts, news and Indian filings in general categories. Their volume is not known.

### 3.5 Candidates left out of v0

A qualified or modified audit opinion; a late filing as its own category; a change in fiscal year; an analyst or index event. Add one only when the gold set shows the existing categories mislabel it.

## 4. Phase 4: gold sets and evaluation design

### 4.1 What the rules require

| Source | Rule |
|---|---|
| SC-8 | At least 200† human-labelled items per task, per model version. Not beating a rule-based baseline switches the task off. † is a proposal (Q-05). |
| INV-014 | A judgement is scored only on documents after the model's cutoff. |
| E-45, INV-012 | A valid output is never re-rolled. |
| E-47 | A model version with no recorded cutoff cannot be called. |
| RB-6 | No training on data whose licence is not recorded as permitting it. |

### 4.2 Plan per task

Assumption (proposal). ST-111 starts from this.

| | L-1 transcribe facts | L-2 judge | L-3 match names |
|---|---|---|---|
| Item | A (document, field) pair | A (document, category) decision, with its span | A (mention, issuer) pair, with negatives |
| Frame | Stratified by market (India, US), source type, format (HTML, digital PDF, scanned PDF) and field type (number, date, name) | Documents with `knowable_at` after the cutoff used (§4.4). Stratified by market, source type and category. Rare categories oversampled. | Stratified by difficulty: exact name, alias, ambiguous (reused or merged names), no match |
| Size | At least 200 pairs | At least 200 decisions. Per-class counts in §4.3. | At least 200 pairs, with at least a quarter negatives |
| Labellers | Two humans label all. A third adjudicates. | As L-1 | One labels all. A second labels a random 20% and every ambiguous and negative item. |
| Agreement | Exact match after fixed normalisation | Krippendorff's α of at least 0.800 to accept. 0.667 to 0.800: fix the guide and relabel. Below 0.667: reject. | Cohen's κ on the double-labelled part, same thresholds |
| Disagreement | A third senior person who labelled none of it chooses between the two labels. Report agreement before adjudication. | As L-1 | As L-1 |
| Who may label | Humans only. The model under test, or its family, never labels or adjudicates. | As L-1 | As L-1 |
| Baseline | United States: XBRL tags, 8-K cover and item data, regular expressions. India: XBRL results where filed, regular expressions. | Form type, Item or exchange category (§3.4), then a bag-of-words classifier | Exact and alias dictionary match, then fuzzy match |
| Metric | Primary: exact match of the copied value with the gold span. Separately, a code check that the span is a verbatim substring of the source. Token overlap is a diagnostic. | Macro accuracy, and per-class precision and recall | Accuracy, abstention rate and false-match rate. A wrong match is the costly error. |
| Test of a win | Paired exact McNemar test on the same items | As L-1 | As L-1 |
| Gate | Win over baseline with p < 0.05, and a lower interval bound above a floor the owner sets (Q-26) | As L-1, at the macro level. Per-class results are descriptive. | As L-1, and a false-match rate below a ceiling the owner sets |

Further rules:

- **A gold item stores its labeller and date** (ST-111). A label is made on the original document. The LLM under test sees the masked one.
- **Masking is a check, not a control.** Measure how often an LLM re-identifies a masked company from its text, as a rate (§4.5).
- **Items from one issuer or one week are not independent.** Compute intervals by cluster, or by a bootstrap that resamples the cluster.
- **Pre-cutoff documents** may be used by people to write the guide and train the rule baseline. They may not score the LLM in L-2. Transcribed facts and name matches (L-1, L-3) may be backfilled (ADR-0006 §4).
- **Mixing human and model labels.** Angelopoulos et al. (arXiv 2301.09633, "prediction-powered inference") show valid intervals from a small human set plus model labels. It is an option for a later stage, after the human set exists. (R)

### 4.3 The arithmetic

Assumption (our computation; checked twice). Wilson 95% interval, z = 1.96. Brown, Cai and DasGupta (*Statistical Science* 16(2), 2001) recommend it for small n (S).

**One accuracy at n = 200.**

| Observed accuracy | Wilson 95% interval | Width |
|---|---|---|
| 0.80 | 0.739 to 0.850 | 0.110 |
| 0.90 | 0.851 to 0.934 | 0.084 |
| 0.95 | 0.910 to 0.973 | 0.062 |

**One accuracy, per-class sizes.**

| Items in the class | At 0.80 | At 0.90 |
|---|---|---|
| 20 | 0.584 to 0.919 | 0.699 to 0.972 |
| 30 | 0.627 to 0.905 | 0.744 to 0.965 |
| 50 | 0.670 to 0.888 | 0.786 to 0.957 |
| 100 | 0.711 to 0.867 | 0.826 to 0.945 |

**A paired win over a baseline at n = 200.** Exact two-sided binomial. *b*: items only the LLM got right. *c*: items only the baseline got right.

| b / c | Gap in accuracy | p |
|---|---|---|
| 40 / 20 | +10.0 points | 0.0135 |
| 28 / 12 | +8.0 points | 0.0166 |
| 30 / 15 | +7.5 points | 0.0357 |
| 20 / 10 | +5.0 points | 0.0987 |
| 25 / 15 | +5.0 points | 0.154 |

**What follows.**

- Dietterich (*Neural Computation* 10(7), 1998) found McNemar's test the only one with acceptable Type I error when each algorithm is run once (R). [PDF](https://web.engr.oregonstate.edu/~tgd/publications/dietterich-approximate-statistical-tests-nc1998.pdf)
- A gap of 7 to 8 points with about 40 disagreements is the smallest win that clears p < 0.05 at n = 200. A 5-point gap does not.
- Beleites et al. (2013): "75 - 100 samples will usually be needed to test a good but not perfect classifier", and showing one classifier is better than another may need hundreds. The figure is an overall count, not per class. [arXiv 1211.1323](https://arxiv.org/abs/1211.1323) (R)
- With 22 categories, 200 decisions give about nine per class if spread evenly. Per-class intervals are then wider than 0.30. So L-2 gates on the macro result and reads classes as descriptive until each reaches 30 to 50 (Assumption). Marchant and Rubinstein (KDD 2021) find targeted sampling reduces error by large factors under extreme imbalance. [arXiv 2006.06963](https://arxiv.org/abs/2006.06963) (R abstract)
- **Double-labelled subset.** Krippendorff's rule: enough codings that the rarest code yields five chance agreements. Four equal codes need 139 codings at α ≥ 0.800 and 81 at 0.667. Proposal: double-label all 200, or at least 140 random items plus every rare-class item. [ATLAS.ti summary](https://doc.atlasti.com/ManualWin.v9/ICA/ICASampleSizeAndDecisionRules.html) (R)
- **Agreement thresholds.** Krippendorff: α ≥ 0.800 reliable, 0.667 to 0.800 tentative. Artstein and Poesio (2008): κ and α are nearly equal for categorical labels, and "if a threshold needs to be set, 0.8 is a good value". [paper](https://aclanthology.org/J08-4004.pdf) (R)
- **An LLM as labeller is a risk.** Pangakis et al. (arXiv 2306.00176): results are "highly contingent on both the dataset and the type of annotation task". Baumann et al. (arXiv 2509.08825): across 13 million labels from 18 LLMs, about 31% of hypotheses led to wrong conclusions for state-of-the-art models. Panickssery et al. (arXiv 2404.13076): evaluators favour their own outputs. (R)

### 4.4 The cutoff split and the answer to OQ-007

**Finding (R).** Stated cutoffs, from each provider's own page.

| Model | Training-data cutoff | Reliable-knowledge cutoff | URL |
|---|---|---|---|
| Claude Fable 5.2, Opus 5.5, Sonnet 5.5, Haiku 5.5 | Jun 2026 | Jun 2026 | [Anthropic models](https://platform.claude.com/docs/en/about-claude/models/overview) |
| Claude Opus 5 | May 2026 | May 2026 | [Opus 5](https://platform.claude.com/docs/en/models/opus-5/overview) |
| Claude Fable 5.1 | Jun 2026 | Jun 2026 | [Fable 5.1](https://platform.claude.com/docs/en/models/fable-5-1/overview) |
| Claude Sonnet 5 | Jan 2026 | Jan 2026 | [Sonnet 5](https://platform.claude.com/docs/en/models/sonnet-5/overview) |
| OpenAI GPT-6.2 Astra (flagship) | May 18, 2026 (day) | Not given | [OpenAI models](https://developers.openai.com/api/docs/models) |
| Google Gemini 4 Carbon and Argon | March 2026, "in some domains the model's knowledge may be less up to date" | Not given | [Carbon card](https://deepmind.google/models/model-cards/gemini-4-carbon/) |

- Only Anthropic separates the two kinds of cutoff, and only in its API pages. Its dates are to the month. For older models the two differ by 2 to 6 months (Opus 4 and Sonnet 4: reliable Jan 2025, training Mar 2025). [Transparency Hub](https://www.anthropic.com/transparency) (R)
- This closes a gap in F-022, which said no cutoff was stated in the reference checked. A change to doc 01 goes through an ADR (E-91). It is proposed here, not made.

**Assumption (arithmetic).** With the proposed margin of one quarter after the end of the stated month, today (2026-12-08):

| Model | Cutoff used | Documents eligible for L-2 scoring | Time eligible |
|---|---|---|---|
| Claude 5.5 family | 30 Sep 2026 | Knowable from 1 Oct 2026 | About ten weeks |
| Claude Sonnet 5 | 30 Apr 2026 | Knowable from 1 May 2026 | About seven months |

A label is knowable only after its horizon has matured (INV-014). A one-month label on a document of November matures in December. So a newest-model L-2 evaluation has almost no matured data today. This bears on ADR-0005 and on A-011 (Q-27).

**Proposal for OQ-007: "How do we establish a model's training cutoff when the stated date is vague?"** Assumption. Option A is the rule of record. Option B is a one-way check.

| Option | How | Pros | Cons | Cost |
|---|---|---|---|---|
| A. Stated date, plus a margin | `cutoff_used` = the later of the provider's two dates, taken at the end of the month, plus a fixed margin | Deterministic, auditable, free, easy to log per model version | The stated date can be wrong. The margin is arbitrary. | Near zero |
| B. Dated-event recall probe | A monthly calendar of verifiable events for India and the US. Date-only forced-choice questions. Control for chance. Take the last month with above-chance accuracy. | Measures behaviour, not a claim. Re-runnable per version. | Absence of recall is not absence of knowledge. Sensitive to serving settings. The calendar is the work. | Low. About 5,000 short calls. Needs ADR-0005. |
| C. A chronologically trained model | ChronoBERT or ChronoGPT: yearly checkpoints to Dec 2024 | Leakage-free by construction, subject to date errors | Weaker language skill. Cannot do L-1 to L-3 at frontier quality. Licence not checked. | Low to run, high to retrain |

**Recommendation (Assumption).** Use A, with B as a one-way check:

- `cutoff_used = max(stated cutoff at end of month, last probe month above chance) + margin`.
- A probe can only move the date later, because a failed probe cannot prove ignorance.
- Start with a margin of one quarter. No source read sets a standard margin. It is the owner's to set (Q-25).
- Record the date, the probe results and the pinned model ID in the model registry (E-47).
- Keep C as an optional leakage-free baseline for L-2.
- The eligibility test uses `knowable_at` from §2, not the document's printed date.

### 4.5 What the research says

Finding. Every row was read at the abstract or the full page. All but two are arXiv preprints, not peer-reviewed.

| Work | What it shows | Meaning for the rule | URL |
|---|---|---|---|
| Cheng et al., *Dated Data*, 2024 | Effective cutoffs differ from reported ones by source and topic. In the examples read, mostly earlier than reported. | A stated date plus a margin is conservative. | [arXiv 2403.12958](https://arxiv.org/abs/2403.12958) |
| Shi et al., Min-K% Prob, ICLR 2024 | A membership test needing token probabilities. Whether our provider returns them is not confirmed. | Option B does not rely on it. | [arXiv 2310.16789](https://arxiv.org/abs/2310.16789) |
| Glasserman and Lin, 2023 | Anonymised headlines did better in sample, so a "distraction effect" outweighs look-ahead. Out of sample, look-ahead is not a concern. | Masking helps; it is not a control. | [arXiv 2309.17322](https://arxiv.org/abs/2309.17322) |
| Lopez-Lira, Tang and Zhu, 2025 | Models recall exact values before the cutoff. Instructions to respect dates fail. Masking fails because models reconstruct the entity. After the cutoff, no such recall. | Test only after the cutoff. Measure re-identification. | [arXiv 2504.14765](https://arxiv.org/abs/2504.14765) |
| Gao, Jiang and Yan, 2026 | In sample, a recall measure amplifies the signal. In 2024, after the cutoff, the amplification disappears (t = 1.06). | The effect is gone after the cutoff. | [arXiv 2512.23847](https://arxiv.org/abs/2512.23847) |
| Qian et al., Nov 2026 | Self-reports understate knowledge. A declared date removes claims but not accuracy. Knowledge claims persist up to seven quarters past the measured boundary. | A stated cutoff or an instruction cannot certify an evaluation inside the window. | [arXiv 2611.06808](https://arxiv.org/abs/2611.06808) |
| Jia, HindsightBench, 2026 | Across 15 models, behavioural cutoffs vary by 22 months across vendors and can precede the vendor's date by up to 8 months. | Test each model. | [arXiv 2607.18867](https://arxiv.org/abs/2607.18867) |
| He, Lv, Manela and Wu, 2025 | Chronologically consistent models. The authors call look-ahead bias "modest". | Supports option C as a baseline. | [arXiv 2502.21206](https://arxiv.org/abs/2502.21206) |
| Sarkar and Vafa, 2024 | Direct tests show look-ahead bias in earnings-call and election tasks. Prompting fixes are limited. Only the workshop abstract was read. | As above | [ICML 2025](https://icml.cc/virtual/2025/48685) |

Month precision means the cutoff could fall on any day of the month. Treat it as the month's end. No source read shows a frontier model knowing events after its stated month. That is a gap, not proof.

### 4.6 Does an LLM judgement add value? (A-003, A-011)

Both are untested. This is the design, not a result. No LLM call was spent here.

| Assumption | Test | Earliest it can run |
|---|---|---|
| A-003: LLMs extract facts more accurately than rule-based parsers | The L-1 gold set of §4.2, paired test against the baseline | When ST-111 and ST-112 exist, on pre- or post-cutoff documents (facts may be backfilled) |
| A-011: judgements add value beyond prices and fundamentals | Two registered models, with and without the L-2 features, on documents after `cutoff_used`, with labels matured. Walk-forward only. Every run a registered trial (INV-012). | After enough matured post-cutoff history. Independent periods are few (ADR-0006 §3). With the Claude 5.5 cutoff, months. |

Evidence read (Finding; preprints; none on 8-Ks or Indian filings; none tests a categorical judgement net of costs).

| Study | Shows | Caveat | URL |
|---|---|---|---|
| Lehner and Lopez-Lira, 2026 | A frozen-model outlook score is associated with analyst revisions and one-month returns after controls (t = 6.02). | Six distinct cutoffs, 12 clusters. Firm names not masked. | [arXiv 2604.21433](https://arxiv.org/abs/2604.21433) |
| Lv, 2025 | Embeddings of 1.2 million analyst reports earn returns beyond analysts' numbers and known factors. | Embeddings, not judgements. Tested after four LLMs' cutoffs. | [arXiv 2502.20489](https://arxiv.org/abs/2502.20489) |
| Lopez-Lira and Tang | Headline scores predict later drift, mostly small stocks and negative news. | The abstract shows no test against prices and fundamentals. | [arXiv 2304.07619](https://arxiv.org/abs/2304.07619) |
| Gao, Jiang and Yan, 2026 | The model's signal alone stays significant after the cutoff. | One open model | [arXiv 2512.23847](https://arxiv.org/abs/2512.23847) |
| Wang, 2026 | Five LLM systems on a look-ahead-free set did not beat simple baselines. Direction accuracy 59.2% before the cutoff, 53.3% after. | Abstract only | [arXiv 2611.22177](https://arxiv.org/abs/2611.22177) |

The results disagree. That is why A-011 stays an assumption and the early models lean on price and fundamentals (ADR-0006 Consequences). Kim, Muhn and Nikolaev (arXiv 2407.17866) was not used: it is withdrawn.

### 4.7 External datasets

Finding (R) for each page's own licence statement. We may train only on data whose licence is recorded as permitting it (RB-6). None below settles that. Use only as an outside check of a label guide, and record each licence under ST-003 first.

| Dataset | What it holds | Licence as stated | URL |
|---|---|---|---|
| EDGAR-CORPUS | 10-K filings 1993 to 2020, 15 item sections, unlabelled | Card: "apache-2.0". "EDGAR data is publicly available." | [card](https://huggingface.co/datasets/eloukas/edgar-corpus) |
| FiNER-139 | About 1.1 million sentences from 10-K and 10-Q, 139 XBRL tags | Card: "cc-by-sa-4.0". The licensing text says only that EDGAR access is free. | [card](https://huggingface.co/datasets/nlpaueb/finer-139) |
| FinQA | 8,281 question-and-program pairs over S&P 500 earnings reports | Repository: MIT. Whether it covers the data is not stated. | [repository](https://github.com/czyssrs/FinQA) |
| FiQA 2018 | Opinion mining and question answering | Official page: Task 2 "available only for non-commercial use". Mirrors say "unknown" or "research purposes". | [page](https://sites.google.com/view/fiqa/home) |
| Financial PhraseBank | 4,840 sentences labelled by tone | CC BY-NC-SA 3.0. Commercial use needs a separate licence. | [card](https://huggingface.co/datasets/takala/financial_phrasebank) |
| 8-K event tags (Jul 2026) | 292,984 filings, 119-type taxonomy, labels made by an LLM pipeline | Not stated. A vendor product. | [arXiv 2607.08346](https://arxiv.org/abs/2607.08346) |
| IN-FINews (Zenodo) | 3,348 Indian stock-market articles, Feb to Aug 2025 | CC BY 4.0 | [record](https://zenodo.org/records/16991843) |
| BASIR (India, Union Budget excerpts) | Annotated sector narratives | CC BY-NC-SA 4.0 | [arXiv 2504.13189](https://arxiv.org/abs/2504.13189) |
| Indian exchange announcements | No public labelled set found | – | – |

The 8-K tag taxonomy (119 types, three tiers) is a useful outside check on the 22 categories here. Its labels are made by an LLM, so it is not a gold set.

## 5. What this changes elsewhere

None of these edits is made by this note. Each waits for its owner and its tier ([doc 08](08-delivery-loop.md) §5).

| Where | Proposed change | Tier |
|---|---|---|
| ADR-0006 | Add a pointer to this note and the licence column of §1.5. The decision text stays. Accepting it is the owner's. | High |
| ST-003 | Take §1.5 as its input. A written question to NSE and BSE on training, derived data, transfer and the stamps of §2.1 (Q-28). | High |
| ST-102 | Review §2.2: the backfill rule, where the raw stamp lives, the new-record triggers (Q-23). | Medium |
| ST-104 | Add the nine fixtures of §2.4. | High |
| ST-108 | Split by market. Hold the India half until the exchange terms are read. | Medium |
| ST-111 | Start from §4.2. Replace the single 200† with the gates of Q-26. | Medium |
| ST-113 | Use §3 as the fixed list. T-10 is updated in [open questions](open-questions.md). | Medium |
| Doc 01 (F-022, OQ-007) | Record the stated cutoffs and the OQ-007 answer, through an ADR (E-91) | High |
| New stories to draft first in the storyboard (E-82) | (1) a cutoff probe calendar and harness; (2) a schema file and validator for §3.3; (3) a timestamp check of NSE and BSE pages once terms are read | – |

## 6. What was not done

- No collector, no model call, no vendor sign-up, no bulk download, no training.
- No page of NSE or BSE was read.
- No ADR was edited. No doc 01 or doc 02 text was changed.

## 7. Open questions and gaps

New owner decisions are Q-23 to Q-28 in [open questions](open-questions.md). The unread sources are U-25.

| ID | Question | Where |
|---|---|---|
| Q-23 | Accept or amend the `knowable_at` rules of §2.2, and settle the wording of doc 05 §2.1 against them. Say where the raw stamp lives. | §2.2 |
| Q-24 | Accept or amend the 22 event categories, `tone` and `materiality` of §3. After acceptance a change is a rule change (G-4). | §3 |
| Q-25 | Set the cutoff procedure and the margin (proposed: a quarter), as the answer to OQ-007. | §4.4 |
| Q-26 | Set the gold-set gates: the accuracy floor, the false-match ceiling, the per-class minimum, and α. Extends Q-05. | §4.2 |
| Q-27 | Choose the model for L-2 with the eligible window of §4.4 in view. Input to ADR-0005. | §4.4 |
| Q-28 | Ask NSE and BSE, in writing, about training, derived data, transfer, and the exact announcement stamps. Extends OQ-011. | §1.5 |

Gaps and conflicts in the findings (each also marked in its table):

| Gap | Effect |
|---|---|
| No NSE or BSE page read. Field names, archive depth and volume are unknown. | The India rules of §2.2 are Assumptions on search summaries and mirrors. |
| The next-day rule for EDGAR filings after 17:30 ET was not seen in a sample. | Fixture 1 of §2.4 |
| The 22:00 cut-off list differs between the SEC status page and 17 CFR 232.13. | §2.1 |
| EDGAR header says "EST" and the API says `Z`. EDT labelling not verified. | G6 |
| API field names come from live responses for one company. The SEC page lists none. | Re-check at build |
| Reg 30 deadlines come from a SEBI annexure and law-firm notes. The Industry Standards Note was not read. | §2.3 |
| The Reg 30 transcript text has two versions on a mirror (video in 48 hours, or audio and video in 24). | §2.2 |
| Schedule III Parts B to D were not confirmed. | §3.4 |
| Reg 30(11): a mirror said top 250 from April 2024. SEBI's master circular says top 100 from 1 Jun 2024 and top 250 from 1 Dec 2024. SEBI's is used. | Not used in this note beyond the date |
| Vendor terms for Quartr, Business Wire, FMP and several PDFs could not be read. | §1.3 |
| Transfer terms checked only for AlphaSense, Quartr (summary) and Marketaux. | §1.5 |
| FiQA terms conflict between its official page and mirrors. | §4.7 |
| Most 2026 look-ahead and value studies are single arXiv preprints. | §4.5, §4.6 |
| No source sets a standard cutoff margin. The probe design is untested. | §4.4 |
| Announcement volume for India and an official count of US filings by form were not found. | §1, for ST-005 |
