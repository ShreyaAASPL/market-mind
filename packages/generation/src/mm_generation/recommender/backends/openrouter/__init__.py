"""The OpenRouter backend: a hosted model reached through OpenRouter's HTTP API.

A stub (ST-118; ADR-0023 D7). Each call is pinned to one provider, as ADR-0022 D9 says.
The parts, in the order a call uses them:

    gateway.py        OpenRouterGateway: refuse another backend, then build, post, read
    request_body.py   build(): the JSON body, pinned to one provider, with a strict schema
    http_client.py    post(): the one HTTPS request; the key read from the environment by name
    answer.py         read(): the raw output, who served it, tokens and cost

Nothing here imports the self-hosted backend, an HTTP library or an SDK.
"""

from mm_generation.recommender.backends.openrouter.gateway import OpenRouterGateway

__all__ = ["OpenRouterGateway"]
