"""Acceptance tests for ST-118: stub backends behind the model-call interface (ADR-0023 D7).

One test per Given / When / Then line of the story, in the story's order (E-61). They were
written from the story and ADR-0023 by a session that did not write the code (E-60). Every
value is synthetic. Nothing here calls a model, opens a socket or reads the environment. Each
test starts with the four LLM variables removed, by name, so a gateway that went past its
refusal would stop for want of a key or an address before it sent anything.

ADR-0024 moved the backends from `mm_generation.recommender.backends` to the package
`recommender`, the folder `recommender/` at the repository root, with no `backends` level,
and renamed the second Backend value from `self_hosted` to `langgraph`. These tests moved
with it, from the generation package's tests, and were changed for the new names by a
session that did not write the code (E-60).

The public names come from the story's Notes: `gateway_for` in the module
`recommender.switch`, `OpenRouterGateway` in the sub-package `recommender.openrouter`,
`LangGraphGateway` in the sub-package `recommender.langgraph`, and `run_one_call` in
`recommender.langgraph.one_call_graph`.

Criteria 5 and 6 were superseded by ST-119, which builds the backends: a call no longer raises
NotImplementedError, and criterion 12 of ST-119 replaces criterion 6's import rule. Their tests
are removed, not skipped. ST-119's acceptance tests cover what replaced them.
"""

import ast
import importlib
import importlib.util
import inspect
import io
import pkgutil
import tokenize
from datetime import date
from pathlib import Path
from typing import get_type_hints

import pytest

import recommender
from recommender import inference
from recommender.langgraph import LangGraphGateway
from recommender.langgraph.one_call_graph import run_one_call
from recommender.openrouter import OpenRouterGateway
from recommender.switch import gateway_for

# The folder that holds the package `recommender`: the repository root (ADR-0024 D1).
_IMPORT_ROOT = Path(__file__).resolve().parents[3]
_RECOMMENDER_DIR = _IMPORT_ROOT / "recommender"
_RECOMMENDER = "recommender"

# Criterion 1: the one folder of the package that is not a backend's sub-package.
_SCHEMAS = "schemas"

# Criterion 1: a file Python imports or runs, as source or compiled.
_PYTHON_SUFFIXES = frozenset({".py", ".pyi", ".pyw", ".pyc", ".pyo", ".pyd"})

_BACKEND_VALUES = list(inference.Backend)
_BACKEND_IDS = [member.value for member in inference.Backend]

# The gateway each backend's sub-package offers, by the backend it serves (the story's Notes).
_GATEWAY_CLASSES: dict[inference.Backend, type] = {
    inference.Backend.OPENROUTER: OpenRouterGateway,
    inference.Backend.LANGGRAPH: LangGraphGateway,
}

# The four variables of ST-119's Notes, by name only (E-72, E-76).
_LLM_VARIABLES = (
    "LLM_API_KEY",
    "LLM_BASE_URL",
    "LLM_SELF_HOSTED_BASE_URL",
    "LLM_SELF_HOSTED_API_KEY",
)

# A parameter a caller passes by position: neither keyword-only nor *args or **kwargs.
_POSITIONAL_KINDS = frozenset(
    {inspect.Parameter.POSITIONAL_ONLY, inspect.Parameter.POSITIONAL_OR_KEYWORD}
)

# A parameter that is one value: anything but *args or **kwargs.
_SINGLE_KINDS = _POSITIONAL_KINDS | {inspect.Parameter.KEYWORD_ONLY}


@pytest.fixture(autouse=True)
def _no_llm_variables(monkeypatch: pytest.MonkeyPatch) -> None:
    """Remove the four LLM variables before every test, so no call can be sent."""
    for name in _LLM_VARIABLES:
        monkeypatch.delenv(name, raising=False)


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


def _is_ignored(path: Path, folder: Path) -> bool:
    """Return whether the path under the folder is in a cache or a dot-folder, or is one."""
    parts = path.relative_to(folder).parts
    return any(part == "__pycache__" or part.startswith(".") for part in parts)


def _folders(folder: Path) -> list[str]:
    """Return the name of every folder directly in the folder, caches and dot-folders left out."""
    return sorted(
        entry.name
        for entry in folder.iterdir()
        if entry.is_dir() and not _is_ignored(entry, folder)
    )


def _python_files(folder: Path) -> list[str]:
    """Return every Python file at any depth of the folder, caches and dot-folders left out."""
    return sorted(
        path.relative_to(folder).as_posix()
        for path in folder.rglob("*")
        if path.is_file() and path.suffix in _PYTHON_SUFFIXES and not _is_ignored(path, folder)
    )


def _sources(folder: Path) -> list[Path]:
    """Return every Python source file under the folder, caches left out, in a stable order."""
    return sorted(path for path in folder.rglob("*.py") if "__pycache__" not in path.parts)


def _module_name(path: Path) -> str:
    """Return the dotted name of a source file of the package `recommender`."""
    relative = path.relative_to(_IMPORT_ROOT).with_suffix("")
    parts = relative.parts[:-1] if relative.name == "__init__" else relative.parts
    return ".".join(parts)


def _package_of(path: Path) -> str:
    """Return the package a relative import in the source file is resolved against."""
    name = _module_name(path)
    return name if path.name == "__init__.py" else name.rpartition(".")[0]


