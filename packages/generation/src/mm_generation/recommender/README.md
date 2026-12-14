# The recommender package

The recommender's crew of single-call LLM steps ([ADR-0022](../../../../../docs/adr/0022-recommender-crew-and-knowledge-graph.md)). So far it holds two things:

- the one interface every step calls a model through (ST-117);
- a stub of each backend behind that interface (ST-118).

Nothing here calls a model yet. Both are decided in [ADR-0023](../../../../../docs/adr/0023-one-interface-for-model-calls.md), which is Proposed.

## Layout

One folder per backend. Each file is named for the one thing it does.

```text
recommender/
├── README.md                    this map
├── __init__.py                  the package
├── inference.py                 the contract: what a step sends and what comes back (ST-117)
└── backends/                    one sub-package per Backend value; all stubs (ST-118)
    ├── __init__.py              gateway_for(pin): the switch. The Model Version decides.
    ├── common.py                what both backends share: Exchange, refuse_other_backend
    ├── openrouter/              Backend.OPENROUTER: a hosted model through OpenRouter's HTTP API
    │   ├── __init__.py          exports OpenRouterGateway
    │   ├── gateway.py           OpenRouterGateway.call: refuse, build, post, read
    │   ├── request_body.py      build(): the JSON body, pinned to one provider
    │   ├── http_client.py       post(): the one HTTPS request; the key from the environment
    │   └── answer.py            read(): raw output, who served it, tokens, cost
    └── self_hosted/             Backend.SELF_HOSTED: open weights on our own hosts
        ├── __init__.py          exports SelfHostedGateway
        ├── gateway.py           SelfHostedGateway.call: refuse, wrap one call, read
        ├── langgraph_wrapper.py run_one_call(): LangGraph round exactly one call
        ├── model_server.py      complete(): the one request to the model server
        └── answer.py            read(): raw output, who served it, tokens, cost
```

LangGraph is not a backend. It orchestrates and does not serve weights, so it sits inside `self_hosted/` as a wrapper round one call. The model server is what serves the weights, and it is not chosen yet (Q-43).

## How a call goes

```mermaid
flowchart LR
    S[LLM step] -->|ModelPin| G["backends.gateway_for"]
    G -->|openrouter| O[OpenRouterGateway]
    G -->|self_hosted| H[SelfHostedGateway]
    O --> O1[request_body.build] --> O2[http_client.post] --> O3[answer.read]
    H --> H1["langgraph_wrapper.run_one_call<br/>a graph of one node"]
    H1 -->|runs once| H2[model_server.complete]
    H1 --> H3[answer.read]
    O3 --> R[CallResult, unchecked]
    H3 --> R
    R --> S
```

1. The step builds one `CallRequest`, pinned to one Model Version (`ModelPin`).
2. `gateway_for(pin)` returns the gateway for the backend that the pin names. No setting and no environment variable chooses it (ADR-0023 D4).
3. The gateway refuses a request for the other backend with `BackendMismatch`, before anything else.
4. The gateway's parts make the one call and read the answer. Today each part raises `NotImplementedError`, so a call fails and returns no output.
5. The step checks the output against its schema, and who served it against the pin. It writes the call envelope whatever the check finds ([ADR-0022](../../../../../docs/adr/0022-recommender-crew-and-knowledge-graph.md) D3).

## Built or stub

| Module | State | Built by |
|---|---|---|
| `inference.py` | Built: the interface, no backend | ST-117 |
| `backends/__init__.py` | Built: the switch, `gateway_for` | ST-118 |
| `backends/common.py` | Built: `Exchange` and the refusal of another backend | ST-118 |
| `backends/openrouter/__init__.py`, `backends/openrouter/gateway.py` | Built: the gateway, which runs the three stubs below | ST-118 |
| `backends/openrouter/request_body.py`, `backends/openrouter/http_client.py`, `backends/openrouter/answer.py` | Stub | A later story, once ADR-0005 and ADR-0022 are accepted and a spend cap is set (ADR-0023 D6) |
| `backends/self_hosted/__init__.py`, `backends/self_hosted/gateway.py` | Built: the gateway, which runs the three stubs below | ST-118 |
| `backends/self_hosted/langgraph_wrapper.py`, `backends/self_hosted/model_server.py`, `backends/self_hosted/answer.py` | Stub | A later story, once the server is chosen (Q-43), LangGraph is chosen if it is wanted (E-80), and hosting is decided (ADR-0007) |

## The rules this layout keeps

| Rule | Where | Test |
|---|---|---|
| A step reaches a model only through `InferenceGateway` (ADR-0023 D1) | `inference.py` | [ST-117's acceptance tests](../../../tests/acceptance/test_st117_inference_interface.py) |
| The Model Version is the switch (D4) | `backends/__init__.py` | [ST-118's acceptance tests](../../../tests/acceptance/test_st118_backend_stubs.py) |
| A request for the other backend is refused first (D4) | `backends/common.py` | ST-118's acceptance tests |
| Neither backend imports the other | `backends/openrouter/`, `backends/self_hosted/` | ST-118's acceptance tests |
| LangGraph wraps exactly one call, and only inside `self_hosted` (D3) | `backends/self_hosted/langgraph_wrapper.py` | ST-118's acceptance tests |
| Only the standard library: no `os`, no network client, no SDK, no LangGraph (D6) | every module | ST-118's acceptance tests |
| A stub makes no call and returns no output (D7) | every stub | [the unit tests](../../../tests/test_backend_units.py) |

Code that crosses TB-2 carries a `# TB-2` comment (E-112).

## Try it

```python
from datetime import date

from mm_generation.recommender.backends import gateway_for
from mm_generation.recommender.inference import Backend, ModelPin

pin = ModelPin(
    model_version_id="mv-demo",
    backend=Backend.SELF_HOSTED,
    model="maker/model-2026-01-01",
    endpoint="host-a",
    cutoff_used=date(2026, 1, 1),
    precision="bf16",
)
gateway = gateway_for(pin)  # a SelfHostedGateway
gateway.backend  # Backend.SELF_HOSTED
# gateway.call(request) raises BackendMismatch if the request's pin names openrouter,
# and NotImplementedError otherwise: the backend is a stub.
```
