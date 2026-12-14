"""Unit tests: the stub backends behind the model-call interface (ST-118; E-67).

The acceptance tests of ST-118 hold the story's criteria. These hold what the criteria do
not name: every stub part fails closed, each gateway runs its parts in order, the
self-hosted gateway hands the model server to the LangGraph wrapper as its one node, and
the answer as received is frozen.
"""

import dataclasses
from collections.abc import Callable
from datetime import UTC, date, datetime
from decimal import Decimal
from typing import Any

import pytest

from mm_generation.recommender import inference
from mm_generation.recommender.backends import common
from mm_generation.recommender.backends.openrouter import answer as openrouter_answer
from mm_generation.recommender.backends.openrouter import gateway as openrouter_gateway
from mm_generation.recommender.backends.openrouter import http_client, request_body
from mm_generation.recommender.backends.self_hosted import answer as self_hosted_answer
from mm_generation.recommender.backends.self_hosted import gateway as self_hosted_gateway
from mm_generation.recommender.backends.self_hosted import langgraph_wrapper, model_server

STARTED = datetime(2027, 1, 4, 9, 30, 0, tzinfo=UTC)
FINISHED = datetime(2027, 1, 4, 9, 30, 2, tzinfo=UTC)


def make_request(backend: inference.Backend) -> inference.CallRequest:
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
        output_schema_text='{"type": "object"}',
        model=pin,
    )


def make_exchange() -> common.Exchange:
    """Return a synthetic answer as received."""
    return common.Exchange(raw_answer='{"figures": []}', started_at=STARTED, finished_at=FINISHED)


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
SELF_HOSTED = make_request(inference.Backend.SELF_HOSTED)

STUB_PARTS: list[tuple[str, Callable[[], object]]] = [
    ("openrouter.request_body.build", lambda: request_body.build(OPENROUTER)),
    ("openrouter.http_client.post", lambda: http_client.post({})),
    ("openrouter.answer.read", lambda: openrouter_answer.read(make_exchange())),
    (
        "self_hosted.langgraph_wrapper.run_one_call",
        lambda: langgraph_wrapper.run_one_call(SELF_HOSTED, model_server.complete),
    ),
    ("self_hosted.model_server.complete", lambda: model_server.complete(SELF_HOSTED)),
    ("self_hosted.answer.read", lambda: self_hosted_answer.read(make_exchange())),
]


@pytest.mark.parametrize("part", [p for _, p in STUB_PARTS], ids=[n for n, _ in STUB_PARTS])
def test_every_stub_part_fails_closed(part: Callable[[], object]) -> None:
    """A stub part raises and names its story, so nothing fake reaches a step (ADR-0023 D7)."""
    with pytest.raises(NotImplementedError, match=r"stub \(ST-118\)"):
        part()


def test_refusal_passes_a_request_for_the_same_backend() -> None:
    """The check returns quietly when the request names the gateway's own backend."""
    common.refuse_other_backend(OPENROUTER, inference.Backend.OPENROUTER)


def test_refusal_names_the_model_version_and_both_backends() -> None:
    """The refusal says which Model Version named which backend, for the step's log (E-46)."""
    with pytest.raises(inference.BackendMismatch) as refused:
        common.refuse_other_backend(OPENROUTER, inference.Backend.SELF_HOSTED)
    message = str(refused.value)
    assert "mv-0001" in message
    assert "openrouter" in message
    assert "self_hosted" in message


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

    monkeypatch.setattr(request_body, "build", build)
    monkeypatch.setattr(http_client, "post", post)
    monkeypatch.setattr(openrouter_answer, "read", read)

    assert openrouter_gateway.OpenRouterGateway().call(OPENROUTER) is result
    assert seen == ["build", "post", "read"]


def test_self_hosted_gateway_wraps_the_model_server_as_its_one_node(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The gateway gives the LangGraph wrapper the model server as its node, then reads."""
    nodes: list[object] = []
    exchange = make_exchange()
    result = make_result()

    def run_one_call(request: inference.CallRequest, node: object) -> common.Exchange:
        assert request is SELF_HOSTED
        nodes.append(node)
        return exchange

    def read(received: common.Exchange) -> inference.CallResult:
        assert received is exchange
        return result

    monkeypatch.setattr(langgraph_wrapper, "run_one_call", run_one_call)
    monkeypatch.setattr(self_hosted_answer, "read", read)

    assert self_hosted_gateway.SelfHostedGateway().call(SELF_HOSTED) is result
    assert nodes == [model_server.complete]


def test_an_exchange_is_frozen() -> None:
    """The answer as received cannot change before it is read (STRIDE T of ADR-0023 D7)."""
    exchange = make_exchange()
    name = dataclasses.fields(exchange)[0].name
    with pytest.raises(dataclasses.FrozenInstanceError):
        setattr(exchange, name, "{}")


def test_an_exchange_refuses_positional_arguments() -> None:
    """Fields are named at every call site, so the two times cannot be swapped unseen."""
    exchange: Any = common.Exchange
    with pytest.raises(TypeError):
        exchange('{"figures": []}', STARTED, FINISHED)
