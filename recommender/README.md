# The recommender

The recommender's crew of single-call LLM steps ([ADR-0022](../docs/adr/0022-recommender-crew-and-knowledge-graph.md)). This folder holds three things:

- **How a step calls a model.** One interface, a switch, and two backends, each in its own folder: `openrouter/` and `langgraph/`. Built by ST-117 to ST-119.
- **The schemas** of each step of the pipeline, in `schemas/`. No code loads them yet.
- **The results** of the impromptu end-to-end test, in `results.md`.

The steps themselves are not built yet. The decisions are [ADR-0023](../docs/adr/0023-one-interface-for-model-calls.md) (the interface and the backends) and [ADR-0024](../docs/adr/0024-the-recommender-at-the-repository-root.md) (this folder). Both are Proposed.

## Layout

The folder is the Python package `recommender`. Each file is named for the one thing it does.

```text
recommender/
├── README.md                this map
├── pyproject.toml           the workspace member mm-recommender (ADR-0024 D1)
├── __init__.py              the package
├── inference.py             the contract: what a step sends and what comes back (ST-117)
├── switch.py                gateway_for(pin): the switch. The Model Version decides. (ST-118)
├── common.py                shared: Exchange, UnreadableAnswer, refuse_other_backend
├── completion.py            shared: the chat-completions format, both ways; pure
├── transport.py             shared: post_json(), one POST; the only module on the network
├── openrouter/              Backend.OPENROUTER: a hosted model through OpenRouter's HTTP API
│   ├── __init__.py          exports OpenRouterGateway
│   ├── gateway.py           OpenRouterGateway.call: refuse, build, post, read
│   ├── request_body.py      build(): the JSON body, pinned to one provider
│   ├── http_client.py       post(): LLM_API_KEY and LLM_BASE_URL by name, then one request
│   └── answer.py            read(): raw output, the provider named, tokens, cost
├── langgraph/               Backend.LANGGRAPH: our own inference on open weights
│   ├── __init__.py          exports LangGraphGateway
│   ├── gateway.py           LangGraphGateway.call: refuse, run the graph, read
│   ├── one_call_graph.py    run_one_call(): LangGraph round exactly one call
│   ├── model_server.py      complete(): LLM_SELF_HOSTED_BASE_URL by name, then one request
│   ├── request_body.py      build(): the JSON body, with no routing
│   └── answer.py            read(): raw output, the model named, tokens, a cost of zero
├── schemas/                 JSON Schemas of each step; see schemas/README.md
└── results.md               the end-to-end test of 2026-12-14 (prompt #146)
```

**The two contexts.** `openrouter/` sends a call to a hosted model through OpenRouter, pinned to one provider with no fallbacks. `langgraph/` is our own inference. LangGraph runs the one call as a compiled graph of one node, with no checkpointer, retry policy or tools, against an open-weights model on our own server. The server serves the weights; LangGraph does not. The server is not chosen (Q-43), but the client speaks the OpenAI-compatible chat-completions API, so any server that speaks it can serve. Neither folder imports the other. What both need sits beside them.

## How a call goes

```mermaid
flowchart LR
    S[LLM step] -->|ModelPin| G["switch.gateway_for"]
    G -->|openrouter| O[OpenRouterGateway]
    G -->|langgraph| H[LangGraphGateway]
    O --> O1[request_body.build] --> O2[http_client.post] --> T[transport.post_json]
    H --> H1["one_call_graph.run_one_call<br/>a graph of one node"]
    H1 -->|runs once| H2[model_server.complete] --> T
    T -->|Exchange| O3[openrouter answer.read]
    T -->|Exchange| H3[langgraph answer.read]
    O3 --> R[CallResult, unchecked]
    H3 --> R
    R --> S
```

1. The step builds one `CallRequest`, pinned to one Model Version (`ModelPin`).
2. `gateway_for(pin)` returns the gateway for the backend that the pin names. No setting and no environment variable chooses it (ADR-0023 D4).
3. The gateway refuses a request for the other backend with `BackendMismatch`, before anything else.
4. The body is built, and `transport.post_json` sends it once, with a fixed timeout and no retry. It keeps the answer exactly as received, with the host that answered and the times (`Exchange`).
5. The backend's `answer.read` takes the raw output as returned, and reads who served it, the tokens and the cost from the answer, never from the request.
6. The step checks the output against its schema, and who served it against the pin. It writes the call envelope whatever the check finds (ADR-0022 D3).

## When a call fails

Each failure is one of the interface's errors. The step decides what to do with it, and retries at most twice (E-45).

