"""INV-024: the import check fails when a package crosses the line (ST-101, criterion 3)."""

import os
import shutil
from pathlib import Path

import pytest

from .conftest import LINT_IMPORTS, Runner

PACKAGES = ("mm_generation", "mm_evaluation", "mm_returns")


def build_tree(target: Path, repo_root: Path, bad_file: tuple[str, str] | None) -> None:
    """Make three empty packages with the repository's own contracts, plus one bad file."""
    for package in PACKAGES:
        (target / package).mkdir()
        (target / package / "__init__.py").write_text("")
    shutil.copy(repo_root / ".importlinter", target / ".importlinter")
    if bad_file is not None:
        package, imported = bad_file
        (target / package / "crossing.py").write_text(f"import {imported}\n")


def check_imports(target: Path, run_tool: Runner, monkeypatch: pytest.MonkeyPatch) -> int:
    """Run the import checker in the scratch tree and return its exit code."""
    monkeypatch.setenv("PYTHONPATH", str(target) + os.pathsep + os.environ.get("PYTHONPATH", ""))
    return run_tool(LINT_IMPORTS, target).returncode


def test_a_clean_tree_passes(
    tmp_path: Path, repo_root: Path, run_tool: Runner, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Without a crossing import, the contracts hold."""
    build_tree(tmp_path, repo_root, None)
    assert check_imports(tmp_path, run_tool, monkeypatch) == 0


@pytest.mark.parametrize(
    "crossing",
    [
        ("mm_evaluation", "mm_generation"),
        ("mm_generation", "mm_evaluation"),
        ("mm_returns", "mm_generation"),
        ("mm_returns", "mm_evaluation"),
    ],
    ids=["eval-to-gen", "gen-to-eval", "returns-to-gen", "returns-to-eval"],
)
def test_a_crossing_import_fails(
    tmp_path: Path,
    repo_root: Path,
    run_tool: Runner,
    monkeypatch: pytest.MonkeyPatch,
    crossing: tuple[str, str],
) -> None:
    """Each forbidden import turns the check red."""
    build_tree(tmp_path, repo_root, crossing)
    assert check_imports(tmp_path, run_tool, monkeypatch) != 0
