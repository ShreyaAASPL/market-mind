"""The backends behind the one model-call interface, and the switch between them.

One sub-package per `Backend` value (ADR-0023 D3 and D7):

    openrouter/    Backend.OPENROUTER: a hosted model through OpenRouter's HTTP API
    self_hosted/   Backend.SELF_HOSTED: open weights on our own hosts; LangGraph lives here

Both are stubs (ST-118). A step asks `gateway_for` for the gateway of the backend that
its Model Version names, then calls it. Every call fails with `NotImplementedError`
until a later story builds that backend (ADR-0023 D6). The README beside
`inference.py` maps every module.
"""

from collections.abc import Callable

from mm_generation.recommender.backends.openrouter import OpenRouterGateway
from mm_generation.recommender.backends.self_hosted import SelfHostedGateway
from mm_generation.recommender.inference import Backend, InferenceGateway, ModelPin

# One entry per Backend value. The Model Version is the switch: no setting and no
# environment variable chooses a backend (ADR-0023 D4; E-07).
_GATEWAYS: dict[Backend, Callable[[], InferenceGateway]] = {
    Backend.OPENROUTER: OpenRouterGateway,
    Backend.SELF_HOSTED: SelfHostedGateway,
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
