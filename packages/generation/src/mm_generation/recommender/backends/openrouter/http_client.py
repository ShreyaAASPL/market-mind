"""post(): the one HTTPS request to OpenRouter for one call.

A stub (ST-118). When built, it is the only part of this folder that touches the network
or the clock (E-14). It reads the key from the environment by its name, `LLM_API_KEY`,
never from the request (E-75). It sends one request and never retries, because the step
owns retries (E-45). A request that does not complete becomes `TransportError`, and one
the provider declines becomes `ProviderRefusal`.
"""

# TB-2: the one place where a request crosses to OpenRouter (E-112).

from mm_generation.recommender.backends.common import Exchange


def post(body: dict[str, object]) -> Exchange:
    """Send one request body to OpenRouter and return its answer as received.

    Args:
        body: The JSON body from `request_body.build`.

    Returns:
        Nothing yet: this is a stub.

    Raises:
        NotImplementedError: Always: the OpenRouter backend is not built (ADR-0023 D6).
    """
    raise NotImplementedError("stub (ST-118): the OpenRouter HTTP client is not built")
