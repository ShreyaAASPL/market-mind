"""Unit tests: the parts of the two backends behind the model-call interface (ST-119; E-67).

The acceptance tests of ST-118 and ST-119 hold the stories' criteria. These hold what
the criteria do not name, one unit at a time, with no network at all (E-63): where a
part would send a request, the send is replaced.
"""

import dataclasses
from collections.abc import Callable
from datetime import UTC, date, datetime
from decimal import Decimal
from typing import Any, cast

import pytest

from recommender import common, completion, inference, transport
from recommender.langgraph import answer as langgraph_answer
from recommender.langgraph import gateway as langgraph_gateway
from recommender.langgraph import model_server, one_call_graph
from recommender.openrouter import answer as openrouter_answer
from recommender.openrouter import gateway as openrouter_gateway
from recommender.openrouter import http_client
from recommender.openrouter import request_body as openrouter_body

STARTED = datetime(2027, 1, 4, 9, 30, 0, tzinfo=UTC)
FINISHED = datetime(2027, 1, 4, 9, 30, 2, tzinfo=UTC)


def make_request(
    backend: inference.Backend, schema_text: str = '{"type": "object"}'
) -> inference.CallRequest:
    """Return a synthetic L-1 request pinned to a Model Version on `backend`."""
    pin = inference.ModelPin(
        model_version_id="mv-0001",
        backend=backend,
        model="maker/model-2026-01-01",
        endpoint="endpoint-a",
        cutoff_used=date(2026, 1, 1),
        precision=None,
    )
    return inference.CallRequest(
        step=inference.Step.L1_TRANSCRIBER,
        role=inference.Role.PRIMARY,
        prompt_version="l1-transcriber.v1",
        instructions="Copy the figures the schema asks for.",
        input_packet='{"document": "synthetic"}',
        input_schema="urn:synthetic:input:v1",
        output_schema="urn:synthetic:output:v1",
        output_schema_text=schema_text,
        model=pin,
    )


def make_exchange(raw: str = '{"figures": []}') -> common.Exchange:
    """Return a synthetic answer as received."""
    return common.Exchange(
        raw_answer=raw, answered_from="host-a:8000", started_at=STARTED, finished_at=FINISHED
    )


def make_result() -> inference.CallResult:
    """Return a synthetic result."""
    return inference.CallResult(
        raw_output='{"figures": []}',
        served_by=inference.ServedBy(provider="provider-a", endpoint="endpoint-a"),
        tokens=inference.Tokens(input=10, cached_input=0, output=5),
        cost_usd=Decimal("0.0001"),
        started_at=STARTED,
        finished_at=FINISHED,
    )


OPENROUTER = make_request(inference.Backend.OPENROUTER)
LANGGRAPH = make_request(inference.Backend.LANGGRAPH)


class Sent:
    """Stands in for the transport: records what would be posted and returns an answer."""

    def __init__(self) -> None:
        """Start with nothing sent."""
        self.calls: list[tuple[str, dict[str, object], dict[str, str]]] = []

    def __call__(
        self, url: str, body: dict[str, object], headers: dict[str, str]
    ) -> common.Exchange:
        """Record one post and return a synthetic answer."""
        self.calls.append((url, body, headers))
        return make_exchange()


# --- common -------------------------------------------------------------------------


def test_refusal_passes_a_request_for_the_same_backend() -> None:
    """The check returns quietly when the request names the gateway's own backend."""
    common.refuse_other_backend(OPENROUTER, inference.Backend.OPENROUTER)


def test_refusal_names_the_model_version_and_both_backends() -> None:
    """The refusal says which Model Version named which backend, for the step's log (E-46)."""
    with pytest.raises(inference.BackendMismatch) as refused:
        common.refuse_other_backend(OPENROUTER, inference.Backend.LANGGRAPH)
    message = str(refused.value)
    assert "mv-0001" in message
    assert "openrouter" in message
    assert "langgraph" in message


