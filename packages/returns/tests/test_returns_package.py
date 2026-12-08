"""Unit test: the returns package imports and declares a version (ST-101)."""

import mm_returns


def test_version_is_declared() -> None:
    """The package carries the version string of the skeleton."""
    assert mm_returns.__version__ == "0.0.0"
