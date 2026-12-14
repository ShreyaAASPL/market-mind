"""build(): the JSON body sent to OpenRouter for one call (ADR-0022 D9).

A stub (ST-118). When built, `build` is pure: it reads only the request. The body it
returns pins the call to the Model Version's provider with no fallback. It asks that
every parameter is honoured, for zero data retention and no data collection, for an
output that fits the strict output schema, and for usage and cost in the answer. It
holds no tools, no message history and no sampling settings (ADR-0008 D3; ADR-0023 D2).
"""

from mm_generation.recommender.inference import CallRequest


def build(request: CallRequest) -> dict[str, object]:
    """Return the JSON body for one call, pinned as ADR-0022 D9 says.

    Args:
        request: One step's call on the OpenRouter backend.

    Returns:
        Nothing yet: this is a stub.

    Raises:
        NotImplementedError: Always: the OpenRouter backend is not built (ADR-0023 D6).
    """
    raise NotImplementedError("stub (ST-118): the OpenRouter request body is not built")
