"""Acceptance tests for ST-119 that need a stand-in server: criteria 5 to 10 (ADR-0023 D8).

One test per Given / When / Then line of the story, in the story's order (E-61). Criteria 1
to 4 and 11 to 14 are in `tests/recommender/acceptance/test_st119_backends.py`. They were
written from the story and ADR-0023 by a session that did not write the code (E-60).

ADR-0024 moved the code from `mm_generation.recommender.backends` to the package
`recommender`, the folder `recommender/` at the repository root, and renamed the second
Backend value from `self_hosted` to `langgraph`. These tests were changed for the new names
by a session that did not write the code (E-60). The LangGraph backend's calls run through
its LangGraph graph, so its cases need LangGraph to load.

Each test starts its own stand-in on 127.0.0.1, port 0: a standard-library HTTP server in a
thread that records each request and sends the answer the test sets. The code is pointed at
it only through the variables the story names. Name lookups for any host but 127.0.0.1 are
refused and fail the test, so nothing reaches OpenRouter or any other host (E-63). Every
value is synthetic; the keys are obvious fakes.

The answers imitate an OpenAI-compatible chat completion. OpenRouter's carries `provider`
and `usage.cost`; the LangGraph backend's model server's carries neither. The content holds
odd spacing and a non-ASCII character, and the cost has more digits than a float keeps, so
"exactly as returned" and "an equal Decimal" are tested, not assumed.
"""

import json
import socket
import threading
from collections.abc import Callable, Iterator
from dataclasses import dataclass, fields, is_dataclass
from datetime import date, timedelta
from decimal import Decimal
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, cast

import pytest

from recommender import inference
from recommender.common import Exchange, UnreadableAnswer
from recommender.switch import gateway_for

from .served import HOST, free_port

_OPENROUTER = inference.Backend.OPENROUTER
_LANGGRAPH = inference.Backend.LANGGRAPH
_BACKEND_VALUES = list(inference.Backend)
_BACKEND_IDS = [member.value for member in inference.Backend]

# The four variables of the story's Notes, by name only (E-72, E-76).
_LLM_VARIABLES = (
    "LLM_API_KEY",
    "LLM_BASE_URL",
    "LLM_SELF_HOSTED_BASE_URL",
    "LLM_SELF_HOSTED_API_KEY",
)

# LangGraph's tracing would send runs to a host; a proxy would carry a loopback call away.
_TRACING_VARIABLES = (
    "LANGSMITH_TRACING",
    "LANGSMITH_TRACING_V2",
    "LANGCHAIN_TRACING",
    "LANGCHAIN_TRACING_V2",
)
_PROXY_VARIABLES = (
    "HTTP_PROXY",
    "HTTPS_PROXY",
    "ALL_PROXY",
    "http_proxy",
    "https_proxy",
    "all_proxy",
)

_OPENROUTER_KEY = "test-key-not-a-secret"
_SELF_HOSTED_KEY = "test-self-hosted-key-not-a-secret"

# The base addresses keep a path, as .env.example writes them: OpenRouter's `/api/v1`, and an
# OpenAI-compatible server's `/v1`. The call goes to `chat/completions` under that path.
_BASE_PATHS = {_OPENROUTER: "/api/v1", _LANGGRAPH: "/v1"}

_CONTENT = '{ "figures" : ["kept as sent — spacing  and all"] }\n'
_PROVIDER = "ProviderA"
_SERVED_MODEL = "served/model-2026-10-01-awq"
_TOKENS = inference.Tokens(input=120, cached_input=20, output=30)
_COST_TEXT = "0.002178912345678901234"
_COST_MARK = "__cost__"
_NOT_JSON = "<html><body>synthetic upstream page — not JSON</body></html>\n".encode()

_LOOPBACK_ONLY = "synthetic: this test reaches only 127.0.0.1"
_STOP_SECONDS = 5.0
_POLL_SECONDS = 0.05

# Criterion 8: three refusal statuses, an error in a 200, and a message with no content.
_REFUSALS = ["400", "401", "403", "200-error", "200-content-null", "200-content-missing"]

# Criterion 9: a body that is not JSON, no choices (absent or empty), no usage.
_UNREADABLE = ["not-json", "no-choices", "empty-choices", "no-usage"]


@dataclass(frozen=True, slots=True)
class _Received:
    """One request as the stand-in received it. Header names are lower-cased."""

    method: str
    path: str
    headers: dict[str, str]
    body: bytes


