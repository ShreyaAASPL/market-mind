"""Unit tests: the value types of the model-call interface (ST-117; E-67).

The acceptance tests of ST-117 hold the story's criteria. These hold what the criteria
do not name: the pin and the parts of a result are frozen and keyword-only, and a
backend is read back only from one of its two stored names.
"""

import dataclasses
from datetime import date
from typing import Any

import pytest

from mm_generation.recommender import inference


def make_pin() -> inference.ModelPin:
    """Return a pin with plausible values; none of them is checked here."""
    return inference.ModelPin(
        model_version_id="mv-0001",
        backend=inference.Backend.OPENROUTER,
        model="maker/model-2026-01-01",
        endpoint="provider-a",
        cutoff_used=date(2026, 1, 1),
        precision=None,
    )


Value = inference.ModelPin | inference.ServedBy | inference.Tokens

VALUES: list[Value] = [
    make_pin(),
    inference.ServedBy(provider="provider-a", endpoint="endpoint-a"),
    inference.Tokens(input=10, cached_input=0, output=5),
]


@pytest.mark.parametrize("value", VALUES, ids=lambda v: type(v).__name__)
def test_value_types_are_frozen(value: Value) -> None:
    """A pin, who served a call and its tokens cannot change once built (STRIDE T)."""
    name = dataclasses.fields(value)[0].name
    with pytest.raises(dataclasses.FrozenInstanceError):
        setattr(value, name, None)


def test_value_types_refuse_positional_arguments() -> None:
    """Fields are named at every call site, so two strings cannot be swapped unseen."""
    served_by: Any = inference.ServedBy
    with pytest.raises(TypeError):
        served_by("provider-a", "endpoint-a")


def test_a_backend_is_read_only_from_its_stored_name() -> None:
    """A stored backend name reads back; any other name, LangGraph included, is refused."""
    assert inference.Backend("self_hosted") is inference.Backend.SELF_HOSTED
    with pytest.raises(ValueError, match="langgraph"):
        inference.Backend("langgraph")