def _imported_names(path: Path) -> list[str]:
    """Return the full dotted name of everything the source file imports.

    Relative imports are resolved against the file's package. `from X import a` gives
    `X.a`, so a sub-module imported by name, as in `from recommender import langgraph`, is
    seen. Imports inside functions and `if TYPE_CHECKING:` blocks are included.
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

    A module goes by its path from the README with `.py` (`transport.py`,
    `openrouter/gateway.py`) or its full dotted name (`recommender.transport`). A module in a
    sub-package also goes by its path without `.py` or its dotted name within the package
    (`openrouter/gateway`, `openrouter.gateway`); one beside the README also goes by its bare
    name in backticks (`` `transport` ``). A sub-package goes by its folder with a slash
    (`openrouter/`), its `__init__.py` by path, or its full dotted name. A bare file name is
    not enough: both backends have a `gateway` and an `answer`, and it would not say which.
    Nor is a bare word such as "transport" or "openrouter", which prose uses without naming
    a module.
    """
    relative = path.relative_to(_RECOMMENDER_DIR)
    if path.name == "__init__.py":
        folder = relative.parent
        dotted = ".".join((_RECOMMENDER, *folder.parts))
        return {f"{folder.as_posix()}/", relative.as_posix(), dotted}
    stem = relative.with_suffix("")
    names = {relative.as_posix(), ".".join((_RECOMMENDER, *stem.parts))}
    if len(stem.parts) > 1:
        names.update({stem.as_posix(), ".".join(stem.parts)})
    else:
        names.add(f"`{path.stem}`")
    return names


def test_01_recommender_has_one_sub_package_per_backend_and_only_schemas_besides() -> None:
    """When recommender is imported, it has one sub-package per Backend value and no other.

    Its only other folder is `schemas`, which holds no Python.

    Readings: the package's folder is the one the import found. Every folder in it other
    than `__pycache__` and dot-folders counts, so a folder without `__init__.py` (a
    namespace package) is caught, and so is a sub-package of any other name. "Holds no
    Python" is no file at any depth of `schemas/`, caches and dot-folders left out, that
    Python imports or runs, as source or compiled (`.py`, `.pyi`, `.pyw`, `.pyc`, `.pyo`,
    `.pyd`).
    """
    expected = sorted(member.value for member in inference.Backend)
    assert expected == ["langgraph", "openrouter"]

    (folder,) = (Path(entry) for entry in recommender.__path__)
    listed = sorted(info.name for info in pkgutil.iter_modules([str(folder)]) if info.ispkg)
    assert listed == expected
    assert _folders(folder) == sorted([*expected, _SCHEMAS])
    for name in expected:
        sub_package = importlib.import_module(f"{_RECOMMENDER}.{name}")
        assert hasattr(sub_package, "__path__")
    assert (folder / _SCHEMAS).is_dir()
    assert _python_files(folder / _SCHEMAS) == []


@pytest.mark.parametrize("backend", _BACKEND_VALUES, ids=_BACKEND_IDS)
def test_02_gateway_for_returns_the_gateway_of_the_backend_the_pin_names(
    backend: inference.Backend,
) -> None:
    """Given a pin on either backend, gateway_for gives a conforming gateway for that backend.

    Reading: "the gateway returned ... its backend is the one the Model Version names" holds
    when its `backend` property is that Backend value and it is that backend's gateway class,
    from that backend's own sub-package (the story's "I want" and Notes).
    """
    gateway = gateway_for(_pin(backend))

    assert isinstance(gateway, inference.InferenceGateway)
    assert gateway.backend is backend
    assert isinstance(gateway, _GATEWAY_CLASSES[backend])
    assert not isinstance(gateway, _GATEWAY_CLASSES[_other(backend)])
    assert _is_within(type(gateway).__module__, f"{_RECOMMENDER}.{backend.value}")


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
    """Given either gateway and a request pinned to the other backend, call raises BackendMismatch.

    Reading: the stubs are built now (ST-119), and the refusal still comes first. No LLM
    variable is set, so a gateway that went past the refusal would raise a GatewayError of
    another kind, which fails this test.
    """
    gateway = gateway_for(_pin(backend))
    request = _request(_other(backend))

    with pytest.raises(inference.BackendMismatch):
        gateway.call(request)


@pytest.mark.parametrize("backend", _BACKEND_VALUES, ids=_BACKEND_IDS)
def test_07_neither_backend_sub_package_imports_from_the_other(
    backend: inference.Backend,
) -> None:
    """Given the openrouter and langgraph sub-packages, neither imports from the other.

    Reading: no module in one sub-package's folder names the other sub-package, or anything
    in it, in an import statement, absolute or relative. An absolute `import langgraph` is
    the LangGraph library, not the sub-package `recommender.langgraph`, so it is not a
    crossing.
    """
    other_package = f"{_RECOMMENDER}.{_other(backend).value}"
    files = _sources(_RECOMMENDER_DIR / backend.value)
    assert files

    crossing = sorted(
        f"{path.relative_to(_RECOMMENDER_DIR).as_posix()}: {name}"
        for path in files
        for name in _imported_names(path)
        if _is_within(name, other_package)
    )
    assert crossing == []


def test_08_run_one_call_takes_one_request_and_one_node_and_nothing_else() -> None:
    """When its signature is read, one_call_graph.run_one_call takes one request and one node.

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
    gateway_module = _RECOMMENDER_DIR / backend.value / "gateway.py"
    assert gateway_module.is_file()
    assert any(comment.startswith("# TB-2") for comment in _comments(gateway_module))


def test_10_a_readme_beside_inference_names_every_module_of_the_package() -> None:
    """Given the recommender package, a README.md beside inference.py names every module of it.

    Reading: every source file of the package, at any depth, is named in the README by one
    of the names `_names_for` gives, such as `openrouter/gateway.py` or `transport.py`. A
    sub-package is named by its folder, its `__init__.py` or its dotted name. The package's
    own `__init__.py` is the package the README describes, so it is not listed. The
    `schemas/` folder holds no Python (criterion 1), so it adds no module.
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