| What happened | Error | May the step retry? |
|---|---|---|
| The pin names the other backend | `BackendMismatch` | No |
| A variable is not set, or the output schema is not JSON. Nothing is sent. | `GatewayError` | No |
| No answer, a broken connection, or HTTP 408, 429 or 5xx | `TransportError` | Yes |
| HTTP 400 to 499 otherwise, an error in the answer, or no content | `ProviderRefusal` | No |
| An answer that is not JSON, or lacks choices, usage, cost or who served it | `UnreadableAnswer`, which keeps the answer | No |

No error's text holds a header, a key or an answer's body (E-76).

## Variables

Read from the environment by name, never from a request (E-75). `.env.example` names them.

| Variable | Backend | Needed |
|---|---|---|
| `LLM_API_KEY` | OpenRouter | Yes |
| `LLM_BASE_URL` | OpenRouter | No: empty means `https://openrouter.ai/api/v1` |
| `LLM_SELF_HOSTED_BASE_URL` | LangGraph: our model server | Yes, such as `http://host:8000/v1` |
| `LLM_SELF_HOSTED_API_KEY` | LangGraph: our model server | Only if the server asks for a key |

## Built or stub

Every module is built. None is a stub.

| Module | Built by |
|---|---|
| `inference.py` | ST-117: the interface |
| `switch.py` | ST-118: the switch, `gateway_for` |
| `common.py`, `completion.py`, `transport.py` | ST-119 |
| `openrouter/__init__.py`, `openrouter/gateway.py`, `openrouter/request_body.py`, `openrouter/http_client.py`, `openrouter/answer.py` | ST-119 |
| `langgraph/__init__.py`, `langgraph/gateway.py`, `langgraph/one_call_graph.py`, `langgraph/model_server.py`, `langgraph/request_body.py`, `langgraph/answer.py` | ST-119 |

No live call has been made through this code. A live call needs ADR-0005 and ADR-0022 accepted, OpenRouter's terms read and a spend cap set (ADR-0022 D12).

## The rules this layout keeps

| Rule | Where | Test |
|---|---|---|
| A step reaches a model only through `InferenceGateway` (ADR-0023 D1) | `inference.py` | [ST-117's acceptance tests](../tests/recommender/acceptance/test_st117_inference_interface.py) |
| The Model Version is the switch (D4) | `switch.py` | [ST-118's acceptance tests](../tests/recommender/acceptance/test_st118_backend_stubs.py) |
| A request for the other backend is refused first (D4) | `common.py` | ST-118's acceptance tests |
| Neither backend imports the other | `openrouter/`, `langgraph/` | ST-118's acceptance tests |
| Only `transport.py` touches the network; only the two clients read the environment; only `one_call_graph.py` imports LangGraph | every module | [ST-119's acceptance tests](../tests/recommender/acceptance/test_st119_backends.py) |
| One request per call, no retry, the answer kept as received, no key in an error | `transport.py` | ST-119's acceptance tests, against [stand-in servers](../tests/integration/test_st119_backends.py) on 127.0.0.1 |
| LangGraph wraps exactly one call (ADR-0023 D3) | `langgraph/one_call_graph.py` | ST-119's acceptance tests |
| Evaluation never imports the recommender, and it imports nothing from evaluation (INV-024) | the whole package | the import contracts in [`.importlinter`](../.importlinter) |

Code that crosses TB-2 carries a `# TB-2` comment (E-112). [The unit tests](../tests/recommender/test_backend_units.py) cover each part on its own, with no network.

## How it is installed

`uv sync` installs this folder as the workspace member `mm-recommender`. The install puts the repository root on the import path, so `import recommender` finds this folder (ADR-0024 D5). Always import it as `recommender.…`. Never run a file in this folder as a script: the folder would then come first on the path, and `langgraph/` would hide the LangGraph library.

On a machine whose security policy blocks LangGraph's compiled libraries, the graph cannot run, and its tests run only in CI. The rest of `recommender` loads without LangGraph, because `one_call_graph.py` imports it only when a call runs.

## Try it

```python
from datetime import date

from recommender.inference import Backend, ModelPin
from recommender.switch import gateway_for

pin = ModelPin(
    model_version_id="mv-demo",
    backend=Backend.LANGGRAPH,
    model="maker/model-2026-01-01",
    endpoint="host-a:8000",
    cutoff_used=date(2026, 1, 1),
    precision="bf16",
)
gateway = gateway_for(pin)  # a LangGraphGateway
gateway.backend  # Backend.LANGGRAPH
# gateway.call(request) sends one request to LLM_SELF_HOSTED_BASE_URL and returns a
# CallResult, or raises one of the errors above.
```
