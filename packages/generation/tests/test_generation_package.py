"""Unit test: the generation package imports and declares a version (ST-101)."""

import mm_generation


def test_version_is_declared() -> None:
    """The package carries the version string of the skeleton."""
    assert mm_generation.__version__ == "0.0.0"
