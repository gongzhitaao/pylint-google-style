"""Tests for the release bump level."""

import pytest
import release_level


@pytest.mark.parametrize(
    ("names", "expected"),
    [
        ([], None),
        ([".gitkeep"], None),
        ([".gitkeep", "3.fixed.md"], "patch"),
        (["3.security.md", "+x.deprecated.md"], "patch"),
        (["3.fixed.md", "4.added.md"], "minor"),
        (["5.changed.md"], "minor"),
        (["5.removed.2.md"], "minor"),
        (["README.md"], None),
    ],
)
def test_release_level(names, expected):
    assert release_level.release_level(names) == expected


def test_unknown_type_raises():
    with pytest.raises(ValueError, match="unknown changelog fragment type"):
        release_level.release_level(["3.feature.md"])
