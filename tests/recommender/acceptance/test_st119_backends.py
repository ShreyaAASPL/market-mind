"""Acceptance tests for ST-119: working backends behind the model-call interface (ADR-0023 D8).

One test per Given / When / Then line of the story, in the story's order (E-61). They were
written from the story and ADR-0023 by a session that did not write the code (E-60). Every
value is synthetic. Nothing here calls a model or reaches a host: criteria 5 to 10 need a
stand-in server, so they sit in `tests/integration/test_st119_backends.py` (E-63). Here are
criteria 1 to 4 and 11 to 14. Criteria 3 and 4 run with every way out to the network
refused and recorded, so "no request is sent" is checked without a server.

ADR-0024 moved the code from `mm_generation.recommender.backends` to the package
`recommender`, the folder `recommender/` at the repository root, with no `backends` level,
and renamed the second Backend value from `self_hosted` to `langgraph`. These tests moved
with it, from the generation package's tests, and were changed for the new names by a
session that did not write the code (E-60). Criterion 14 was added with the move.

The public names come from the story's Notes and those of ST-118: `gateway_for` in the
module `recommender.switch`, `build` in `recommender.openrouter.request_body` and
`recommender.langgraph.request_body`, `run_one_call` in
`recommender.langgraph.one_call_graph`, and the modules `recommender.transport`,
`recommender.openrouter.http_client` and `recommender.langgraph.model_server`. The
environment variables are named only, never read for their values: every test starts with
all four removed.

Of these tests, only criterion 11's imports LangGraph itself. The LangGraph gateway runs
its graph before the node reads LLM_SELF_HOSTED_BASE_URL, so criterion 4's test needs
LangGraph at run time too. The others do not.
"""

import ast
import importlib.metadata
import importlib.util
import json
import re
import socket
import subprocess
import sys
from collections.abc import AsyncIterator, Callable, Iterator, Mapping
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Any, NoReturn, cast
from unittest.mock import NonCallableMock

import pytest

import recommender
from recommender import inference
from recommender.common import Exchange
from recommender.langgraph import request_body as langgraph_body
from recommender.langgraph.one_call_graph import run_one_call
from recommender.openrouter import request_body as openrouter_body
from recommender.switch import gateway_for

# The repository root, which holds the folder `recommender` (ADR-0024 D1).
_REPO = Path(__file__).resolve().parents[3]
_RECOMMENDER_DIR = _REPO / "recommender"
_RECOMMENDER = "recommender"

_OPENROUTER = inference.Backend.OPENROUTER
_LANGGRAPH = inference.Backend.LANGGRAPH

# The four variables of the story's Notes, by name only (E-72, E-76).
_LLM_VARIABLES = (
    "LLM_API_KEY",
    "LLM_BASE_URL",
    "LLM_SELF_HOSTED_BASE_URL",
    "LLM_SELF_HOSTED_API_KEY",
)

# LangGraph's tracing would send runs to a host. A unit test reaches none (E-63).
_TRACING_VARIABLES = (
    "LANGSMITH_TRACING",
    "LANGSMITH_TRACING_V2",
    "LANGCHAIN_TRACING",
    "LANGCHAIN_TRACING_V2",
)

# A loopback address where a wrong call would land if the network guard were ever bypassed.
_LOOPBACK_BASE_URL = "http://127.0.0.1:9/api/v1"
_NO_NETWORK = "synthetic: this unit test allows no network"

# A strict output schema, as text, as a step registers it.
_OUTPUT_SCHEMA_TEXT = json.dumps(
    {
        "type": "object",
        "properties": {"figures": {"type": "array", "items": {"type": "string"}}},
        "required": ["figures"],
        "additionalProperties": False,
    }
)

# Criteria 1 and 2: fields that hand a model tools, set how tokens are sampled, or retry.
_TOOL_FIELDS = frozenset(
    {"tools", "tool_choice", "parallel_tool_calls", "functions", "function_call", "plugins"}
)
_SAMPLING_FIELDS = frozenset(
    {
        "temperature",
        "top_p",
        "top_k",
        "top_a",
        "min_p",
        "frequency_penalty",
        "presence_penalty",
        "repetition_penalty",
        "seed",
        "logit_bias",
        "n",
        "best_of",
    }
)
_RETRY_WORDS = ("retr", "attempt")

# Criterion 2: OpenRouter's routing fields, which a LangGraph body never carries.
_ROUTING_FIELDS = frozenset({"provider", "models", "route"})