def test_an_exchange_is_frozen() -> None:
    """The answer as received cannot change before it is read (STRIDE T)."""
    exchange = make_exchange()
    name = dataclasses.fields(exchange)[0].name
    with pytest.raises(dataclasses.FrozenInstanceError):
        setattr(exchange, name, "{}")


def test_an_exchange_refuses_positional_arguments() -> None:
    """Fields are named at every call site, so the two times cannot be swapped unseen."""
    exchange: Any = common.Exchange
    with pytest.raises(TypeError):
        exchange('{"figures": []}', "host-a", STARTED, FINISHED)


def test_an_unreadable_answer_is_a_gateway_error_that_keeps_the_answer() -> None:
    """The step can log the answer of a call that could not be read (INV-025)."""
    exchange = make_exchange("not json")
    error = common.UnreadableAnswer("the answer is not JSON", exchange)
    assert isinstance(error, inference.GatewayError)
    assert error.exchange is exchange


# --- completion ---------------------------------------------------------------------


def test_a_schema_name_keeps_only_allowed_characters_and_the_last_64() -> None:
    """The json_schema format takes letters, digits, _ and - only, at most 64 of them."""
    assert completion.schema_name("urn:market-mind:out:v1") == "urn_market-mind_out_v1"
    long_id = "a" * 70 + "-end"
    assert completion.schema_name(long_id) == long_id[-64:]
    assert completion.schema_name("") == "output"


@pytest.mark.parametrize("text", ["not json", "[1, 2]"], ids=["not-json", "not-an-object"])
def test_an_output_schema_that_is_not_a_json_object_is_refused(text: str) -> None:
    """A step's broken schema stops the call before anything is sent."""
    with pytest.raises(inference.GatewayError, match="no request was sent"):
        completion.response_format(make_request(inference.Backend.OPENROUTER, text))


def test_numbers_in_an_answer_are_read_as_exact_decimals() -> None:
    """A cost is never a binary float, from the moment it is parsed (E-23)."""
    parsed = completion.parse(make_exchange('{"usage": {"cost": 0.1}}'))
    assert parsed["usage"]["cost"] == Decimal("0.1")


def test_cached_input_is_zero_when_the_answer_gives_none() -> None:
    """A server that reports no cache details is read as no cached input."""
    tokens = completion.tokens({"prompt_tokens": 5, "completion_tokens": 2}, make_exchange())
    assert tokens == inference.Tokens(input=5, cached_input=0, output=2)


@pytest.mark.parametrize("value", [True, -1, "5", 1.5], ids=["bool", "negative", "text", "float"])
def test_a_token_count_that_is_not_a_whole_number_is_unreadable(value: object) -> None:
    """A count must be a whole number of zero or more; anything else is refused, not fixed."""
    block = {"prompt_tokens": value, "completion_tokens": 2}
    with pytest.raises(common.UnreadableAnswer):
        completion.tokens(block, make_exchange())


def test_an_error_text_is_never_repeated_in_a_refusal() -> None:
    """Only the code is repeated, since the text could echo what was sent (E-76)."""
    answer = {"error": {"code": 401, "message": "bad key test-key-not-a-secret"}}
    with pytest.raises(inference.ProviderRefusal) as refused:
        completion.refuse_an_error(answer)
    assert "test-key" not in str(refused.value)
    assert "401" in str(refused.value)


# --- the OpenRouter cost ------------------------------------------------------------


def test_a_whole_number_cost_is_kept_as_a_decimal() -> None:
    """A cost of 0 is a decimal zero, not an integer."""
    cost = openrouter_answer.read_cost({"cost": 0}, make_exchange())
    assert cost == Decimal(0)
    assert isinstance(cost, Decimal)


@pytest.mark.parametrize("value", [None, True, -1, "0.1"], ids=["missing", "bool", "neg", "text"])
def test_a_cost_that_is_not_a_number_of_zero_or_more_is_unreadable(value: object) -> None:
    """A missing or odd cost is refused, never guessed from list prices."""
    with pytest.raises(common.UnreadableAnswer):
        openrouter_answer.read_cost({"cost": value}, make_exchange())