@dataclass(frozen=True, slots=True)
class _Answer:
    """What the stand-in sends back to every request: a status, a body and its type."""

    status: int
    body: bytes
    content_type: str = "application/json"


class _StandInHandler(BaseHTTPRequestHandler):
    """Records each request on its stand-in, then sends the stand-in's answer."""

    def do_POST(self) -> None:
        """Record and answer a POST."""
        self._record_and_answer()

    def do_GET(self) -> None:
        """Record and answer a GET, so a request of the wrong method is counted too."""
        self._record_and_answer()

    def log_message(self, format: str, *args: object) -> None:
        """Write nothing: the stand-in records what the tests read."""

    def _record_and_answer(self) -> None:
        """Read the whole request, record it, then send the answer the test set."""
        stand_in = cast("_StandIn", self.server)
        length = int(self.headers.get("Content-Length") or 0)
        received = _Received(
            method=self.command,
            path=self.path,
            headers={name.lower(): value for name, value in self.headers.items()},
            body=self.rfile.read(length),
        )
        with stand_in.lock:
            stand_in.received.append(received)
            answer = stand_in.answer
        self.send_response(answer.status)
        self.send_header("Content-Type", answer.content_type)
        self.send_header("Content-Length", str(len(answer.body)))
        self.end_headers()
        self.wfile.write(answer.body)


class _StandIn(ThreadingHTTPServer):
    """A stand-in model server on 127.0.0.1 that records requests and sends one set answer."""

    def __init__(self) -> None:
        """Listen on a free port of 127.0.0.1, with nothing received and an empty answer set."""
        super().__init__((HOST, 0), _StandInHandler)
        self.lock = threading.Lock()
        self.received: list[_Received] = []
        self.answer = _Answer(HTTPStatus.OK, b"{}")

    @property
    def port(self) -> int:
        """Return the port the stand-in listens on."""
        return int(self.server_address[1])


@pytest.fixture(autouse=True)
def _clean_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    """Remove the LLM, tracing and proxy variables, and keep 127.0.0.1 off any proxy."""
    for name in (*_LLM_VARIABLES, *_TRACING_VARIABLES, *_PROXY_VARIABLES):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("NO_PROXY", HOST)


@pytest.fixture(autouse=True)
def _loopback_only(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """Refuse a name lookup for any host but 127.0.0.1, and fail the test if one was tried."""
    refused: list[str] = []
    original: Callable[..., object] = socket.getaddrinfo

    def resolve_loopback_only(host: object, *args: object, **kwargs: object) -> object:
        """Resolve 127.0.0.1 as usual; record and refuse any other host."""
        if host != HOST:
            refused.append(repr(host))
            raise OSError(_LOOPBACK_ONLY)
        return original(host, *args, **kwargs)

    monkeypatch.setattr(socket, "getaddrinfo", resolve_loopback_only)
    yield
    assert refused == [], "a test tried to reach a host other than 127.0.0.1"


@pytest.fixture
def stand_in() -> Iterator[_StandIn]:
    """Run a stand-in in a thread for one test, then stop it and free its port."""
    server = _StandIn()
    thread = threading.Thread(
        target=server.serve_forever, kwargs={"poll_interval": _POLL_SECONDS}, daemon=True
    )
    thread.start()
    try:
        yield server
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=_STOP_SECONDS)


@pytest.fixture
def connections(monkeypatch: pytest.MonkeyPatch) -> list[object]:
    """Record the address of every connection a socket opens during one test."""
    addresses: list[object] = []
    original = socket.socket.connect

    def counting_connect(sock: socket.socket, address: tuple[str, int]) -> None:
        """Record the address, then connect as usual."""
        addresses.append(address)
        original(sock, address)

    monkeypatch.setattr(socket.socket, "connect", counting_connect)
    return addresses


def _pin(backend: inference.Backend) -> inference.ModelPin:
    """Build a synthetic Model Version pinned to the given backend."""
    hosted = backend is _OPENROUTER
    return inference.ModelPin(
        model_version_id=f"mv-synthetic-{backend.value}",
        backend=backend,
        model="maker/model-2026-10-01",
        endpoint="provider-a" if hosted else "host-a",
        cutoff_used=date(2026, 6, 30),
        precision=None if hosted else "bf16",
    )


def _request(backend: inference.Backend) -> inference.CallRequest:
    """Build a synthetic request for one L-1 call, pinned to a Model Version on the backend."""
    return inference.CallRequest(
        step=inference.Step.L1_TRANSCRIBER,
        role=inference.Role.PRIMARY,
        prompt_version="l1-transcriber.v1",
        instructions="Copy the figures the schema asks for from the packet.",
        input_packet='{"document": "synthetic text"}',
        input_schema="urn:market-mind:recommender:synthetic:input:v1",
        output_schema="urn:market-mind:recommender:synthetic:output:v1",
        output_schema_text='{"type": "object"}',
        model=_pin(backend),
    )


