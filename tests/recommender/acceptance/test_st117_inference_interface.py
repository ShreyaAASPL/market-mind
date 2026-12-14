"""Acceptance tests for ST-117: one interface for model calls (ADR-0023).

One test per Given / When / Then line of the story, in the story's order (E-61). They were
written from the story and ADR-0023 by a session that did not write the code (E-60).

ADR-0024 moved the module from `mm_generation.recommender.inference` to
`recommender.inference`, in the folder `recommender/` at the repository root, and renamed
the second Backend value from `self_hosted` to `langgraph`. These tests moved with it, from
the generation package's tests, and were changed for the new names by a session that did
not write the code (E-60).
"""

import ast
import dataclasses
import inspect
import io
import json
import sys
import tokenize
from collections.abc import Callable
from datetime import UTC, date, datetime
from decimal import Decimal
from enum import Enum
from pathlib import Path
from typing import Any, get_type_hints

import pytest

from recommender import inference

_REPO = Path(__file__).resolve().parents[3]
_MODULE_SOURCE = _REPO / "recommender" / "inference.py"
_ENVELOPE_SCHEMA = _REPO / "recommender" / "schemas" / "read" / "call-envelope.v1.schema.json"

# Criterion 3: tools, plugins, functions, message history, sampling, retries, a key, token
# or secret (ADR-0023 D2 and its STRIDE rows I, D and E).
_FORBIDDEN_REQUEST_WORDS = (
    "tool",
    "plugin",
    "function",
    "message",
    "history",
    "sampl",
    "temperature",
    "top_p",
    "retr",
    "attempt",
    "key",
    "token",
    "secret",
)


def _pin() -> inference.ModelPin:
    """Build a synthetic Model Version pin on the OpenRouter backend."""
    return inference.ModelPin(
        model_version_id="mv-synthetic-0001",
        backend=inference.Backend.OPENROUTER,
        model="maker/model-2026-10-01",
        endpoint="provider-a",
        cutoff_used=date(2026, 6, 30),
        precision=None,
    )


def _request() -> inference.CallRequest:
    """Build a synthetic request for one L-1 call."""
    return inference.CallRequest(
        step=inference.Step.L1_TRANSCRIBER,
        role=inference.Role.PRIMARY,
        prompt_version="l1-transcriber.v1",
        instructions="Copy the figures the schema asks for from the packet.",
        input_packet='{"document": "synthetic text"}',
        input_schema="urn:market-mind:recommender:synthetic:input:v1",
        output_schema="urn:market-mind:recommender:synthetic:output:v1",
        output_schema_text='{"type": "object"}',
        model=_pin(),
    )


def _result_fields() -> dict[str, Any]:
    """Return every field of a synthetic result, by name."""
    return {
        "raw_output": '{"figures": []}',
        "served_by": inference.ServedBy(provider="provider-a", endpoint="provider-a"),
        "tokens": inference.Tokens(input=1200, cached_input=0, output=300),
        "cost_usd": Decimal("0.0042"),
        "started_at": datetime(2027, 1, 4, 9, 30, 0, tzinfo=UTC),
        "finished_at": datetime(2027, 1, 4, 9, 30, 2, tzinfo=UTC),
    }


def _result() -> inference.CallResult:
    """Build a synthetic result with every field."""
    return inference.CallResult(**_result_fields())


class _ConformingGateway:
    """A stand-in with a backend property and a call method that takes one request."""

    @property
    def backend(self) -> inference.Backend:
        """Return the backend this stand-in serves."""
        return inference.Backend.LANGGRAPH

    def call(self, request: inference.CallRequest) -> inference.CallResult:
        """Return a fixed result for the one request, without calling anything."""
        return _result()


class _GatewayWithoutCall:
    """A stand-in with a backend property and no call method."""

    @property
    def backend(self) -> inference.Backend:
        """Return the backend this stand-in serves."""
        return inference.Backend.OPENROUTER


def _imported_top_level_modules(source: str) -> set[str]:
    """Return the top-level name of every module the source imports.

    A relative import is returned with its leading dots, so it is never a standard module.
    """
    names: set[str] = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            names.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            module = node.module or ""
            names.add("." * node.level + module if node.level else module.split(".")[0])
    return names


def test_01_backend_has_exactly_openrouter_and_langgraph() -> None:
    """When the module is imported, Backend has exactly two values: openrouter and langgraph."""
    assert sorted(member.value for member in inference.Backend) == ["langgraph", "openrouter"]


