"""Lint, format, type and size limits fail on a seeded fault (ST-101, criteria 4 and 6)."""

import sys
from pathlib import Path

import pytest

from .conftest import Runner

HEAD = '"""A module."""\n\n\n'
CLEAN = (
    HEAD
    + 'def double(value: int) -> int:\n    """Return twice the value."""\n    return value * 2\n'
)


def over_complex() -> str:
    """Return a function with eleven branches, over the complexity limit of 10."""
    branches = "".join(f"    if value == {n}:\n        return {n}\n" for n in range(11))
    return HEAD + f'def pick(value: int) -> int:\n    """Pick."""\n{branches}    return -1\n'


def too_many_arguments() -> str:
    """Return a function with six arguments, over the limit of 5."""
    signature = "def many(a: int, b: int, c: int, d: int, e: int, f: int) -> int:\n"
    return HEAD + signature + '    """Add."""\n    return a + b + c + d + e + f\n'


def too_many_statements() -> str:
    """Return a function with thirty-one statements, over the limit of 30."""
    lines = "    value += 1\n" * 31
    return HEAD + f'def grow(value: int) -> int:\n    """Grow."""\n{lines}    return value\n'


def check(kind: str, repo_root: Path, target: Path, run_tool: Runner) -> int:
    """Run one of the checks on a scratch file with this repository's configuration."""
    config = str(repo_root / "pyproject.toml")
    ruff = [sys.executable, "-m", "ruff"]
    commands = {
        "lint": [*ruff, "check", "--no-cache", "--config", config, str(target)],
        "format": [*ruff, "format", "--check", "--config", config, str(target)],
        "types": [sys.executable, "-m", "mypy", "--config-file", config, target.name],
    }
    return run_tool(commands[kind], target.parent).returncode


@pytest.mark.parametrize("kind", ["lint", "format", "types"])
def test_a_clean_module_passes(
    kind: str, tmp_path: Path, repo_root: Path, run_tool: Runner
) -> None:
    """The baseline: a clean module passes every check, so a failure below is the fault."""
    target = tmp_path / "sample.py"
    target.write_text(CLEAN)
    assert check(kind, repo_root, target, run_tool) == 0


@pytest.mark.parametrize(
    ("kind", "source"),
    [
        ("lint", HEAD + "import os\n"),
        ("format", HEAD + 'def f( a:int )->int:\n    """Doc."""\n    return a*2\n'),
        ("types", HEAD + 'def f() -> int:\n    """Doc."""\n    return "text"\n'),
        ("lint", over_complex()),
        ("lint", too_many_arguments()),
        ("lint", too_many_statements()),
    ],
    ids=["lint-fault", "format-fault", "type-error", "complexity", "arguments", "statements"],
)
def test_a_seeded_fault_fails(
    kind: str, source: str, tmp_path: Path, repo_root: Path, run_tool: Runner
) -> None:
    """Each seeded fault turns its check red."""
    target = tmp_path / "sample.py"
    target.write_text(source)
    assert check(kind, repo_root, target, run_tool) != 0
