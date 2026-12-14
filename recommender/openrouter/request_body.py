"""build(): the JSON body sent to OpenRouter for one call (ADR-0022 D9; ADR-0023 D8).

Pure: it reads only the request. The body pins the call to the Model Version's provider
with no fallback, asks that every parameter is honoured, asks for zero data retention
and no data collection, requires the output to fit the strict output schema, and asks
for usage and cost in the answer. It holds no tools, no history and no sampling settings
(ADR-0008 D3; ADR-0023 D2).
"""

from recommender import completion
from recommender.inference import CallRequest


def build(request: CallRequest) -> dict[str, object]:
    """Return the JSON body for one call, pinned as ADR-0022 D9 says.

    Args:
        request: One step's call on the OpenRouter backend.

    Returns:
        The body for OpenRouter's `chat/completions`.

    Raises:
        GatewayError: The output schema text is not a JSON object. Nothing is sent.
    """
    return {
        "model": request.model.model,
        "messages": completion.messages(request),
        "response_format": completion.response_format(request),
        "provider": {
            "only": [request.model.endpoint],
            "allow_fallbacks": False,
            "require_parameters": True,
            "zdr": True,
            "data_collection": "deny",
        },
        "usage": {"include": True},
    }
