"""gateway_for(pin): the switch between the two backends (ADR-0023 D4).

One folder per `Backend` value, beside this file (ADR-0023 D8; ADR-0024):

    openrouter/     Backend.OPENROUTER: a hosted model through OpenRouter's HTTP API
    langgraph/      Backend.LANGGRAPH: our own inference, LangGraph round one call to
                    an open-weights model on our own server
    common.py       what both share: the answer as received, its failure, the refusal
    completion.py   the chat-completions format both speak, in both directions
    transport.py    one POST, once: the only module that touches the network

Laid out by ST-118 and built by ST-119. A step asks `gateway_for` for the gateway of the
backend that its Model Version names, then calls it. README.md maps every file.
"""

from collections.abc import Callable

from recommender.inference import Backend, InferenceGateway, ModelPin
from recommender.langgraph import LangGraphGateway
from recommender.openrouter import OpenRouterGateway

# One entry per Backend value. The Model Version is the switch: no setting and no
# environment variable chooses a backend (ADR-0023 D4; E-07).
_GATEWAYS: dict[Backend, Callable[[], InferenceGateway]] = {
    Backend.OPENROUTER: OpenRouterGateway,
    Backend.LANGGRAPH: LangGraphGateway,
}


def gateway_for(pin: ModelPin) -> InferenceGateway:
    """Return the gateway for the backend that a Model Version names (ADR-0023 D4).

    Args:
        pin: The Model Version that a step's call is pinned to.

    Returns:
        A new gateway whose `backend` is `pin.backend`.
    """
    return _GATEWAYS[pin.backend]()


__all__ = ["gateway_for"]
