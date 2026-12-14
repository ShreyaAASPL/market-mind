"""Acceptance tests for ST-118: stub backends behind the model-call interface (ADR-0023 D7).

One test per Given / When / Then line of the story, in the story's order (E-61). They were
written from the story and ADR-0023 by a session that did not write the code (E-60). Every
value is synthetic. Nothing here calls a model, opens a socket or reads the environment.

The public names come from the story's Notes: `gateway_for` in the package `backends`,
`OpenRouterGateway` in the sub-package `backends.openrouter`, `SelfHostedGateway` in the
sub-package `backends.self_hosted`, and `run_one_call` in `backends.self_hosted.langgraph_wrapper`.
"""

import ast
import importlib
import importlib.util
import inspect
import io
import pkgutil
import sys
import tokenize
from datetime import date
from pathlib import Path
from typing import get_type_hints

import pytest

from mm_generation.recommender import backends, inference
from mm_generation.recommender.backends import gateway_for
from mm_generation.recommender.backends.openrouter import OpenRouterGateway
from mm_generation.recommender.backends.self_hosted import SelfHostedGateway
from mm_generation.recommender.backends.self_hosted.langgraph_wrapper import run_one_call

_PACKAGE = Path(__file__).resolve().parents[2]
_SOURCE_ROOT = _PACKAGE / "src"
_RECOMMENDER_DIR = _SOURCE_ROOT / "mm_generation" / "recommender"
_BACKENDS_DIR = _RECOMMENDER_DIR / "backends"
_RECOMMENDER = "mm_generation.recommender"
_BACKENDS = f"{_RECOMMENDER}.backends"

_BACKEND_VALUES = list(inference.Backend)
_BACKEND_IDS = [member.value for member in inference.Backend]

# The stub each backend's sub-package offers, by the backend it serves (the story's Notes).
_GATEWAY_CLASSES: dict[inference.Backend, type] = {
    inference.Backend.OPENROUTER: OpenRouterGateway,
    inference.Backend.SELF_HOSTED: SelfHostedGateway,
}

# A parameter a caller passes by position: neither keyword-only nor *args or **kwargs.
_POSITIONAL_KINDS = frozenset(
    {inspect.Parameter.POSITIONAL_ONLY, inspect.Parameter.POSITIONAL_OR_KEYWORD}
)

# A parameter that is one value: anything but *args or **kwargs.
_SINGLE_KINDS = _POSITIONAL_KINDS | {inspect.Parameter.KEYWORD_ONLY}

# Criterion 6: standard modules a stub never imports, in any form. `os` reads the
# environment, where keys live; the other four reach the network (ADR-0023, STRIDE I).
_REFUSED_STANDARD_MODULES = frozenset({"os", "socket", "ssl", "http", "urllib"})


def _other(backend: inference.Backend) -> inference.Backend:
    """Return the one Backend value that is not the given one."""
    (other,) = (member for member in inference.Backend if member is not backend)
    return other


def _pin(backend: inference.Backend) -> inference.ModelPin:
    """Build a synthetic Model Version pinned to the given backend."""
    hosted = backend is inference.Backend.OPENROUTER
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


def _sources(folder: Path) -> list[Path]:
    """Return every Python source file under the folder, caches left out, in a stable order."""
    return sorted(path for path in folder.rglob("*.py") if "__pycache__" not in path.parts)


def _module_name(path: Path) -> str:
    """Return the dotted name of a source file under the package's `src` folder."""
    relative = path.relative_to(_SOURCE_ROOT).with_suffix("")
    parts = relative.parts[:-1] if relative.name == "__init__" else relative.parts
    return ".".join(parts)


def _package_of(path: Path) -> str:
    """Return the package a relative import in the source file is resolved against."""
    name = _module_name(path)
    return name if path.name == "__init__.py" else name.rpartition(".")[0]


