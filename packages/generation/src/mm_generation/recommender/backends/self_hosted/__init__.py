"""The self-hosted backend: open-weights models served on our own hosts (ADR-0023 D3).

A stub (ST-118; ADR-0023 D7). LangGraph lives here, and only here, as a wrapper round
exactly one call. It orchestrates and does not serve weights, so it is not a backend of
its own. The server that serves the weights is not chosen (Q-43). The parts, in the
order a call uses them:

    gateway.py             SelfHostedGateway: refuse another backend, then wrap, read
    langgraph_wrapper.py   run_one_call(): a graph of one node that runs the one call
    model_server.py        complete(): the one request to the model server; the node
    answer.py              read(): the raw output, who served it, tokens and cost

Nothing here imports the OpenRouter backend, LangGraph, an HTTP library or an SDK.
"""

from mm_generation.recommender.backends.self_hosted.gateway import SelfHostedGateway

__all__ = ["SelfHostedGateway"]
