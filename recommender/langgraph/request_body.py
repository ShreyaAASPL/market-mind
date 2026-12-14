"""build(): the JSON body sent to our own model server for one call (ADR-0023 D8).

Pure: it reads only the request. The body names the pinned model, holds the two
messages and requires the output to fit the strict output schema, in the
OpenAI-compatible chat-completions format. It has no provider routing, because the
server is our own, and no tools, history or sampling settings (ADR-0008 D3; ADR-0023 D2).
"""

from recommender import completion
from recommender.inference import CallRequest


def build(request: CallRequest) -> dict[str, object]:
    """Return the JSON body for one call to an OpenAI-compatible server.

    Args:
        request: One step's call on the LangGraph backend.

    Returns:
        The body for the server's `chat/completions`.

    Raises:
        GatewayError: The output schema text is not a JSON object. Nothing is sent.
    """
    return {
        "model": request.model.model,
        "messages": completion.messages(request),
        "response_format": completion.response_format(request),
    }
