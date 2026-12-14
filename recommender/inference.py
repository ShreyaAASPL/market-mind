"""The one interface every LLM step calls a model through (ADR-0023; ADR-0005 D1).

A step builds one `CallRequest` and hands it to the `InferenceGateway` for the backend
its Model Version names. The gateway makes exactly one call and returns one
`CallResult`: the raw output as returned, who served it, tokens, cost and times. It
does not check the output, retry, re-roll or keep anything between calls. The step
does those things and writes the call envelope (`call-envelope.v1`; ADR-0022 D3;
E-40, E-45).

Two backends are named, `openrouter` (ADR-0022 D9) and `langgraph` (our own inference:
LangGraph round one call to open weights on our own server; ADR-0024). Each is built in
its own folder beside this file (ADR-0023 D8). Moving a step to the other backend takes
a new Model Version, which is a new registered trial (ADR-0023 D4; INV-012).
"""

# TB-2: every model call crosses here, so source text and model output are data,
# never instructions, until the step has checked them (doc 09 section 13; E-112).

from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from enum import StrEnum
from typing import Protocol, runtime_checkable


class Backend(StrEnum):
    """Where a model is served (ADR-0023 D3). A Model Version names exactly one."""

    OPENROUTER = "openrouter"
    LANGGRAPH = "langgraph"


class Step(StrEnum):
    """The LLM steps that may call a model (doc 05 section 2.2; ADR-0022 D2).

    L-4 is not used in v0: code templates word the claims.
    """

    L1_TRANSCRIBER = "l1_transcriber"
    L2_JUDGE = "l2_judge"
    L3_MATCHER = "l3_matcher"
    L5_THESIS_WATCHER = "l5_thesis_watcher"
    L6_DIGEST = "l6_digest"


class Role(StrEnum):
    """Why a call is made: the primary reading, a sampled second reading or a trial."""

    PRIMARY = "primary"
    SECOND_READER = "second_reader"
    CHALLENGER = "challenger"


@dataclass(frozen=True, slots=True, kw_only=True)
class ModelPin:
    """The one Model Version a call is pinned to (PRIM-009; ADR-0022 D9 and D11).

    Attributes:
        model_version_id: The model registry's ID for this Model Version.
        backend: The backend that serves it. It is the switch (ADR-0023 D4).
        model: The maker's model name with its dated slug. Never an alias.
        endpoint: The one provider tag or host that must serve the call.
        cutoff_used: The training cutoff from the maker's documentation (INV-014).
        precision: The weight precision for open weights; None for a hosted model.
    """

    model_version_id: str
    backend: Backend
    model: str
    endpoint: str
    cutoff_used: date
    precision: str | None


@dataclass(frozen=True, slots=True, kw_only=True)
class CallRequest:
    """One call for one step: a fixed prompt, one input packet, one strict schema.

    It has no field for tools, plugins, message history, sampling, retries or a key,
    so nothing can hand a model any of them through this interface (ADR-0008 D3;
    ADR-0023 D2). A backend reads its key from the environment by name (E-75).

    Attributes:
        step: The LLM step making the call.
        role: Why the call is made.
        prompt_version: The registered version of the fixed prompt.
        instructions: The text of that prompt version.
        input_packet: The input as JSON text that fits `input_schema`. Source text in
            it is data, never instructions (E-41).
        input_schema: The ID of the input packet's schema.
        output_schema: The ID of the output schema.
        output_schema_text: That output schema as strict JSON Schema text, which the
            backend asks the model to fit.
        model: The pinned Model Version.
    """

    step: Step
    role: Role
    prompt_version: str
    instructions: str
    input_packet: str
    input_schema: str
    output_schema: str
    output_schema_text: str
    model: ModelPin


@dataclass(frozen=True, slots=True, kw_only=True)
class ServedBy:
    """Who served a call, read back from the backend's answer (ADR-0022 D9).

    Attributes:
        provider: The provider that ran the model.
        endpoint: The endpoint tag or host that answered.
    """

    provider: str
    endpoint: str


@dataclass(frozen=True, slots=True, kw_only=True)
class Tokens:
    """The tokens a call used, as the backend reported them.

    Attributes:
        input: Input tokens, cached ones included.
        cached_input: Input tokens read from a cache.
        output: Output tokens.
    """

    input: int
    cached_input: int
    output: int


@dataclass(frozen=True, slots=True, kw_only=True)
class CallResult:
    """What one call gave back, before any check (ADR-0023 D5; INV-025).

    Attributes:
        raw_output: The model's output exactly as returned. The step checks it
            against the schema; it is logged whether or not it passes (E-46).
        served_by: Who served the call. The step refuses it if it is not the pin.
        tokens: The tokens used.
        cost_usd: The cost as the backend reported it, as an exact decimal (E-23).
        started_at: When the call was sent, in UTC.
        finished_at: When the answer was complete, in UTC.
    """

    raw_output: str
    served_by: ServedBy
    tokens: Tokens
    cost_usd: Decimal
    started_at: datetime
    finished_at: datetime


class GatewayError(Exception):
    """A call that gave back no output for the step to check. The step logs it (E-46)."""


class BackendMismatch(GatewayError):
    """The request's Model Version names another backend. Refused before any call."""


class TransportError(GatewayError):
    """The call did not complete. The step may retry, at most twice (E-45)."""


class ProviderRefusal(GatewayError):
    """The provider answered but declined the request. Not retried."""


@runtime_checkable
class InferenceGateway(Protocol):
    """One backend's way to make one model call (ADR-0023 D1 and D2)."""

    @property
    def backend(self) -> Backend:
        """Return the one backend this gateway serves."""
        ...

    def call(self, request: CallRequest) -> CallResult:
        """Make exactly one call and return what came back, unchecked.

        Args:
            request: One step's call, pinned to a Model Version on this backend.

        Returns:
            The raw output as returned, with who served it, tokens, cost and times.
            Who served it is read from the backend's answer, never from the request.

        Raises:
            BackendMismatch: The request names another backend. No call is made.
            TransportError: The call did not complete. Nothing is retried here.
            ProviderRefusal: The provider declined the request.
        """
        ...
