"""run_one_call(): LangGraph round exactly one model call (ADR-0023 D3).

A stub (ST-118). LangGraph is not chosen (E-80), so this module imports nothing from it.
If it is chosen, `run_one_call` builds a graph with one node, `node`, from start to end,
and runs it once for one request. The graph has no loop, no conditional edge, no tools,
no checkpointer and no memory, so it does nothing that a plain call does not (ADR-0008
D1 and D3; E-40). Anything more needs an ADR that supersedes ADR-0008.
"""

from collections.abc import Callable

from mm_generation.recommender.backends.common import Exchange
from mm_generation.recommender.inference import CallRequest


def run_one_call(request: CallRequest, node: Callable[[CallRequest], Exchange]) -> Exchange:
    """Run `node` once for `request`, inside a graph of that one node.

    Args:
        request: One step's call on the self-hosted backend.
        node: The one call the graph runs. The gateway passes `model_server.complete`.

    Returns:
        Nothing yet: this is a stub.

    Raises:
        NotImplementedError: Always: LangGraph is not chosen and the backend is not built.
    """
    raise NotImplementedError("stub (ST-118): the LangGraph wrapper is not built")
