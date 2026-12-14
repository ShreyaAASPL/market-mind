"""post(): the one request to OpenRouter for one call (ADR-0023 D8).

It reads the key from the environment by its name, `LLM_API_KEY`, never from the request
(E-75), and OpenRouter's address from `LLM_BASE_URL`, OpenRouter's own when that is
empty. It hands the request to the shared transport, which sends it once.
"""

# TB-2: the key crosses here, into the one header that carries it (E-112).

import os

from recommender.common import Exchange
from recommender.inference import GatewayError
from recommender.transport import post_json

KEY_VARIABLE = "LLM_API_KEY"
BASE_URL_VARIABLE = "LLM_BASE_URL"
DEFAULT_BASE_URL = "https://openrouter.ai/api/v1"


def post(body: dict[str, object]) -> Exchange:
    """Send one request body to OpenRouter and return its answer as received.

    Args:
        body: The JSON body from `request_body.build`.

    Returns:
        The answer exactly as received, with the host that answered and the times.

    Raises:
        GatewayError: `LLM_API_KEY` is not set. Nothing is sent.
        TransportError: The call did not complete, or OpenRouter answered 408, 429 or 5xx.
        ProviderRefusal: OpenRouter answered with any other 4xx.
    """
    key = os.environ.get(KEY_VARIABLE, "")
    if not key:
        raise GatewayError(f"{KEY_VARIABLE} is not set; no request was sent")
    base_url = os.environ.get(BASE_URL_VARIABLE, "") or DEFAULT_BASE_URL
    return post_json(
        f"{base_url.rstrip('/')}/chat/completions",
        body,
        {"Authorization": f"Bearer {key}"},
    )
