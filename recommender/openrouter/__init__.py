"""The OpenRouter backend: a hosted model reached through OpenRouter's HTTP API.

Built by ST-119 (ADR-0023 D8). Each call is pinned to one provider, as ADR-0022 D9 says.
The parts, in the order a call uses them:

    gateway.py        OpenRouterGateway: refuse another backend, then build, post, read
    request_body.py   build(): the JSON body, pinned to one provider, with a strict schema
    http_client.py    post(): the key from the environment by name, then one request
    answer.py         read(): the raw output, who served it, tokens and cost

The chat-completions format and the transport are shared with the LangGraph backend,
in `recommender/completion.py` and `recommender/transport.py`. Nothing here imports the
LangGraph backend.
"""

from recommender.openrouter.gateway import OpenRouterGateway

__all__ = ["OpenRouterGateway"]