def _imported_names(path: Path) -> list[str]:
    """Return the full dotted name of everything the source file imports.

    Relative imports are resolved against the file's package. `from X import a` gives
    `X.a`, so a sub-module imported by name, as in `from .. import self_hosted`, is seen.
    Imports inside functions and `if TYPE_CHECKING:` blocks are included.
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


def _is_allowed_import(name: str) -> bool:
    """Return whether a stub may import the name: the recommender, or the stdlib less refusals."""
    if _is_within(name, _RECOMMENDER):
        return True
    top = name.split(".")[0]
    return top in sys.stdlib_module_names and top not in _REFUSED_STANDARD_MODULES


def _comments(path: Path) -> list[str]:
    """Return every comment in the source file, as written."""
    source = path.read_text(encoding="utf-8")
    return [
        token.string
        for token in tokenize.generate_tokens(io.StringIO(source).readline)
        if token.type == tokenize.COMMENT
    ]


def _names_for(path: Path) -> set[str]:
    """Return the names that pick out one module of the recommender package in its README.

    A module goes by its path from the README, with or without `.py`, or by its dotted name
    within the package (the full dotted name contains it). A package goes by its folder or
    its dotted name. A bare file name is not enough: two backends each have a `gateway`
    and an `answer`, and it would not say which.
    """
    relative = path.relative_to(_RECOMMENDER_DIR)
    if path.name == "__init__.py":
        parts = relative.parent.parts
        return {"/".join(parts), ".".join(parts)}
    stem = relative.with_suffix("")
    return {relative.as_posix(), stem.as_posix(), ".".join(stem.parts)}


def test_01_backends_has_one_sub_package_per_backend_and_no_other() -> None:
    """When backends is imported, it has one sub-package per Backend value and no other.

    Reading: every folder in the package other than `__pycache__` counts as a sub-package,
    so a folder without `__init__.py` (a namespace package such as `langgraph/`) is caught.
    """
    expected = sorted(member.value for member in inference.Backend)
    assert expected == ["openrouter", "self_hosted"]

    (folder,) = (Path(entry) for entry in backends.__path__)
    listed = sorted(info.name for info in pkgutil.iter_modules([str(folder)]) if info.ispkg)
    folders = sorted(
        entry.name
        for entry in folder.iterdir()
        if entry.is_dir() and entry.name != "__pycache__" and not entry.name.startswith(".")
    )
    assert listed == expected
    assert folders == expected
    for name in expected:
        sub_package = importlib.import_module(f"{_BACKENDS}.{name}")
        assert hasattr(sub_package, "__path__")


@pytest.mark.parametrize("backend", _BACKEND_VALUES, ids=_BACKEND_IDS)
def test_02_gateway_for_returns_the_gateway_of_the_backend_the_pin_names(
    backend: inference.Backend,
) -> None:
    """Given a pin on either backend, gateway_for gives a conforming gateway for that backend.

    Reading: "the gateway returned ... its backend is the one the Model Version names" holds
    when its `backend` property is that Backend value and it is that backend's stub class,
    from that backend's own sub-package (the story's "I want" and Notes).
    """
    gateway = gateway_for(_pin(backend))

    assert isinstance(gateway, inference.InferenceGateway)
    assert gateway.backend is backend
    assert isinstance(gateway, _GATEWAY_CLASSES[backend])
    assert not isinstance(gateway, _GATEWAY_CLASSES[_other(backend)])
    assert _is_within(type(gateway).__module__, f"{_BACKENDS}.{backend.value}")


def test_03_gateway_for_takes_one_model_pin_and_nothing_else() -> None:
    """When its signature is read, gateway_for takes one ModelPin and nothing else.

    Reading: one parameter, passed by position as in `gateway_for(pin)` (ADR-0023 D7), with
    no default, no *args and no **kwargs, annotated as ModelPin.
    """
    parameters = list(inspect.signature(gateway_for).parameters.values())
    assert len(parameters) == 1
    (pin,) = parameters
    assert pin.kind in _POSITIONAL_KINDS
    assert pin.default is inspect.Parameter.empty
    assert get_type_hints(gateway_for)[pin.name] is inference.ModelPin


@pytest.mark.parametrize("backend", _BACKEND_VALUES, ids=_BACKEND_IDS)
def test_04_a_stub_refuses_a_request_for_the_other_backend(backend: inference.Backend) -> None:
    """Given either stub and a request pinned to the other backend, call raises BackendMismatch.

    The refusal comes before the stub's NotImplementedError, which would fail this test.
    """
    gateway = gateway_for(_pin(backend))
    request = _request(_other(backend))

    with pytest.raises(inference.BackendMismatch):
        gateway.call(request)


@pytest.mark.parametrize("backend", _BACKEND_VALUES, ids=_BACKEND_IDS)
def test_05_a_stub_raises_not_implemented_for_its_own_backend(backend: inference.Backend) -> None:
    """Given either stub and a request for its own backend, call raises NotImplementedError.

    No output is returned: nothing reaches the caller.
    """
    gateway = gateway_for(_pin(backend))
    returned: list[inference.CallResult] = []

    with pytest.raises(NotImplementedError):
        returned.append(gateway.call(_request(backend)))
    assert returned == []


def test_06_backends_import_only_the_standard_library_and_the_recommender() -> None:
    """Every module under backends imports only the stdlib and the recommender: no os or network.

    Reading: "the recommender" is `mm_generation.recommender` and anything inside it,
    reached by an absolute or a relative import. `os` and the four network modules the
    story names (`socket`, `ssl`, `http`, `urllib`) are refused in any form: `import os.path`,
    `from urllib import request` and `import http.client` all fail.
    """
    files = _sources(_BACKENDS_DIR)
    assert files

    outside = sorted(
        f"{path.relative_to(_BACKENDS_DIR).as_posix()}: {name}"
        for path in files
        for name in _imported_names(path)
        if not _is_allowed_import(name)
    )
    assert outside == []


@pytest.mark.parametrize("backend", _BACKEND_VALUES, ids=_BACKEND_IDS)
def test_07_neither_backend_sub_package_imports_from_the_other(
    backend: inference.Backend,
) -> None:
    """Given the openrouter and self_hosted sub-packages, neither imports from the other.

    Reading: no module in one sub-package's folder names the other sub-package, or anything
    in it, in an import statement, absolute or relative.
    """
    other_package = f"{_BACKENDS}.{_other(backend).value}"
    files = _sources(_BACKENDS_DIR / backend.value)
    assert files

    crossing = sorted(
        f"{path.relative_to(_BACKENDS_DIR).as_posix()}: {name}"
        for path in files
        for name in _imported_names(path)
        if _is_within(name, other_package)
    )
    assert crossing == []


def test_08_run_one_call_takes_one_request_and_one_node_and_nothing_else() -> None:
    """When its signature is read, langgraph_wrapper.run_one_call takes one request and one node.

    Reading: exactly two parameters, named `request` and `node` in that order, with no
    default, no *args and no **kwargs. The request is a CallRequest. The story does not say
    what type a node is, so its annotation is not checked.
    """
    parameters = list(inspect.signature(run_one_call).parameters.values())
    assert [parameter.name for parameter in parameters] == ["request", "node"]
    assert all(parameter.kind in _SINGLE_KINDS for parameter in parameters)
    assert all(parameter.default is inspect.Parameter.empty for parameter in parameters)
    assert get_type_hints(run_one_call)["request"] is inference.CallRequest


@pytest.mark.parametrize("backend", _BACKEND_VALUES, ids=_BACKEND_IDS)
def test_09_each_backend_gateway_module_carries_a_tb2_comment(backend: inference.Backend) -> None:
    """Given the gateway module of each backend, then it carries a # TB-2 comment."""
    gateway_module = _BACKENDS_DIR / backend.value / "gateway.py"
    assert gateway_module.is_file()
    assert any(comment.startswith("# TB-2") for comment in _comments(gateway_module))


def test_10_a_readme_beside_inference_names_every_module_of_the_package() -> None:
    """Given the recommender package, a README.md beside inference.py names every module of it.

    Reading: every source file of the package, at any depth, is named by its path from the
    README (`backends/openrouter/gateway.py`, with or without `.py`) or its dotted name
    (`backends.openrouter.gateway`). A sub-package is named by its folder or dotted name.
    The package's own `__init__.py` is the package the README describes, so it is not
    listed.
    """
    readme = _RECOMMENDER_DIR / "README.md"
    assert (_RECOMMENDER_DIR / "inference.py").is_file()
    assert readme.is_file()
    text = readme.read_text(encoding="utf-8")

    own_init = _RECOMMENDER_DIR / "__init__.py"
    modules = [path for path in _sources(_RECOMMENDER_DIR) if path != own_init]
    assert modules
    unnamed = sorted(
        path.relative_to(_RECOMMENDER_DIR).as_posix()
        for path in modules
        if not any(name in text for name in _names_for(path))
    )
    assert unnamed == []
