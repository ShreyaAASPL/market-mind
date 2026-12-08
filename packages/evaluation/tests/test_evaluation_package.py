"""Unit test: the evaluation package imports and declares a version (ST-101)."""

import mm_evaluation


def test_version_is_declared() -> None:
    """The package carries the version string of the skeleton."""
    assert mm_evaluation.__version__ == "0.0.0"
