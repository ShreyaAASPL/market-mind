"""A planted secret is found by the scan (ST-101, criterion 5; doc 09 E-75, E-76)."""

import hashlib
from pathlib import Path

from .conftest import Runner, tool_path


def scan(target: Path, run_tool: Runner) -> int:
    """Scan a scratch directory without git, and return the scanner's exit code."""
    command = [tool_path("gitleaks"), "dir", "--no-banner", "--redact", str(target)]
    return run_tool(command, target).returncode


def test_a_clean_tree_passes(tmp_path: Path, run_tool: Runner) -> None:
    """The baseline: text with no secret passes."""
    (tmp_path / "note.txt").write_text("nothing secret here\n")
    assert scan(tmp_path, run_tool) == 0


def test_a_planted_secret_fails(tmp_path: Path, run_tool: Runner) -> None:
    """A token-shaped string turns the scan red. It is built at run time, so none is committed."""
    token = "ghp_" + hashlib.sha256(b"planted test value").hexdigest()[:36]
    (tmp_path / "leak.txt").write_text(f"token = {token}\n")
    assert scan(tmp_path, run_tool) != 0