def _call(backend: inference.Backend) -> inference.CallResult:
    """Make one call through the gateway for the backend, as a step would."""
    return gateway_for(_pin(backend)).call(_request(backend))


def _point_at(monkeypatch: pytest.MonkeyPatch, backend: inference.Backend, port: int) -> None:
    """Name the address on 127.0.0.1 for the backend's gateway; OpenRouter's gets its key too."""
    base_url = f"http://{HOST}:{port}{_BASE_PATHS[backend]}"
    if backend is _OPENROUTER:
        monkeypatch.setenv("LLM_BASE_URL", base_url)
        monkeypatch.setenv("LLM_API_KEY", _OPENROUTER_KEY)
    else:
        monkeypatch.setenv("LLM_SELF_HOSTED_BASE_URL", base_url)


def _completion(backend: inference.Backend) -> dict[str, Any]:
    """Build a chat completion as the backend's server answers one; OpenRouter's names more."""
    usage: dict[str, Any] = {
        "prompt_tokens": _TOKENS.input,
        "completion_tokens": _TOKENS.output,
        "total_tokens": _TOKENS.input + _TOKENS.output,
        "prompt_tokens_details": {"cached_tokens": _TOKENS.cached_input},
    }
    answer: dict[str, Any] = {
        "id": "gen-1",
        "object": "chat.completion",
        "model": _SERVED_MODEL if backend is _LANGGRAPH else "maker/model-2026-10-01",
        "choices": [
            {
                "index": 0,
                "finish_reason": "stop",
                "message": {"role": "assistant", "content": _CONTENT},
            }
        ],
        "usage": usage,
    }
    if backend is _OPENROUTER:
        answer["provider"] = _PROVIDER
        usage["cost"] = _COST_MARK
    return answer


def _json_answer(status: int, answer: dict[str, Any]) -> _Answer:
    """Write the answer as a server might: indented UTF-8 JSON, the cost exactly as written."""
    text = json.dumps(answer, indent=1, ensure_ascii=False) + "\n"
    return _Answer(status, text.replace(f'"{_COST_MARK}"', _COST_TEXT).encode())


def _error(code: int, message: str) -> dict[str, Any]:
    """Build an error answer in OpenRouter's shape, with no choices and no usage."""
    return {"error": {"code": code, "message": f"synthetic: {message}"}}


def _refusal(kind: str, backend: inference.Backend) -> _Answer:
    """Build one of criterion 8's refusals for the backend."""
    if kind.isdigit():
        return _json_answer(int(kind), _error(int(kind), "the request was refused"))
    if kind == "200-error":
        return _json_answer(HTTPStatus.OK, _error(HTTPStatus.FORBIDDEN, "the provider declined"))
    answer = _completion(backend)
    message = answer["choices"][0]["message"]
    if kind == "200-content-null":
        message["content"] = None
    else:
        del message["content"]
    return _json_answer(HTTPStatus.OK, answer)


def _unreadable(kind: str, backend: inference.Backend) -> _Answer:
    """Build one of criterion 9's unreadable answers for the backend."""
    if kind == "not-json":
        return _Answer(HTTPStatus.OK, _NOT_JSON, "text/html; charset=utf-8")
    answer = _completion(backend)
    if kind == "no-choices":
        del answer["choices"]
    elif kind == "empty-choices":
        answer["choices"] = []
    else:
        del answer["usage"]
    return _json_answer(HTTPStatus.OK, answer)


def _exchanges_on(error: BaseException) -> list[Exchange]:
    """Return every Exchange the error carries, in its arguments or as an attribute."""
    found: list[Exchange] = [arg for arg in error.args if isinstance(arg, Exchange)]
    for name in dir(error):
        value = getattr(error, name, None)
        if isinstance(value, Exchange) and not any(value is seen for seen in found):
            found.append(value)
    return found


def _keeps(exchange: Exchange, body: bytes) -> bool:
    """Return whether a field of the exchange is the body exactly, as bytes or as UTF-8 text."""
    if is_dataclass(exchange):
        values = [getattr(exchange, field.name) for field in fields(exchange)]
    else:
        values = list(vars(exchange).values())
    return any(value in (body, body.decode()) for value in values)


