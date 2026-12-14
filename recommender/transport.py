"""post_json(): one POST of a JSON body, for either backend (ADR-0023 D8).

The only module under `recommender` that touches the network or the clock (E-14). It sends
one request with a fixed timeout and never retries: the step owns retries (E-45). It
reads no environment variable; the caller passes the address and the headers.

A failure becomes one of the interface's errors:

    HTTP 408, 429, 5xx, no answer, a broken connection   TransportError (the step may retry)
    any other HTTP 4xx                                    ProviderRefusal (not retried)
    an address that is not http or https                 GatewayError (nothing is sent)

An error's text holds the host and the status, never a header or the answer's body,
which could echo the key (E-76).
"""

# TB-2: the one place where a request leaves for a model and its answer comes back (E-112).

import json
from datetime import UTC, datetime
from http.client import HTTPException
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

from recommender.common import Exchange
from recommender.inference import GatewayError, ProviderRefusal, TransportError

# How long one call may take before it counts as a failed transport. An operating
# limit, not a rule about outputs. The longest call of the 2026-12-13 run took 16 s.
TIMEOUT_SECONDS = 300

_SCHEMES = frozenset({"http", "https"})
_RETRYABLE = frozenset({408, 429})
_CLIENT_ERRORS = range(400, 500)


def host_of(url: str) -> str:
    """Return the host of an address, with its port if the address names one.

    Any user name or password in the address is left out.

    Args:
        url: An http or https address.

    Returns:
        Such as `openrouter.ai` or `127.0.0.1:8000`.
    """
    parts = urlsplit(url)
    host = parts.hostname or ""
    return f"{host}:{parts.port}" if parts.port is not None else host


def error_for_status(status: int, host: str) -> GatewayError:
    """Return the interface's error for an HTTP status that is not a success.

    Args:
        status: The HTTP status the server answered with.
        host: The host that answered.

    Returns:
        `ProviderRefusal` for a 4xx other than 408 and 429; `TransportError` otherwise.
    """
    if status in _CLIENT_ERRORS and status not in _RETRYABLE:
        return ProviderRefusal(f"{host} declined the call: HTTP {status}")
    return TransportError(f"{host} did not complete the call: HTTP {status}")


def post_json(url: str, body: dict[str, object], headers: dict[str, str]) -> Exchange:
    """Send one JSON body by POST and return the answer exactly as received.

    Args:
        url: The full http or https address to post to.
        body: The JSON body.
        headers: Extra headers, such as the key. Never logged or put in an error.

    Returns:
        The answer's text, decoded as UTF-8 (a byte that is not UTF-8 is replaced), the
        host that answered, and when the call started and finished.

    Raises:
        GatewayError: The address is not http or https. Nothing is sent.
        TransportError: The call did not complete, or the server answered 408, 429 or 5xx.
        ProviderRefusal: The server answered with any other 4xx.
    """
    if urlsplit(url).scheme not in _SCHEMES:
        raise GatewayError("the model's address is not http or https; nothing was sent")
    host = host_of(url)
    request = Request(  # noqa: S310 - the scheme is checked to be http or https above
        url,
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json", **headers},
        method="POST",
    )
    started_at = datetime.now(UTC)
    try:
        with urlopen(request, timeout=TIMEOUT_SECONDS) as response:  # noqa: S310 - as above
            raw = response.read()
            answered_from = host_of(response.geturl())
    except HTTPError as error:
        raise error_for_status(error.code, host) from None
    # URLError, a timeout and a refused connection are all kinds of OSError.
    except (HTTPException, OSError) as error:
        raise TransportError(f"{host} did not complete the call: {type(error).__name__}") from None
    finished_at = datetime.now(UTC)
    return Exchange(
        raw_answer=raw.decode("utf-8", errors="replace"),
        answered_from=answered_from,
        started_at=started_at,
        finished_at=finished_at,
    )
