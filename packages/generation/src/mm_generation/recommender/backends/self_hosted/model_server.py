"""complete(): the one request to the server that serves open weights on our own hosts.

A stub (ST-118). The server is not chosen (Q-43; the tool registry lists it as not
chosen), and hosting is not decided (ADR-0007). When built, this is the only part of the
folder that touches the network or the clock (E-14). It sends one request for one call,
pinned to the Model Version's model, endpoint and precision, and never retries, because
the step owns retries (E-45). A request that does not complete becomes `TransportError`,
and one the server declines becomes `ProviderRefusal`.
"""

# TB-2: the one place where a request crosses to the model server (E-112).

from mm_generation.recommender.backends.common import Exchange
from mm_generation.recommender.inference import CallRequest


def complete(request: CallRequest) -> Exchange:
    """Send one call to the model server and return its answer as received.

    Args:
        request: One step's call on the self-hosted backend.

    Returns:
        Nothing yet: this is a stub.

    Raises:
        NotImplementedError: Always: the model server is not chosen (Q-43).
    """
    raise NotImplementedError("stub (ST-118): the model server is not chosen (Q-43)")