# Criterion 12: the network modules the story names, and the modules allowed each import.
_NETWORK_MODULES = frozenset({"socket", "ssl", "http", "urllib"})
_TRANSPORT = f"{_RECOMMENDER}.transport"
_ENVIRONMENT_READERS = frozenset(
    {f"{_RECOMMENDER}.openrouter.http_client", f"{_RECOMMENDER}.langgraph.model_server"}
)
_ONE_CALL_GRAPH = f"{_RECOMMENDER}.langgraph.one_call_graph"
_NAMED_MODULES = (_TRANSPORT, *sorted(_ENVIRONMENT_READERS), _ONE_CALL_GRAPH)

# Criterion 13: the word that marks a module as a stub, in any form (stub, stubs, stubbed).
_STUB_WORD = re.compile(r"\bstub", re.IGNORECASE)

_NODE_FAILURE = "synthetic: the model server did not answer"

# Criterion 14: the distributions of the generation package and of the recommender, and the
# one dependency that moved between them (ADR-0024 D1 and D4).
_GENERATION_DISTRIBUTION = "mm-generation"
_RECOMMENDER_DISTRIBUTION = "mm-recommender"
_LANGGRAPH_DISTRIBUTION = "langgraph"
_OLD_MODULE = "mm_generation.recommender"

# Criterion 14: a fresh interpreter, isolated from the working folder and PYTHONPATH (`-I`),
# reports where `recommender` is found and whether the old module can be found.
_INSTALL_PROBE = f"""
import importlib.util, json
import recommender
print(json.dumps({{
    "file": recommender.__file__,
    "path": list(recommender.__path__),
    "old_module_found": importlib.util.find_spec("{_OLD_MODULE}") is not None,
}}))
"""
_PROBE_SECONDS = 60

# Criterion 14: the name at the head of a requirement, and the separators PEP 503 folds.
_REQUIREMENT_NAME = re.compile(r"\s*([A-Za-z0-9](?:[A-Za-z0-9._-]*[A-Za-z0-9])?)")
_NAME_SEPARATORS = re.compile(r"[-_.]+")


@pytest.fixture(autouse=True)
def _no_llm_or_tracing_variables(monkeypatch: pytest.MonkeyPatch) -> None:
    """Remove the four LLM variables and LangGraph's tracing switches before every test."""
    for name in (*_LLM_VARIABLES, *_TRACING_VARIABLES):
        monkeypatch.delenv(name, raising=False)


class _NetworkGuard:
    """Refuses every attempt to resolve a host or open a connection, and records each one."""

    def __init__(self) -> None:
        """Start with no attempt recorded."""
        self.attempts: list[str] = []

    def refuse(self, *args: object, **kwargs: object) -> NoReturn:
        """Record the attempt, then refuse it as an unreachable network would."""
        self.attempts.append(repr((args, kwargs)))
        raise OSError(_NO_NETWORK)


@pytest.fixture
def network_guard(monkeypatch: pytest.MonkeyPatch) -> _NetworkGuard:
    """Refuse name lookups and connections for one test, so any request it tries is caught."""
    guard = _NetworkGuard()
    monkeypatch.setattr(socket, "getaddrinfo", guard.refuse)
    monkeypatch.setattr(socket, "create_connection", guard.refuse)
    monkeypatch.setattr(socket.socket, "connect", guard.refuse)
    monkeypatch.setattr(socket.socket, "connect_ex", guard.refuse)
    return guard


@pytest.fixture
def graphs_run(monkeypatch: pytest.MonkeyPatch) -> list[object]:
    """Record every compiled LangGraph graph that runs during one test, sync or async."""
    from langgraph.pregel import Pregel

    graphs: list[object] = []
    original_stream: Callable[..., Iterator[object]] = Pregel.stream
    original_astream: Callable[..., AsyncIterator[object]] = Pregel.astream

    def spying_stream(graph: object, *args: object, **kwargs: object) -> Iterator[object]:
        """Record the compiled graph, then run it as LangGraph would."""
        graphs.append(graph)
        return original_stream(graph, *args, **kwargs)

    def spying_astream(graph: object, *args: object, **kwargs: object) -> AsyncIterator[object]:
        """Record the compiled graph, then run it as LangGraph would."""
        graphs.append(graph)
        return original_astream(graph, *args, **kwargs)

    monkeypatch.setattr(Pregel, "stream", spying_stream)
    monkeypatch.setattr(Pregel, "astream", spying_astream)
    return graphs