def _error_messages(error: BaseException) -> list[str]:
    """Return every message of the error and of each error chained to it.

    A message is the error's str and repr, each argument as text, and each note.
    """
    texts: list[str] = []
    pending: list[BaseException] = [error]
    seen: list[BaseException] = []
    while pending:
        current = pending.pop()
        if any(current is earlier for earlier in seen):
            continue
        seen.append(current)
        texts.extend([str(current), repr(current), *map(str, current.args)])
        texts.extend(getattr(current, "__notes__", []))
        links = (current.__cause__, current.__context__)
        pending.extend(link for link in links if link is not None)
    return texts


def test_05_an_openrouter_call_posts_once_and_reads_who_served_it_tokens_and_cost(
    stand_in: _StandIn, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Given a stand-in for OpenRouter that answers 200, one call gives a full result.

    Readings: "reaches chat/completions" is the path `chat/completions` under LLM_BASE_URL's
    own path. "The key as a bearer token" is `Authorization: Bearer <LLM_API_KEY>`. "The host
    and port that answered" is the result's endpoint, written `127.0.0.1:<port>`; the provider
    is the one the answer names, which differs from the pin's tag, so it cannot come from
    the request. "The tokens of its usage with the cached input": input is `prompt_tokens`,
    cached input `prompt_tokens_details.cached_tokens`, output `completion_tokens`. "An
    equal Decimal" equals the cost as the answer writes it, digit for digit (E-23). "UTC
    times" have a zero UTC offset.
    """
    stand_in.answer = _json_answer(HTTPStatus.OK, _completion(_OPENROUTER))
    _point_at(monkeypatch, _OPENROUTER, stand_in.port)

    result = _call(_OPENROUTER)

    received = [(request.method, request.path) for request in stand_in.received]
    assert received == [("POST", "/api/v1/chat/completions")]
    assert stand_in.received[0].headers.get("authorization") == f"Bearer {_OPENROUTER_KEY}"
    assert result.raw_output == _CONTENT
    assert result.served_by == inference.ServedBy(
        provider=_PROVIDER, endpoint=f"{HOST}:{stand_in.port}"
    )
    assert result.tokens == _TOKENS
    assert isinstance(result.cost_usd, Decimal)
    assert result.cost_usd == Decimal(_COST_TEXT)
    assert result.started_at.utcoffset() == timedelta(0)
    assert result.finished_at.utcoffset() == timedelta(0)
    assert result.started_at <= result.finished_at


@pytest.mark.parametrize(
    "key", [_SELF_HOSTED_KEY, None, ""], ids=["key-set", "key-unset", "key-empty"]
)
def test_06_a_langgraph_call_posts_once_and_reads_the_model_host_tokens_and_no_cost(
    key: str | None, stand_in: _StandIn, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Given an OpenAI-compatible stand-in that answers 200, one call gives a full result.

    Readings: as in criterion 5 for the path, the content, the endpoint and the tokens. "Set"
    means set to a value that is not empty: .env.example says to leave the variable empty when
    the server asks for no key, so an empty one sends no `Authorization` header. LLM_API_KEY,
    OpenRouter's key, is set throughout, so a client that sent it to our own host would fail.
    The provider is the model the answer names, which differs from the pin's model. "A cost
    of zero" is a Decimal equal to 0.
    """
    stand_in.answer = _json_answer(HTTPStatus.OK, _completion(_LANGGRAPH))
    _point_at(monkeypatch, _LANGGRAPH, stand_in.port)
    monkeypatch.setenv("LLM_API_KEY", _OPENROUTER_KEY)
    if key is not None:
        monkeypatch.setenv("LLM_SELF_HOSTED_API_KEY", key)

    result = _call(_LANGGRAPH)

    received = [(request.method, request.path) for request in stand_in.received]
    assert received == [("POST", "/v1/chat/completions")]
    expected_authorization = f"Bearer {key}" if key else None
    assert stand_in.received[0].headers.get("authorization") == expected_authorization
    assert result.raw_output == _CONTENT
    assert result.served_by == inference.ServedBy(
        provider=_SERVED_MODEL, endpoint=f"{HOST}:{stand_in.port}"
    )
    assert result.tokens == _TOKENS
    assert isinstance(result.cost_usd, Decimal)
    assert result.cost_usd == Decimal(0)


@pytest.mark.parametrize("backend", _BACKEND_VALUES, ids=_BACKEND_IDS)
@pytest.mark.parametrize(
    "status", [408, 429, 500, None], ids=["408", "429", "500", "nothing-listens"]
)
def test_07_a_call_that_does_not_complete_raises_transport_error_after_one_request(
    backend: inference.Backend,
    status: int | None,
    stand_in: _StandIn,
    connections: list[object],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Given 408, 429, 500 or a port where nothing listens, either gateway raises TransportError.

    Readings: "at most one request was sent" is at most one connection to the address named,
    so a retry fails the test. When the stand-in answers, its one recorded request shows the
    error came from its answer. A port where nothing listens is one the operating system
    gave, then freed.
    """
    if status is None:
        port = free_port()
    else:
        stand_in.answer = _json_answer(status, _error(status, "the call did not complete"))
        port = stand_in.port
    _point_at(monkeypatch, backend, port)

    with pytest.raises(inference.TransportError):
        _call(backend)

    assert len([address for address in connections if address == (HOST, port)]) <= 1
    assert len(stand_in.received) == (0 if status is None else 1)


@pytest.mark.parametrize("backend", _BACKEND_VALUES, ids=_BACKEND_IDS)
@pytest.mark.parametrize("kind", _REFUSALS)
def test_08_a_refused_call_raises_provider_refusal(
    backend: inference.Backend, kind: str, stand_in: _StandIn, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Given 400, 401 or 403, an error in a 200, or no content, either gateway refuses.

    Readings: "200 with an error and no choices" is OpenRouter's error shape alone, with no
    usage either: the error decides it, whatever else is missing. "A message that has no
    content" is a message whose content is null, or which has no content field.
    """
    stand_in.answer = _refusal(kind, backend)
    _point_at(monkeypatch, backend, stand_in.port)

    with pytest.raises(inference.ProviderRefusal):
        _call(backend)


@pytest.mark.parametrize("backend", _BACKEND_VALUES, ids=_BACKEND_IDS)
@pytest.mark.parametrize("kind", _UNREADABLE)
def test_09_an_unreadable_answer_raises_unreadable_answer_with_the_answer_kept(
    backend: inference.Backend, kind: str, stand_in: _StandIn, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Given a 200 that is not JSON, or has no choices or no usage, UnreadableAnswer is raised.

    Readings: "no choices" is a missing `choices` field or an empty list. "Carries the answer
    exactly as received" is an Exchange (the story's Notes: UnreadableAnswer is "a
    GatewayError with the exchange as received"), held by the error as an argument or an
    attribute, with a field equal to the body sent, byte for byte or as its UTF-8 text. The
    JSON bodies are indented and hold a non-ASCII character, so a body parsed and written
    again does not match.
    """
    answer = _unreadable(kind, backend)
    stand_in.answer = answer
    _point_at(monkeypatch, backend, stand_in.port)

    with pytest.raises(UnreadableAnswer) as caught:
        _call(backend)

    assert isinstance(caught.value, inference.GatewayError)
    exchanges = _exchanges_on(caught.value)
    assert exchanges
    assert any(_keeps(exchange, answer.body) for exchange in exchanges)


_KEY_REFUSALS = {
    "401": _json_answer(HTTPStatus.UNAUTHORIZED, _error(HTTPStatus.UNAUTHORIZED, "no such key")),
    "403": _json_answer(HTTPStatus.FORBIDDEN, _error(HTTPStatus.FORBIDDEN, "key not allowed")),
    "401-echoes-the-key": _json_answer(
        HTTPStatus.UNAUTHORIZED,
        _error(HTTPStatus.UNAUTHORIZED, f"Bearer {_OPENROUTER_KEY} is not a valid key"),
    ),
}


@pytest.mark.parametrize("kind", list(_KEY_REFUSALS))
def test_10_a_refused_openrouter_call_puts_the_key_in_no_error_message(
    kind: str, stand_in: _StandIn, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Given LLM_API_KEY set and a stand-in that refuses, the key is in no error message.

    Readings: "no error message" covers the raised error and every error chained to it, as
    each one's text, repr, arguments and notes. "A stand-in that refuses" includes one whose
    refusal quotes the key back, as some servers do, so the key must be kept out even of
    a message that repeats the answer (ADR-0023, STRIDE I: "never put in an error").
    """
    stand_in.answer = _KEY_REFUSALS[kind]
    _point_at(monkeypatch, _OPENROUTER, stand_in.port)

    with pytest.raises(inference.GatewayError) as caught:
        _call(_OPENROUTER)

    assert len(stand_in.received) == 1
    leaking = [text for text in _error_messages(caught.value) if _OPENROUTER_KEY in text]
    assert leaking == []
