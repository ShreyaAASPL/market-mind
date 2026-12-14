"""The LangGraph backend: our own inference, on open weights we serve (ADR-0023 D3; ADR-0024).

Built by ST-119 (ADR-0023 D8). LangGraph runs exactly one call, as a compiled graph of
one node. It orchestrates and does not serve weights: the model server does. The server
is not chosen (Q-43); the client speaks the OpenAI-compatible chat-completions API, so
any server that does can serve. The parts, in the order a call uses them:

    gateway.py          LangGraphGateway: refuse another backend, then run the graph, read
    one_call_graph.py   run_one_call(): a graph of one node that runs the one call
    model_server.py     complete(): the node: the address from the environment, one request
    request_body.py     build(): the JSON body, with the strict schema and no routing
    answer.py           read(): the raw output, who served it, tokens, a cost of zero

The chat-completions format and the transport are shared with the OpenRouter backend,
in `recommender/completion.py` and `recommender/transport.py`. Nothing here imports the
OpenRouter backend.
"""

from recommender.langgraph.gateway import LangGraphGateway

__all__ = ["LangGraphGateway"]
