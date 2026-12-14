"""complete(): the one request to the server that serves open weights on our own hosts.

The server is not chosen (Q-43), but it speaks the OpenAI-compatible chat-completions
API, as the owner chose (prompt #156; ADR-0023 D8). Its address comes from the
environment by name, `LLM_SELF_HOSTED_BASE_URL`, and its key from
`LLM_SELF_HOSTED_API_KEY`, sent only when it is set (E-75). This is the node the
LangGraph wrapper runs. It hands the request to the shared transport, which sends it
once.
"""

# TB-2: the request and any key cross to the model server here (E-112).

import os

from recommender.common import Exchange
from recommender.inference import CallRequest, GatewayError
from recommender.langgraph import request_body
from recommender.transport import post_json

BASE_URL_VARIABLE = "LLM_SELF_HOSTED_BASE_URL"
KEY_VARIABLE = "LLM_SELF_HOSTED_API_KEY"


def complete(request: CallRequest) -> Exchange:
    """Send one call to the model server and return its answer as received.

    Args:
        request: One step's call on the LangGraph backend.

    Returns:
        The answer exactly as received, with the host that answered and the times.

    Raises:
        GatewayError: `LLM_SELF_HOSTED_BASE_URL` is not set, or the output schema is not
            JSON. Nothing is sent.
        TransportError: The call did not complete, or the server answered 408, 429 or 5xx.
        ProviderRefusal: The server answered with any other 4xx.
    """
    base_url = os.environ.get(BASE_URL_VARIABLE, "")
    if not base_url:
        raise GatewayError(f"{BASE_URL_VARIABLE} is not set; no request was sent")
    key = os.environ.get(KEY_VARIABLE, "")
    headers = {"Authorization": f"Bearer {key}"} if key else {}
    return post_json(
        f"{base_url.rstrip('/')}/chat/completions",
        request_body.build(request),
        headers,
    )