@dataclass
class _NodeRecord:
    """What a recording node saw: each request it ran with, and where each run took place."""

    runs: list[inference.CallRequest] = field(default_factory=list)
    places: list[tuple[object, object] | None] = field(default_factory=list)


def _where_this_runs() -> tuple[object, object] | None:
    """Return the LangGraph task this code runs in and the run's checkpointer, or None.

    None means the code is not running inside a LangGraph run at all.
    """
    from langgraph.config import get_config
    from langgraph.constants import CONFIG_KEY_CHECKPOINTER

    try:
        config = get_config()
    except RuntimeError:
        return None
    task = config.get("metadata", {}).get("langgraph_node")
    return task, config.get("configurable", {}).get(CONFIG_KEY_CHECKPOINTER)


def _recording_node(
    record: _NodeRecord, failure: BaseException | None
) -> Callable[[inference.CallRequest], Exchange]:
    """Return a node that records each run, then gives back an answer or raises the failure.

    The answer stands in for an Exchange, the answer as received: it is an Exchange to
    `isinstance`, because the story names no field of Exchange to build a real one with.
    """

    def node(request: inference.CallRequest) -> Exchange:
        """Record the request and where it ran, then give back an answer or raise the failure."""
        record.runs.append(request)
        record.places.append(_where_this_runs())
        if failure is not None:
            raise failure
        return cast("Exchange", NonCallableMock(spec=Exchange))

    return node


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
        output_schema_text=_OUTPUT_SCHEMA_TEXT,
        model=_pin(backend),
    )


def _as_body(built: object) -> dict[str, Any]:
    """Return what build gave as a JSON object: a mapping as it is, JSON text or bytes parsed."""
    if isinstance(built, str | bytes | bytearray):
        built = json.loads(built)
    assert isinstance(built, Mapping)
    return dict(built)


def _text_of(message: Mapping[str, Any]) -> str:
    """Return a message's text: its content string, or the text of its text parts joined."""
    content = message["content"]
    if isinstance(content, str):
        return content
    return "".join(part["text"] for part in content if part.get("type") == "text")


def _messages_of(body: Mapping[str, Any]) -> list[tuple[str, str]]:
    """Return each message of the body as its role and its text, in order."""
    return [(message["role"], _text_of(message)) for message in body["messages"]]


def _assert_strict_schema(body: Mapping[str, Any], request: inference.CallRequest) -> None:
    """Fail unless the body asks for the request's output schema as a strict json_schema."""
    response_format = body["response_format"]
    assert response_format["type"] == "json_schema"
    json_schema = response_format["json_schema"]
    assert json_schema["strict"] is True
    assert json_schema["schema"] == json.loads(request.output_schema_text)


def _tool_sampling_or_retry_fields(body: Mapping[str, Any]) -> list[str]:
    """Return the body's top-level and provider fields that are for tools, sampling or retries."""
    provider = body.get("provider")
    names = [*body, *(provider if isinstance(provider, Mapping) else ())]
    return sorted(
        name
        for name in names
        if name in _TOOL_FIELDS
        or name in _SAMPLING_FIELDS
        or any(word in name.lower() for word in _RETRY_WORDS)
    )


def _sources(folder: Path) -> list[Path]:
    """Return every Python source file under the folder, caches left out, in a stable order."""
    return sorted(path for path in folder.rglob("*.py") if "__pycache__" not in path.parts)


def _module_name(path: Path) -> str:
    """Return the dotted name of a source file of the package `recommender`."""
    relative = path.relative_to(_REPO).with_suffix("")
    parts = relative.parts[:-1] if relative.name == "__init__" else relative.parts
    return ".".join(parts)


def _package_of(path: Path) -> str:
    """Return the package a relative import in the source file is resolved against."""
    name = _module_name(path)
    return name if path.name == "__init__.py" else name.rpartition(".")[0]


def _imported_names(path: Path) -> list[str]:
    """Return the full dotted name of everything the source file imports.

    Relative imports are resolved against the file's package. `from X import a` gives
    `X.a`. Imports inside functions and `if TYPE_CHECKING:` blocks are included.
    """
    package = _package_of(path)
    names: list[str] = []
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            names.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            written = "." * node.level + (node.module or "")
            source = importlib.util.resolve_name(written, package)
            names.extend(
                source if alias.name == "*" else f"{source}.{alias.name}" for alias in node.names
            )
    return names


def _is_within(name: str, package: str) -> bool:
    """Return whether the dotted name is the package or something inside it."""
    return name == package or name.startswith(f"{package}.")


