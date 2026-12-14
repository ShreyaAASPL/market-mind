# ADR-0023 · One interface for model calls, with two backends: OpenRouter and self-hosted

Status: **Proposed** · Date: 2026-12-13. The owner asked for an abstract interface in the recommender that can switch between inference through OpenRouter and "LangGraph based own inference", the interface only (prompt #143). The owner then asked for it to be written, with this doc entry, an epic and a sprint (prompt #144). The interface of D1 to D6 is in force by that instruction. The owner then asked for a stub of each backend, OpenRouter and LangGraph kept apart, for demonstration, laid out so that it explains itself (prompt #155): D7, in force by that instruction. Then the owner asked for both backends to be built, chose to add LangGraph, and chose an OpenAI-compatible API for the self-hosted server (prompt #156): D8, in force by that instruction. It replaces D6's "no backend is built". Then the owner asked for the code in `/recommender` at the repository root, with an OpenRouter folder and a LangGraph folder (prompts #158 and #159): [ADR-0024](0024-the-recommender-at-the-repository-root.md) amends D3's name `self_hosted`, which becomes `langgraph`, and moves the layout of D7 and D8 to `recommender/`. Nothing else is in force until the owner accepts this ADR (Q-43). It works inside ADR-0008, ADR-0005 D1 and ADR-0022 D3 and D9, and changes none of them.

## Context

- ADR-0005 D1 (Proposed): all LLM calls go through one internal interface, so swapping providers changes one module.
- ADR-0022 D9 (Proposed): every call goes to OpenRouter, pinned to one provider. Its option (g), open weights on our own hosts, was not chosen. A Model Version (PRIM-009) names the maker's model, so moving a step to another route changes one module.
- ADR-0008 D1 and D3 (Accepted) and ADR-0022 D1: a step is one call, with a fixed prompt, a fixed schema and no tools. No model keeps memory between calls or chooses what runs next (E-40). A valid output is never re-rolled (E-45).
- ADR-0022 D3 and `call-envelope.v1` in `recommender/schemas/read/`: code writes the envelope of a call; the model writes only the payload.
- **Finding** ([LangGraph overview](https://docs.langchain.com/oss/python/langgraph/overview), accessed 2026-12-13): "LangGraph is a low-level orchestration framework and runtime for long-running, stateful agents." It offers "Persistence: Checkpoint state and resume after failures or pauses" and "Memory: Short-term thread state and longer-term memory across sessions". The page does not say that LangGraph serves model weights. Its examples take models from integrations.
- **Assumption:** "own inference" means open-weights models served on our own hosts. That needs a model server, which LangGraph is not, and hosting (ADR-0007).
- Doc 09: cross a boundary only through a declared interface (E-08). Code that crosses a boundary sits in one named module, marked with the boundary's ID (E-112). A model call crosses TB-2.
- No story covered the interface, and stage 4 is not enabled (state.md §2.1). The owner asked for a backlog item, an epic and a sprint to carry it (prompt #144): BL-117, EP-11 and SP-04.

## Options considered

| Option | For | Against |
|---|---|---|
| (a) **One interface in the generation package, two backends named, neither built** | Fixes the seam before either backend exists. Steps depend on the interface, not on a vendor. No dependency, network call or key. | Built before ADR-0005 and ADR-0022 are accepted. The second backend is named before its server is chosen. |
| (b) Wait until ADR-0005 and ADR-0022 are accepted | Meets the `dl-code` preconditions | The owner asked for it now |
| (c) LangGraph as the orchestrator of the crew, with loops, tools or memory | The library is built for it (Finding) | Breaks ADR-0008 D1 and D3 and ADR-0022 D1. It needs an ADR that supersedes ADR-0008, as ADR-0022 option (c) said. |
| (d) LangGraph as the second backend, round one call | The owner named it | Inside ADR-0008 it can only run a graph of one step. That adds a dependency and nothing else, and a model server is still needed. |
| (e) **Stubs: one folder per backend beside the interface, with LangGraph as one module inside `self_hosted`** (prompt #155) | Each folder holds one backend's parts, named for what they do. The switch can be shown working. No dependency, network call or key. | Stubs are placeholders. Every call fails until its backend is built. |
| (f) Stubs with a folder or backend named `langgraph` | The owner's word | LangGraph does not serve weights (Finding), and `Backend` has exactly two values (ST-117) |
| (g) Turn `inference.py` into an `inference/` package that holds the backends | One folder for everything to do with model calls | ST-117's acceptance tests read `inference.py` by its path, and the coding session does not edit them (E-60) |
| (h) **Build both backends, with LangGraph, the self-hosted client on the OpenAI-compatible API, and HTTP from the standard library** (prompt #156) | The owner's three choices. Any server that speaks that API can serve the weights. No HTTP library is added. | LangGraph adds a dependency for a graph of one node (Finding). A live call still needs a spend cap. |
| (i) Build OpenRouter only | One backend at a time | The owner chose both |
| (j) A plain wrapper in place of LangGraph | No new dependency | The owner chose LangGraph |

## Decision

| ID | Decision | Whose |
|---|---|---|
| D1 | **One interface.** The module `mm_generation.recommender.inference` declares `InferenceGateway`, a `typing.Protocol`. Every LLM step calls a model only through it (ADR-0005 D1; E-08). The module carries `# TB-2` (E-112). It sits in the generation package, because LLM steps generate (ADR-0002; E-01). *Amended by ADR-0024: the module is now `recommender.inference`, in `recommender/` at the repository root, still generation code under INV-024.* | The interface: the owner's, prompt #143. Its place: a session's proposal. |
| D2 | **One call per invocation.** `call(request)` sends one request and returns one result. The request holds the step, the role, a fixed prompt version and its text, one input packet, the IDs of the input and output schemas, the strict output schema itself and one pinned Model Version. It has no field for tools, plugins, message history, sampling, retries or a key. The gateway never retries, never re-rolls and keeps nothing between calls. The step owns retries: at most two, and only for a transport error or a schema-invalid output (E-40, E-45). | A session's proposal |
| D3 | **Two backends.** `openrouter`, as ADR-0022 D9 describes it. `self_hosted`, for open weights on our own hosts (ADR-0022 option (g)). Neither is named after LangGraph, which orchestrates and does not serve weights (Finding). *Amended by ADR-0024 D3: `self_hosted` is renamed `langgraph`, the owner's name (prompts #143, #155, #158); the limit on LangGraph below stands.* The server behind `self_hosted` is not chosen (Q-43). LangGraph may be proposed for it only as a wrapper round one call (E-80). Anything more needs an ADR that supersedes ADR-0008. | Two backends: the owner's, prompt #143. Their names and LangGraph's limit: a session's proposal. |
| D4 | **The Model Version is the switch.** Each Model Version (PRIM-009) names its backend beside its endpoint and `cutoff_used`. A step moves to the other backend only by a new Model Version, which is a new registered trial on that step's gold set (INV-012, SC-8). No environment variable swaps the backend under a running step (E-07). A gateway refuses a request whose Model Version names another backend, before any call. | A session's proposal |
| D5 | **What comes back.** The result holds the raw output exactly as returned, who served it (provider and endpoint), tokens, the cost as an exact decimal (E-23) and the start and finish times. The gateway reads who served it from the backend's answer, never from the request. The step then checks the output against its schema and who served it against the pin. It refuses a mismatch and still logs the raw output in the call envelope (ADR-0022 D3 and D9; E-09, E-46; INV-025). | A session's proposal |
| D6 | **The interface only.** No backend is built. No dependency, network call, key or environment variable is added. Each backend is a later story, once ADR-0005 and ADR-0022 are accepted, its tool is chosen (E-80) and a spend cap is set (ADR-0022 D12). | The owner's, prompts #143 and #144 |
| D7 | **A stub for each backend, for demonstration** (option (e)). The package `mm_generation.recommender.backends` sits beside `inference.py` (*amended by ADR-0024 D2: the backends are now `recommender/openrouter/` and `recommender/langgraph/`, and `gateway_for` is in `recommender/switch.py`*). It has one sub-package per `Backend` value, `openrouter` and `self_hosted`, and `gateway_for(pin)`, which returns the gateway for the backend that a Model Version names (D4). Each gateway refuses a request for the other backend, then raises `NotImplementedError`. A stub makes no call, reads no key and returns no output. Inside `self_hosted`, the module `langgraph_wrapper` marks where LangGraph would wrap exactly one call to the model server (D3). It imports nothing from LangGraph. D6 stands: no backend is built. Each folder's parts are named for what they do, and a README beside `inference.py` maps them. The story is ST-118. | The stubs, and OpenRouter and LangGraph kept apart: the owner's, prompt #155. The layout and the LangGraph module's place: a session's proposal. |
| D8 | **Both backends built** (option (h)). It replaces D6's "no backend is built"; the rest of D6 stands. **OpenRouter:** the body of ADR-0022 D9, sent to `chat/completions` under `LLM_BASE_URL` (OpenRouter's own address when that is empty), with the key `LLM_API_KEY`. **Self-hosted:** any server that speaks the OpenAI-compatible chat-completions API, at `LLM_SELF_HOSTED_BASE_URL`, with `LLM_SELF_HOSTED_API_KEY` only if it is set. The server itself is still not chosen (Q-43). **LangGraph** is a dependency, Proposed (E-80). It runs a compiled graph of one node, with no checkpointer, no retry policy and no tools (D3). **One transport** from the standard library sends one POST with a fixed timeout and never retries. HTTP 408, 429, 5xx and a failed connection become `TransportError`. Any other 4xx, an error in the answer or an answer with no content becomes `ProviderRefusal`. An answer that cannot be read becomes `UnreadableAnswer`, a `GatewayError` that keeps the answer as received (INV-025). **Who served it:** on OpenRouter, the provider the answer names and the host that answered. On our own hosts, the model the server says it ran and the host and port that answered. A self-hosted call costs zero per call; hosting is costed under ADR-0007. This change makes no live call. The story is ST-119. | Both backends, LangGraph and the OpenAI-compatible API: the owner's, prompt #156. The rest: a session's proposal. |

### STRIDE pass at TB-2

Each control has a test in `packages/generation/tests/` (E-111, E-114).

| Letter | Threat | Control | Test |
|---|---|---|---|
| S | A call is served by a provider other than the one pinned | The result names who served it, read from the backend (D5). The step refuses a mismatch. | A result cannot be built without who served it |
| T | A request or a result is changed after the call | Both are frozen | Setting a field after it is built fails |
| R | We cannot show which model and backend made an output | The request names the Model Version and its backend. The result carries who served it, tokens, cost and times for the envelope. | The fields exist |
| I | A key or private data travels in a request | The request has no field for a key. A backend reads its key from the environment by name (E-75). Only public documents and our own operational records are sent (doc 05 §4). | No request field is named for a key, token or secret |
| D | A call loops or retries by itself and spends past a cap | One call per invocation, with no retry field (D2). The caller holds the caps (ADR-0005 D6). | `call` takes one request and nothing else; the request has no retry field |
| E | A model gains tools, plugins, memory or the choice of the next step | The request has no field for any of them (D2) | No such field exists |

### STRIDE pass for the stubs of D7

They sit at TB-2 but make no call. Each control has a test in `packages/generation/tests/` (E-114).

| Letter | Threat | Control | Test |
|---|---|---|---|
| S | A stub passes for a working backend, or an environment variable picks the backend | A stub's `call` raises `NotImplementedError` and returns no output. `gateway_for` takes the pin and nothing else (D4). | A call for the gateway's own backend raises; `gateway_for` takes one pin; no module imports `os` |
| T | What came back is changed before it is read | `Exchange`, the answer as received, is frozen | Setting a field fails |
| R | Does not apply: no call is made, so there is nothing to attribute | – | – |
| I | A stub reads a key or sends data | The stubs import only the standard library and the recommender package: no `os`, no network module | The import test |
| D | Does not apply: no call is made, so nothing is spent | – | – |
| E | The LangGraph wrapper gains a loop, tools or memory, or one backend reaches into the other | `run_one_call` takes one request and one node and nothing else. Neither backend folder imports the other. | The signature test; the import test |

### STRIDE pass for the backends of D8

They cross TB-2. Each control has a test (E-114): the acceptance tests of ST-119, against stand-in servers on 127.0.0.1 only (E-63).

| Letter | Threat | Control | Test |
|---|---|---|---|
| S | Another provider, host or model answers | Who served it is read from the answer and from the host that answered, never from the request (D5). The step refuses a mismatch. | The result names the answer's provider or model, and the host that answered |
| T | The answer is changed before it is read | It is kept exactly as received, in a frozen `Exchange`, and returned as the raw output | The raw output equals what the stand-in sent |
| R | A failed call leaves no trace | An unreadable answer is raised with the answer kept; every result carries tokens, cost and times | `UnreadableAnswer` carries the answer |
| I | The key leaks | Read from the environment by name, sent only in the `Authorization` header, and never put in an error. Only the two client modules read the environment. | A failed call's error holds no key; the import test |
| D | A call loops, retries or hangs | One POST per call, a fixed timeout, no retry. The caller holds the caps (ADR-0005 D6), and the key's credit limit is the last one (ADR-0022 D12). | A failed call sent one request |
| E | A model gains tools, memory or the next step | The body has no tools. The LangGraph graph has one node and no checkpointer. | The body test; the wrapper test |

## Consequences

- Steps can be written and tested against a stand-in gateway before any backend exists.
- With D7, a step can be wired to `gateway_for` now. Every call fails closed with `NotImplementedError` until a later story builds its backend.
- With D8, a step can make a real call. A live call still needs ADR-0005 and ADR-0022 accepted, OpenRouter's terms read and a spend cap set (ADR-0022 D12).
- A call has no output cap of its own, because the request has no field for one (D2). Until it does, the key's credit limit is the only cap.
- `self_hosted` is a name only until a server is chosen (Q-43), hosting is decided (ADR-0007) and each open-weights model has a cutoff from its maker's documentation (ADR-0005 D3).
- Switching a step's backend costs a trial. That keeps judgement features honest when a model changes (ADR-0005, Consequences), but it is slower than a setting.
- Code was written with `dl-code` preconditions failing (state.md gap 41).
- If the owner accepts this ADR:
  - ADR-0005 D2 and ADR-0022 D9 read "through the one interface, on the backend that the Model Version names".
  - The tool registry gains the chosen server for `self_hosted`.

## What does not change

- ADR-0008: no agent loop and no tools. A step is one call.
- ADR-0022 D9: the pinning rules for every call through OpenRouter.
- INV-020 and INV-027: a model reads and has no authority.
- Docs 01 and 02. No primitive is added: the backend is a field of a Model Version (PRIM-009), as the endpoint is.
- RB-1: v0 is paper only.
