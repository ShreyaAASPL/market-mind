"""Shared fixtures for the invariant tests: run a tool against a scratch tree.

Each test seeds one fault in a scratch directory and expects the real check, with
the real configuration of this repository, to fail (doc 09 E-62, E-114).
"""

import shutil
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

import pytest

Runner = Callable[[list[str], Path], subprocess.CompletedProcess[str]]

# The import checker is run as Python code, not through its launcher: some machines
# block the unsigned launcher programs that a virtual environment generates.
LINT_IMPORTS = [
    sys.executable,
    "-c",
    "from importlinter.cli import lint_imports_command; lint_imports_command()",
]


@pytest.fixture(scope="session")
def repo_root() -> Path:
    """Return the root of the repository, two levels above this directory."""
    return Path(__file__).resolve().parents[2]


@pytest.fixture
def run_tool() -> Runner:
    """Return a function that runs a command and reports its exit code without raising."""

    def run(args: list[str], cwd: Path) -> subprocess.CompletedProcess[str]:
        return subprocess.run(args, cwd=cwd, capture_output=True, text=True, check=False)

    return run


def tool_path(name: str) -> str:
    """Return the path of a tool installed beside this Python, or fail with a message.

    Raises:
        FileNotFoundError: the tool is not installed. The check must not pass by skipping.
    """
    found = shutil.which(name, path=str(Path(sys.executable).parent)) or shutil.which(name)
    if found is None:
        message = f"{name} is not installed; the invariant test cannot run (see CONTRIBUTING)."
        raise FileNotFoundError(message)
    return found