def _breaches(module: str, name: str) -> list[str]:
    """Return the rules of criterion 12 that the module breaks by importing the name."""
    top = name.split(".")[0]
    broken: list[str] = []
    if top in _NETWORK_MODULES and module != _TRANSPORT:
        broken.append("a network module outside transport")
    if top == "os" and module not in _ENVIRONMENT_READERS:
        broken.append("os outside http_client and model_server")
    outside = not _is_within(name, _RECOMMENDER) and top not in sys.stdlib_module_names
    if outside and not (module == _ONE_CALL_GRAPH and top == "langgraph"):
        broken.append("a package outside the standard library and the recommender")
    return broken


def _names_in_readme(path: Path) -> set[str]:
    """Return the names that pick out one module of recommender in the README.

    A module goes by its file name, its path from the README with `.py`, its full dotted
    name, or its bare name in backticks; inside a backend's folder, also by its path without
    `.py` or its dotted name within the package. A package goes by its folder with a slash,
    its name in backticks, its `__init__.py` by path, or its full dotted name; the package
    `recommender` itself goes by the same names. Bare words such as "transport" or
    "openrouter" are left out, because prose uses them without naming a module.
    """
    relative = path.relative_to(_RECOMMENDER_DIR)
    if path.name == "__init__.py":
        folder = relative.parent
        name = folder.name or _RECOMMENDER
        dotted = ".".join((_RECOMMENDER, *folder.parts))
        return {f"{name}/", f"`{name}`", dotted, f"{name}/__init__.py"}
    stem = relative.with_suffix("")
    names = {
        path.name,
        relative.as_posix(),
        ".".join((_RECOMMENDER, *stem.parts)),
        f"`{path.stem}`",
    }
    if len(stem.parts) > 1:
        names.update({stem.as_posix(), ".".join(stem.parts)})
    return names


def _requirements(distribution: str) -> list[tuple[str, bool]]:
    """Return each requirement of the installed distribution: its name, and if it is optional.

    The name is folded as PEP 503 says, so `LangGraph` and `lang_graph` match `langgraph`. A
    requirement is optional when its marker names an extra.
    """
    found: list[tuple[str, bool]] = []
    for requirement in importlib.metadata.requires(distribution) or []:
        match = _REQUIREMENT_NAME.match(requirement)
        assert match, requirement
        name = _NAME_SEPARATORS.sub("-", match.group(1)).lower()
        found.append((name, "extra" in requirement.partition(";")[2]))
    return found


def _probe_the_installed_workspace(folder: Path) -> dict[str, Any]:
    """Run the install probe in a fresh, isolated interpreter in the folder; return its report."""
    finished = subprocess.run(
        [sys.executable, "-I", "-c", _INSTALL_PROBE],
        cwd=folder,
        capture_output=True,
        text=True,
        timeout=_PROBE_SECONDS,
        check=False,
    )
    assert finished.returncode == 0, finished.stderr
    report: dict[str, Any] = json.loads(finished.stdout)
    return report


def test_01_the_openrouter_body_pins_model_and_route_and_asks_for_a_strict_schema() -> None:
    """Given a request on OpenRouter, request_body.build gives the body of ADR-0022 D9.

    Readings: build takes the request alone and gives the body as a mapping or as JSON text.
    A message's text is its content string, or its text parts joined. "Routes only to the
    pin's endpoint with no fallbacks" is `provider.only` holding the pin's endpoint alone and
    `provider.allow_fallbacks` false, with no fallback `models` or `route` field (ADR-0022
    D9). "Requires every parameter" is `provider.require_parameters` true; zero data
    retention and no data collection are `provider.zdr` true and `provider.data_collection`
    "deny"; "asks for usage" is `usage.include` true, as OpenRouter's API spells them. A
    field for tools includes OpenRouter's `plugins`; a sampling field includes `seed` and
    `n`; a retry field is any field whose name holds "retr" or "attempt".
    """
    request = _request(_OPENROUTER)
    body = _as_body(openrouter_body.build(request))

    assert body["model"] == request.model.model
    assert _messages_of(body) == [("system", request.instructions), ("user", request.input_packet)]
    _assert_strict_schema(body, request)

    provider = body["provider"]
    assert provider["only"] == [request.model.endpoint]
    assert provider["allow_fallbacks"] is False
    assert "models" not in body
    assert "route" not in body
    assert provider["require_parameters"] is True
    assert provider["zdr"] is True
    assert provider["data_collection"] == "deny"
    assert body["usage"]["include"] is True
    assert _tool_sampling_or_retry_fields(body) == []


