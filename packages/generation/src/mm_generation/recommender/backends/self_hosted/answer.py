"""read(): turn the model server's answer into a `CallResult` (ADR-0023 D5).

A stub (ST-118). When built, `read` is pure. It keeps the raw output exactly as returned
and reads who served the call and the tokens from the answer itself, never from the
request. How a call on our own hosts is costed is for the story that builds this backend;
the cost stays an exact decimal (E-23). It does not check the output: the step does, and
logs the raw output whatever the check finds (E-46).
"""

# TB-2: what came back from the model server is untrusted until the step has checked it
# (E-113).

from mm_generation.recommender.backends.common import Exchange
from mm_generation.recommender.inference import CallResult


def read(exchange: Exchange) -> CallResult:
    """Read one answer from the model server into a result, without checking the output.

    Args:
        exchange: The answer as received, with its times.

    Returns:
        Nothing yet: this is a stub.

    Raises:
        NotImplementedError: Always: the self-hosted backend is not built (ADR-0023 D6).
    """
    raise NotImplementedError("stub (ST-118): reading a model server's answer is not built")
