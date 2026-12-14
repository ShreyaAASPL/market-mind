"""run_one_call(): LangGraph round exactly one model call (ADR-0023 D3 and D8).

The graph has one node, `node`, from start to end, and runs once for one request. It has
no loop, no conditional edge, no tools, no retry policy, no checkpointer and no memory,
so it does nothing that a plain call does not (ADR-0008 D1 and D3; E-40). An error the
node raises reaches the caller unchanged. Anything more needs an ADR that supersedes
ADR-0008. LangGraph is Proposed in the tool registry (E-80).

LangGraph is imported when a call runs, not when the package loads. It is heavy, and only
the LangGraph backend needs it, so the rest of `recommender` loads without it. Import
this module as `recommender.langgraph.one_call_graph`, never by running its folder as a
script: then the folder's name would hide the LangGraph library (ADR-0024).
"""

from collections.abc import Callable
from typing import TypedDict

from recommender.common import Exchange
from recommender.inference import CallRequest, GatewayError

_NODE = "call"


class _State(TypedDict, total=False):
    """What the one node reads and writes: the request in, the answer out."""

    request: CallRequest
    exchange: Exchange


def run_one_call(request: CallRequest, node: Callable[[CallRequest], Exchange]) -> Exchange:
    """Run `node` once for `request`, inside a compiled graph of that one node.

    Args:
        request: One step's call on the LangGraph backend.
        node: The one call the graph runs. The gateway passes `model_server.complete`.

    Returns:
        The answer the node returned, exactly as received.

    Raises:
        GatewayError: The graph ended without an answer.
        Exception: Whatever the node raises, unchanged; nothing is retried.
    """
    from langgraph.graph import END, START, StateGraph

    def call(state: _State) -> _State:
        return {"exchange": node(state["request"])}

    graph = StateGraph(_State)
    graph.add_node(_NODE, call)
    graph.add_edge(START, _NODE)
    graph.add_edge(_NODE, END)
    # No checkpointer, so nothing is kept between calls (ADR-0023 D2).
    final = graph.compile().invoke({"request": request})
    exchange = final.get("exchange")
    if not isinstance(exchange, Exchange):
        raise GatewayError("the graph ended without an answer")
    return exchange