@pytest.mark.parametrize(
    ("schema_key", "enum_class"),
    [("step", inference.Step), ("role", inference.Role)],
    ids=["step", "role"],
)
def test_02_step_and_role_match_the_call_envelope(schema_key: str, enum_class: type[Enum]) -> None:
    """Step and Role are the same sets as the step and role enums of call-envelope.v1."""
    schema = json.loads(_ENVELOPE_SCHEMA.read_text(encoding="utf-8"))
    expected = set(schema["properties"][schema_key]["enum"])
    assert {member.value for member in enum_class} == expected


def test_03_call_request_has_no_field_for_tools_history_sampling_retries_or_keys() -> None:
    """No CallRequest field is for tools, plugins, history, sampling, retries or a key or secret."""
    names = [field.name for field in dataclasses.fields(inference.CallRequest)]
    offending = [
        name for name in names if any(word in name.lower() for word in _FORBIDDEN_REQUEST_WORDS)
    ]
    assert names
    assert offending == []


@pytest.mark.parametrize("build", [_request, _result], ids=["CallRequest", "CallResult"])
def test_04_setting_a_field_of_a_built_request_or_result_is_refused(
    build: Callable[[], inference.CallRequest | inference.CallResult],
) -> None:
    """Given a built CallRequest or CallResult, when one of its fields is set, it is refused."""
    built = build()
    for field in dataclasses.fields(built):
        before = getattr(built, field.name)
        with pytest.raises(AttributeError):
            setattr(built, field.name, object())
        assert getattr(built, field.name) is before


def test_05_a_result_needs_who_served_it_and_keeps_cost_as_a_decimal() -> None:
    """CallResult without who served the call is refused; its cost is a Decimal, never a float."""
    complete = _result()
    assert complete.served_by == inference.ServedBy(provider="provider-a", endpoint="provider-a")

    fields = _result_fields()
    del fields["served_by"]
    with pytest.raises(TypeError):
        inference.CallResult(**fields)

    assert get_type_hints(inference.CallResult)["cost_usd"] is Decimal
    assert isinstance(complete.cost_usd, Decimal)
    assert not isinstance(complete.cost_usd, float)
    assert complete.cost_usd == Decimal("0.0042")


def test_06_a_stand_in_conforms_to_the_gateway_only_with_a_call_method() -> None:
    """A class with backend and call(request) conforms to InferenceGateway; without call, not."""
    assert isinstance(_ConformingGateway(), inference.InferenceGateway)
    assert not isinstance(_GatewayWithoutCall(), inference.InferenceGateway)


def test_07_gateway_call_takes_one_request_and_nothing_else() -> None:
    """When its signature is read, InferenceGateway.call takes one request and nothing else."""
    parameters = list(inspect.signature(inference.InferenceGateway.call).parameters.values())
    assert [parameter.name for parameter in parameters[:1]] == ["self"]
    rest = parameters[1:]
    assert len(rest) == 1
    (request,) = rest
    assert request.kind in {
        inspect.Parameter.POSITIONAL_ONLY,
        inspect.Parameter.POSITIONAL_OR_KEYWORD,
    }
    assert get_type_hints(inference.InferenceGateway.call)[request.name] is inference.CallRequest


@pytest.mark.parametrize(
    "error_class",
    [inference.BackendMismatch, inference.TransportError, inference.ProviderRefusal],
    ids=["BackendMismatch", "TransportError", "ProviderRefusal"],
)
def test_08_each_gateway_failure_is_a_gateway_error(error_class: type[Exception]) -> None:
    """BackendMismatch, TransportError and ProviderRefusal are each a GatewayError."""
    assert issubclass(error_class, inference.GatewayError)


def test_09_the_module_imports_only_the_standard_library() -> None:
    """The module imports only the standard library: no client, SDK, LangGraph or evaluation."""
    imported = _imported_top_level_modules(_MODULE_SOURCE.read_text(encoding="utf-8"))
    outside = sorted(name for name in imported if name not in sys.stdlib_module_names)
    assert outside == []


def test_10_the_module_carries_a_tb2_comment() -> None:
    """Given the source of the module, then it carries a # TB-2 comment."""
    source = _MODULE_SOURCE.read_text(encoding="utf-8")
    comments = [
        token.string
        for token in tokenize.generate_tokens(io.StringIO(source).readline)
        if token.type == tokenize.COMMENT
    ]
    assert any(comment.startswith("# TB-2") for comment in comments)