def test_the_langgraph_cost_is_zero() -> None:
    """Our own hosts charge nothing per call (ADR-0023 D8)."""
    assert langgraph_answer.COST_PER_CALL.is_zero()


# --- transport ----------------------------------------------------------------------


@pytest.mark.parametrize(
    ("url", "host"),
    [
        ("https://openrouter.ai/api/v1/chat/completions", "openrouter.ai"),
        ("http://127.0.0.1:8000/v1/chat/completions", "127.0.0.1:8000"),
        ("http://user:secret@host-a:9000/v1", "host-a:9000"),
    ],
    ids=["no-port", "port", "credentials"],
)
def test_the_host_of_an_address_leaves_out_credentials(url: str, host: str) -> None:
    """Who answered is the host and port only, never a user name or password."""
    assert transport.host_of(url) == host


@pytest.mark.parametrize(
    ("status", "error"),
    [
        (400, inference.ProviderRefusal),
        (401, inference.ProviderRefusal),
        (402, inference.ProviderRefusal),
        (403, inference.ProviderRefusal),
        (404, inference.ProviderRefusal),
        (408, inference.TransportError),
        (429, inference.TransportError),
        (500, inference.TransportError),
        (503, inference.TransportError),
    ],
)
def test_each_status_maps_to_one_interface_error(status: int, error: type[Exception]) -> None:
    """A 4xx is a refusal, except a timeout or a rate limit, which may be retried (E-45)."""
    assert type(transport.error_for_status(status, "host-a")) is error