def test_02_the_langgraph_body_pins_the_model_with_no_provider_routing() -> None:
    """Given a request on the LangGraph backend, request_body.build gives a plain body.

    Readings: as in criterion 1 for the model, the two messages and the strict schema. "No
    provider routing" is no `provider`, `models` or `route` field, which are OpenRouter's
    routing fields. Tools, sampling and retries are read as in criterion 1.
    """
    request = _request(_LANGGRAPH)
    body = _as_body(langgraph_body.build(request))

    assert body["model"] == request.model.model
    assert _messages_of(body) == [("system", request.instructions), ("user", request.input_packet)]
    _assert_strict_schema(body, request)
    assert sorted(_ROUTING_FIELDS.intersection(body)) == []
    assert _tool_sampling_or_retry_fields(body) == []


@pytest.mark.parametrize("value", [None, ""], ids=["unset", "empty"])
def test_03_the_openrouter_gateway_refuses_a_call_without_llm_api_key(
    value: str | None, monkeypatch: pytest.MonkeyPatch, network_guard: _NetworkGuard
) -> None:
    """Given LLM_API_KEY unset or empty, a call raises GatewayError naming it, and sends nothing.

    Readings: "naming LLM_API_KEY" is the variable's name in the error's message. "No request
    is sent" is no name lookup and no connection attempted, which the guard records.
    LLM_BASE_URL points at loopback, so a request could not leave the machine even past the
    guard.
    """
    if value is not None:
        monkeypatch.setenv("LLM_API_KEY", value)
    monkeypatch.setenv("LLM_BASE_URL", _LOOPBACK_BASE_URL)
    gateway = gateway_for(_pin(_OPENROUTER))

    with pytest.raises(inference.GatewayError) as caught:
        gateway.call(_request(_OPENROUTER))

    assert "LLM_API_KEY" in str(caught.value)
    assert network_guard.attempts == []


@pytest.mark.parametrize("value", [None, ""], ids=["unset", "empty"])
def test_04_the_langgraph_gateway_refuses_a_call_without_its_base_url(
    value: str | None, monkeypatch: pytest.MonkeyPatch, network_guard: _NetworkGuard
) -> None:
    """Given LLM_SELF_HOSTED_BASE_URL unset or empty, a call raises GatewayError naming it.

    Readings: as in criterion 3. No name lookup or connection is attempted, so no default
    address stands in for the missing one. The call runs the LangGraph graph before its node
    reads the variable, so this test needs LangGraph to load.
    """
    if value is not None:
        monkeypatch.setenv("LLM_SELF_HOSTED_BASE_URL", value)
    gateway = gateway_for(_pin(_LANGGRAPH))

    with pytest.raises(inference.GatewayError) as caught:
        gateway.call(_request(_LANGGRAPH))

    assert "LLM_SELF_HOSTED_BASE_URL" in str(caught.value)
    assert network_guard.attempts == []


@pytest.mark.parametrize("raises", [False, True], ids=["node-returns", "node-raises"])
def test_11_run_one_call_runs_the_node_once_in_a_one_node_graph_with_no_checkpointer(
    raises: bool, graphs_run: list[object]
) -> None:
    """Given run_one_call and a node, the node runs once, inside one compiled LangGraph graph.

    Readings: a node is the one call to the model server (ADR-0023 D7): a callable that
    takes the request and gives back the answer as received, an Exchange (the story's
    Notes). "Runs exactly once with the request" is one call, with an equal request,
    whether the node returns or raises, so a retry policy fails it. "Inside a compiled
    LangGraph graph" is one compiled graph run (a `Pregel`, which every compiled LangGraph
    graph is) while the node runs inside a LangGraph task of it. "Of one node" is one node
    besides LangGraph's start and end. "No checkpointer" holds both on the graph and in the
    run's configuration, so one passed at run time is caught too. "Unchanged" is the very
    error object with its arguments; a note LangGraph adds to it is not a change. What
    run_one_call returns is not checked: the story does not say.
    """
    from langgraph.constants import END, START
    from langgraph.pregel import Pregel

    failure = inference.TransportError(_NODE_FAILURE)
    record = _NodeRecord()
    node = _recording_node(record, failure if raises else None)
    request = _request(_LANGGRAPH)

    if raises:
        with pytest.raises(inference.TransportError) as caught:
            run_one_call(request, node)
        assert caught.value is failure
        assert caught.value.args == (_NODE_FAILURE,)
    else:
        run_one_call(request, node)

    assert record.runs == [request]
    (graph,) = graphs_run
    assert isinstance(graph, Pregel)
    (node_name,) = (name for name in graph.nodes if name not in {START, END})
    assert graph.checkpointer is None or graph.checkpointer is False
    assert record.places == [(node_name, None)]


