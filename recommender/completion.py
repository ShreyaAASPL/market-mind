"""The chat-completions format that both backends speak, in both directions (ADR-0023 D8).

OpenRouter and any OpenAI-compatible server take the same messages and strict JSON
schema, and answer in the same shape. Each backend adds only what is its own: routing
and cost on OpenRouter, nothing on our own hosts. Every function here is pure.
"""

# TB-2: the functions that read an answer treat it as untrusted. What does not fit is
# refused, never repaired (E-09, E-113).

import json
import re
from decimal import Decimal
from typing import Any

from recommender.common import Exchange, UnreadableAnswer
from recommender.inference import (
    CallRequest,
    GatewayError,
    ProviderRefusal,
    Tokens,
)

# A schema's name may hold only these, and at most 64 of them, in the json_schema format.
_NOT_A_NAME_CHARACTER = re.compile(r"[^A-Za-z0-9_-]")
_NAME_LENGTH = 64


def messages(request: CallRequest) -> list[dict[str, str]]:
    """Return the two messages of one call: the fixed prompt, then the input packet.

    There is no history: one system message and one user message (ADR-0023 D2).

    Args:
        request: One step's call.

    Returns:
        The system message holding the instructions and the user message holding the
        input packet, in that order.
    """
    return [
        {"role": "system", "content": request.instructions},
        {"role": "user", "content": request.input_packet},
    ]


def schema_name(schema_id: str) -> str:
    """Return a name for a schema that the json_schema format accepts.

    Args:
        schema_id: The output schema's ID.

    Returns:
        The ID with every other character turned into `_`, cut to its last 64.
    """
    return _NOT_A_NAME_CHARACTER.sub("_", schema_id)[-_NAME_LENGTH:] or "output"


def response_format(request: CallRequest) -> dict[str, object]:
    """Return the strict json_schema that the output must fit.

    Args:
        request: One step's call.

    Returns:
        The `response_format` of the body, with the output schema parsed from its text.

    Raises:
        GatewayError: The output schema text is not a JSON object. No request is sent.
    """
    try:
        schema = json.loads(request.output_schema_text)
    except json.JSONDecodeError:
        raise GatewayError(
            f"the output schema {request.output_schema} is not JSON; no request was sent"
        ) from None
    if not isinstance(schema, dict):
        raise GatewayError(
            f"the output schema {request.output_schema} is not an object; no request was sent"
        )
    return {
        "type": "json_schema",
        "json_schema": {
            "name": schema_name(request.output_schema),
            "strict": True,
            "schema": schema,
        },
    }


def parse(exchange: Exchange) -> dict[str, Any]:
    """Parse an answer as a JSON object, keeping every number exact (E-23).

    Args:
        exchange: The answer as received.

    Returns:
        The answer as a dictionary. Every decimal number in it is a `Decimal`.

    Raises:
        UnreadableAnswer: The answer is not JSON, or not a JSON object.
    """
    try:
        answer = json.loads(exchange.raw_answer, parse_float=Decimal)
    except json.JSONDecodeError:
        raise UnreadableAnswer("the answer is not JSON", exchange) from None
    if not isinstance(answer, dict):
        raise UnreadableAnswer("the answer is not a JSON object", exchange)
    return answer


def refuse_an_error(answer: dict[str, Any]) -> None:
    """Refuse an answer that reports an error in place of choices.

    Only the error's code is repeated, never its text, which could echo what was sent
    (E-76).

    Args:
        answer: The parsed answer.

    Raises:
        ProviderRefusal: The answer holds an error and no choices.
    """
    error = answer.get("error")
    if error is not None and not answer.get("choices"):
        code = error.get("code") if isinstance(error, dict) else None
        raise ProviderRefusal(f"the provider answered with an error (code {code})")


def content(answer: dict[str, Any], exchange: Exchange) -> str:
    """Return the model's output from the first choice, exactly as returned.

    Args:
        answer: The parsed answer.
        exchange: The answer as received, kept if it cannot be read.

    Returns:
        The text of the first choice's message.

    Raises:
        UnreadableAnswer: The answer has no choices, or its message is not an object or
            its content is not text.
        ProviderRefusal: The message has no content: the provider declined to answer.
    """
    choices = answer.get("choices")
    if not isinstance(choices, list) or not choices or not isinstance(choices[0], dict):
        raise UnreadableAnswer("the answer has no choices", exchange)
    message = choices[0].get("message")
    if not isinstance(message, dict):
        raise UnreadableAnswer("the first choice has no message", exchange)
    text = message.get("content")
    if text is None or text == "":
        reason = choices[0].get("finish_reason")
        raise ProviderRefusal(f"the answer has no content (finish reason {reason})")
    if not isinstance(text, str):
        raise UnreadableAnswer("the answer's content is not text", exchange)
    return text


def usage(answer: dict[str, Any], exchange: Exchange) -> dict[str, Any]:
    """Return the answer's usage block.

    Args:
        answer: The parsed answer.
        exchange: The answer as received, kept if it cannot be read.

    Returns:
        The usage block.

    Raises:
        UnreadableAnswer: The answer has no usage block.
    """
    block = answer.get("usage")
    if not isinstance(block, dict):
        raise UnreadableAnswer("the answer has no usage", exchange)
    return block


def count(block: dict[str, Any], name: str, exchange: Exchange) -> int:
    """Return one token count from a usage block.

    Args:
        block: A usage block, or a block of details inside one.
        name: The count's name.
        exchange: The answer as received, kept if it cannot be read.

    Returns:
        The count.

    Raises:
        UnreadableAnswer: The count is missing, or is not a whole number of zero or more.
    """
    value = block.get(name)
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise UnreadableAnswer(f"the answer's usage has no valid {name}", exchange)
    return value


def tokens(block: dict[str, Any], exchange: Exchange) -> Tokens:
    """Return the tokens a call used, read from its usage block.

    Args:
        block: The answer's usage block.
        exchange: The answer as received, kept if it cannot be read.

    Returns:
        Input tokens, the cached part of them (0 when the answer gives none), and output
        tokens.

    Raises:
        UnreadableAnswer: A count is missing or not valid.
    """
    details = block.get("prompt_tokens_details")
    cached = 0
    if isinstance(details, dict) and details.get("cached_tokens") is not None:
        cached = count(details, "cached_tokens", exchange)
    return Tokens(
        input=count(block, "prompt_tokens", exchange),
        cached_input=cached,
        output=count(block, "completion_tokens", exchange),
    )


def named(answer: dict[str, Any], field: str, exchange: Exchange) -> str:
    """Return a field of the answer that names something, such as its provider or model.

    Args:
        answer: The parsed answer.
        field: The field's name.
        exchange: The answer as received, kept if it cannot be read.

    Returns:
        The field's text.

    Raises:
        UnreadableAnswer: The field is missing, empty or not text.
    """
    value = answer.get(field)
    if not isinstance(value, str) or not value:
        raise UnreadableAnswer(f"the answer names no {field}", exchange)
    return value
