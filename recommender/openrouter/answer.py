"""read(): turn OpenRouter's answer into a `CallResult` (ADR-0023 D5 and D8).

Pure. It keeps the model's output exactly as returned. It reads who served the call, the
tokens and the cost from the answer itself, never from the request (ADR-0022 D9), and
keeps the cost an exact decimal (E-23). Who served it is the provider the answer names,
such as `Google`, and the host that answered. The step maps that provider to the pin's
endpoint tag and refuses a mismatch. It does not check the output: the step does, and
logs the raw output whatever the check finds (E-46).
"""

# TB-2: what came back from OpenRouter is untrusted until the step has checked it (E-113).

from decimal import Decimal

from recommender import completion
from recommender.common import Exchange, UnreadableAnswer
from recommender.inference import CallResult, ServedBy


def read_cost(block: dict[str, object], exchange: Exchange) -> Decimal:
    """Return the cost OpenRouter reports in a usage block, as an exact decimal.

    Args:
        block: The answer's usage block, parsed with every decimal as a `Decimal`.
        exchange: The answer as received, kept if it cannot be read.

    Returns:
        The cost in US dollars.

    Raises:
        UnreadableAnswer: The cost is missing, negative or not a number.
    """
    cost = block.get("cost")
    if isinstance(cost, bool) or not isinstance(cost, Decimal | int) or cost < 0:
        raise UnreadableAnswer("the answer's usage has no valid cost", exchange)
    return Decimal(cost)


def read(exchange: Exchange) -> CallResult:
    """Read one answer from OpenRouter into a result, without checking the output.

    Args:
        exchange: The answer as received, with its times.

    Returns:
        The raw output, who served it, tokens, cost and times.

    Raises:
        ProviderRefusal: The answer reports an error, or has no content.
        UnreadableAnswer: The answer is not JSON, or lacks choices, usage, cost or the
            provider. It keeps the answer as received.
    """
    answer = completion.parse(exchange)
    completion.refuse_an_error(answer)
    raw_output = completion.content(answer, exchange)
    block = completion.usage(answer, exchange)
    return CallResult(
        raw_output=raw_output,
        served_by=ServedBy(
            provider=completion.named(answer, "provider", exchange),
            endpoint=exchange.answered_from,
        ),
        tokens=completion.tokens(block, exchange),
        cost_usd=read_cost(block, exchange),
        started_at=exchange.started_at,
        finished_at=exchange.finished_at,
    )