def test_12_only_the_named_modules_import_the_network_os_or_langgraph() -> None:
    """Only transport imports a network module, only two modules import os, only one LangGraph.

    Readings: "every module under recommender" is every Python source file in the folder
    `recommender/`, at any depth. The network modules are the four the story names, in any
    form, so `import http.client` and `from urllib import parse` both count. The four
    modules are found by their dotted names: `recommender.transport`,
    `recommender.openrouter.http_client`, `recommender.langgraph.model_server` and
    `recommender.langgraph.one_call_graph`. Each must exist, so a rule cannot pass because
    its module is missing. The one package allowed outside the standard library and
    `recommender` is the LangGraph library, `langgraph`, and only in one_call_graph; an
    import of the sub-package `recommender.langgraph` is inside `recommender`. "Only" does
    not require a module to use what it is allowed.
    """
    files = _sources(_RECOMMENDER_DIR)
    modules = {_module_name(path) for path in files}
    assert [name for name in _NAMED_MODULES if name not in modules] == []

    breaches = sorted(
        f"{path.relative_to(_RECOMMENDER_DIR).as_posix()}: {name}: {rule}"
        for path in files
        for name in _imported_names(path)
        for rule in _breaches(_module_name(path), name)
    )
    assert breaches == []


def test_13_the_readme_beside_inference_marks_no_module_of_recommender_as_a_stub() -> None:
    """Given the README beside inference.py, it marks no module of recommender as a stub.

    Reading: a line marks a module as a stub when it holds the word "stub" (or "stubs",
    "stubbed") and names a module of recommender, by the names `_names_in_readme` gives.
    A table row and a line of the layout tree are each one line. A line that says "stub"
    and names no module, such as one about ST-118's history, marks nothing.
    """
    readme = _RECOMMENDER_DIR / "README.md"
    assert (_RECOMMENDER_DIR / "inference.py").is_file()
    assert readme.is_file()

    names = {name for path in _sources(_RECOMMENDER_DIR) for name in _names_in_readme(path)}
    assert names
    marked = [
        line.strip()
        for line in readme.read_text(encoding="utf-8").splitlines()
        if _STUB_WORD.search(line) and any(name in line for name in names)
    ]
    assert marked == []


def test_14_recommender_is_installed_from_the_root_folder_and_owns_the_langgraph_dependency(
    tmp_path: Path,
) -> None:
    """Given the installed workspace, recommender is the root folder and owns LangGraph.

    The generation package holds no module mm_generation.recommender and does not depend
    on langgraph; mm-recommender does (ADR-0024 D1 and D4).

    Readings: "the installed workspace" is what a fresh interpreter of this environment finds
    through what is installed, so the probe runs isolated (`-I`), from an empty folder, with
    neither the working folder nor PYTHONPATH on its path; the import these tests use is
    checked too. "It is the folder recommender at the repository root" is a regular package
    whose `__init__.py` and only folder are that folder's. "Holds no module" is that the
    import system finds no `mm_generation.recommender`. "Depends on" is read in the installed
    distributions' metadata: mm-generation has no requirement named langgraph, optional ones
    included, and mm-recommender has one that is not optional. Only direct requirements are
    read; what mm-generation's own dependencies need is not.
    """
    expected_init = _RECOMMENDER_DIR / "__init__.py"
    assert recommender.__file__ is not None
    assert Path(recommender.__file__).samefile(expected_init)

    report = _probe_the_installed_workspace(tmp_path)
    assert report["file"] is not None
    assert Path(report["file"]).samefile(expected_init)
    assert len(report["path"]) == 1
    assert Path(report["path"][0]).samefile(_RECOMMENDER_DIR)
    assert report["old_module_found"] is False

    generation = _requirements(_GENERATION_DISTRIBUTION)
    assert [name for name, _ in generation if name == _LANGGRAPH_DISTRIBUTION] == []
    recommender_needs = _requirements(_RECOMMENDER_DISTRIBUTION)
    assert (_LANGGRAPH_DISTRIBUTION, False) in recommender_needs
