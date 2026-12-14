"""read(): turn OpenRouter's answer into a `CallResult` (ADR-0023 D5).

A stub (ST-118). When built, `read` is pure. It keeps the raw output exactly as returned.
It reads who served the call, the tokens and the cost from the answer itself, never from
the request (ADR-0022 D9), and keeps the cost an exact decimal (E-23). It does not check
the output: the step does, and logs the raw output whatever the check finds (E-46).
"""

# TB-2: what came back from OpenRouter is untrusted until the step has checked it (E-113).

from mm_generation.recommender.backends.common import Exchange
from mm_generation.recommender.inference import CallResult


def read(exchange: Exchange) -> CallResult:
    """Read one answer from OpenRouter into a result, without checking the output.

    Args:
        exchange: The answer as received, with its times.

    Returns:
        Nothing yet: this is a stub.

    Raises:
        NotImplementedError: Always: the OpenRouter backend is not built (ADR-0023 D6).
    """
    raise NotImplementedError("stub (ST-118): reading an OpenRouter answer is not built")