def test_an_address_that_is_not_http_is_refused_before_anything_is_sent(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A file or other scheme is never opened."""

    def refuse(*args: object, **kwargs: object) -> None:
        pytest.fail("nothing may be sent")

    monkeypatch.setattr(transport, "urlopen", refuse)
    with pytest.raises(inference.GatewayError, match="not http or https"):
        transport.post_json("file:///etc/passwd", {}, {})


def test_a_failed_connection_is_a_transport_error_without_the_headers(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A refused connection may be retried by the step, and the error holds no key."""

    def fail(*args: object, **kwargs: object) -> None:
        raise ConnectionRefusedError("refused")

    monkeypatch.setattr(transport, "urlopen", fail)
    with pytest.raises(inference.TransportError) as failed:
        transport.post_json(
            "http://127.0.0.1:9/v1", {}, {"Authorization": "Bearer test-key-not-a-secret"}
        )
    assert "test-key" not in str(failed.value)


# --- the two clients ----------------------------------------------------------------


def test_openrouter_uses_its_own_address_when_none_is_set(monkeypatch: pytest.MonkeyPatch) -> None:
    """An empty LLM_BASE_URL means OpenRouter's own address."""
    sent = Sent()
    monkeypatch.setattr(http_client, "post_json", sent)
    monkeypatch.setenv("LLM_API_KEY", "test-key-not-a-secret")
    monkeypatch.setenv("LLM_BASE_URL", "")
    http_client.post({})
    assert sent.calls[0][0] == "https://openrouter.ai/api/v1/chat/completions"


def test_a_trailing_slash_in_an_address_is_not_doubled(monkeypatch: pytest.MonkeyPatch) -> None:
    """The path is joined once, whatever the variable ends with."""
    sent = Sent()
    monkeypatch.setattr(model_server, "post_json", sent)
    monkeypatch.setenv("LLM_SELF_HOSTED_BASE_URL", "http://host-a:8000/v1/")
    monkeypatch.delenv("LLM_SELF_HOSTED_API_KEY", raising=False)
    model_server.complete(LANGGRAPH)
    assert sent.calls[0][0] == "http://host-a:8000/v1/chat/completions"


@pytest.mark.parametrize(("key", "header"), [("", False), ("test-key-not-a-secret", True)])
def test_the_model_server_key_is_sent_only_when_set(
    monkeypatch: pytest.MonkeyPatch, key: str, header: bool
) -> None:
    """A server that asks for no key gets no Authorization header."""
    sent = Sent()
    monkeypatch.setattr(model_server, "post_json", sent)
    monkeypatch.setenv("LLM_SELF_HOSTED_BASE_URL", "http://host-a:8000/v1")
    monkeypatch.setenv("LLM_SELF_HOSTED_API_KEY", key)
    model_server.complete(LANGGRAPH)
    assert ("Authorization" in sent.calls[0][2]) is header


def test_the_langgraph_body_is_built_from_the_request(monkeypatch: pytest.MonkeyPatch) -> None:
    """The model server is sent the body its request_body builds, and nothing else."""
    sent = Sent()
    monkeypatch.setattr(model_server, "post_json", sent)
    monkeypatch.setenv("LLM_SELF_HOSTED_BASE_URL", "http://host-a:8000/v1")
    model_server.complete(LANGGRAPH)
    body = sent.calls[0][1]
    assert body["model"] == "maker/model-2026-01-01"
    assert "provider" not in body


def test_the_openrouter_body_pins_the_endpoint_from_the_pin() -> None:
    """The one provider OpenRouter may route to is the pin's endpoint (ADR-0022 D9)."""
    body = openrouter_body.build(OPENROUTER)
    assert body["provider"] == {
        "only": ["endpoint-a"],
        "allow_fallbacks": False,
        "require_parameters": True,
        "zdr": True,
        "data_collection": "deny",
    }


# --- the gateways -------------------------------------------------------------------


def test_openrouter_gateway_runs_build_post_read_in_order(monkeypatch: pytest.MonkeyPatch) -> None:
    """The gateway builds the body, posts it, reads the answer and returns that result."""
    seen: list[str] = []
    body: dict[str, object] = {"model": "maker/model-2026-01-01"}
    exchange = make_exchange()
    result = make_result()

    def build(request: inference.CallRequest) -> dict[str, object]:
        seen.append("build")
        assert request is OPENROUTER
        return body

    def post(sent: dict[str, object]) -> common.Exchange:
        seen.append("post")
        assert sent is body
        return exchange

    def read(received: common.Exchange) -> inference.CallResult:
        seen.append("read")
        assert received is exchange
        return result

    monkeypatch.setattr(openrouter_body, "build", build)
    monkeypatch.setattr(http_client, "post", post)
    monkeypatch.setattr(openrouter_answer, "read", read)

    assert openrouter_gateway.OpenRouterGateway().call(OPENROUTER) is result
    assert seen == ["build", "post", "read"]


def test_langgraph_gateway_runs_the_model_server_as_its_one_node(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The gateway gives the LangGraph wrapper the model server as its node, then reads."""
    nodes: list[object] = []
    exchange = make_exchange()
    result = make_result()

    def run_one_call(request: inference.CallRequest, node: object) -> common.Exchange:
        assert request is LANGGRAPH
        nodes.append(node)
        return exchange

    def read(received: common.Exchange) -> inference.CallResult:
        assert received is exchange
        return result

    monkeypatch.setattr(one_call_graph, "run_one_call", run_one_call)
    monkeypatch.setattr(langgraph_answer, "read", read)

    assert langgraph_gateway.LangGraphGateway().call(LANGGRAPH) is result
    assert nodes == [model_server.complete]


# --- the LangGraph wrapper (needs LangGraph to load; see state.md gap 32) ------------


def test_a_graph_that_ends_without_an_answer_is_a_gateway_error() -> None:
    """A node that returns something other than an answer is refused, not passed on."""

    def no_answer(request: inference.CallRequest) -> object:
        return None

    node = cast("Callable[[inference.CallRequest], common.Exchange]", no_answer)
    with pytest.raises(inference.GatewayError, match="without an answer"):
        one_call_graph.run_one_call(LANGGRAPH, node)
