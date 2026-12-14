"""read(): turn the model server's answer into a `CallResult` (ADR-0023 D5 and D8).

Pure. It keeps the model's output exactly as returned and reads the tokens from the
answer. An OpenAI-compatible server names no provider; it names the model it ran. So
who served the call is that model, as the provider, and the host and port that answered,
as the endpoint. The step checks both against the pin. A call on our own hosts costs zero
per call; hosting is costed under ADR-0007. It does not check the output: the step does,
and logs the raw output whatever the check finds (E-46).
"""

# TB-2: what came back from the model server is untrusted until the step has checked it
# (E-113).

from decimal import Decimal

from recommender import completion
from recommender.common import Exchange
from recommender.inference import CallResult, ServedBy

# Our own hosts charge nothing per call (ADR-0023 D8).
COST_PER_CALL = Decimal(0)


def read(exchange: Exchange) -> CallResult:
    """Read one answer from the model server into a result, without checking the output.

    Args:
        exchange: The answer as received, with its times.

    Returns:
        The raw output, who served it, tokens, a cost of zero and the times.

    Raises:
        ProviderRefusal: The answer reports an error, or has no content.
        UnreadableAnswer: The answer is not JSON, or lacks choices, usage or the model.
            It keeps the answer as received.
    """
    answer = completion.parse(exchange)
    completion.refuse_an_error(answer)
    raw_output = completion.content(answer, exchange)
    block = completion.usage(answer, exchange)
    return CallResult(
        raw_output=raw_output,
        served_by=ServedBy(
            provider=completion.named(answer, "model", exchange),
            endpoint=exchange.answered_from,
        ),
        tokens=completion.tokens(block, exchange),
        cost_usd=COST_PER_CALL,
        started_at=exchange.started_at,
        finished_at=exchange.finished_at,
    )
