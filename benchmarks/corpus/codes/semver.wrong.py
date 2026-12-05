"""Dotted version strings such as "1.4.2" or "v2.0", compared as numbers.

A version is one to four numeric components separated by dots.
"""

_PARTS = ("major", "minor", "patch")


def parse_version(text):
    """Split a version string into a tuple of ints.

    A single leading "v" or "V" is removed first. Each component must be one
    or more ASCII digits, and leading zeros are allowed, so "1.02" is (1, 2).
    The tuple has exactly as many items as the text has components.

    Args:
        text: The version string.

    Returns:
        A tuple of 1 to 4 ints.

    Raises:
        ValueError: If a component is empty or not numeric, or there are more
            than four components.

    >>> parse_version("v1.10.3")
    (1, 10, 3)
    >>> parse_version("2")
    (2,)
    """
    body = text[1:] if text[:1] in ("v", "V") else text
    items = body.split(".")
    if len(items) > 4 or not all(i.isascii() and i.isdigit() for i in items):
        raise ValueError("bad version: %r" % (text,))
    return tuple(int(i) for i in items)


def compare_versions(first, second):
    """Compare two version strings by their numeric components.

    Components are compared from the left as numbers, so "1.10" is newer than
    "1.9". A version with fewer components is padded with zeros, which makes
    "1.2" and "1.2.0" equal.

    Args:
        first: A version string.
        second: A version string.

    Returns:
        -1 if first is older, 0 if they are equal and 1 if first is newer.

    Raises:
        ValueError: If either string is not a valid version.

    >>> compare_versions("1.10", "1.9")
    1
    >>> compare_versions("2.0", "2.0.0")
    0
    """
    left, right = parse_version(first), parse_version(second)
    size = max(len(left), len(right))
    left += (0,) * (size - len(left))
    right += (0,) * (size - len(right))
    return (left > right) - (left < right)


def bump_version(version, part):
    """Raise one part of a version and reset the parts after it.

    The result always has three components written as "major.minor.patch"
    with no "v". A version with fewer components is padded with zeros first.
    Raising "major" sets minor and patch to 0, and raising "minor" sets patch
    to 0.

    Args:
        version: A version string with at most three components.
        part: One of "major", "minor" or "patch".

    Returns:
        The new version string.

    Raises:
        ValueError: If part is not a valid name or version is not valid.

    >>> bump_version("1.4.7", "minor")
    '1.5.0'
    >>> bump_version("v2", "patch")
    '2.0.1'
    """
    if part not in _PARTS:
        raise ValueError("part must be major, minor or patch")
    numbers = list(parse_version(version))
    if len(numbers) > 3:
        raise ValueError("too many components")
    numbers += [0] * (3 - len(numbers))
    where = _PARTS.index(part)
    numbers[where] += 1
    numbers[where + 1:] = [0] * (2 - where)
    return ".".join(str(n) for n in numbers)


def max_version(versions):
    """Pick the newest version from a list.

    Versions are compared as by compare_versions. When several entries are
    equal and newest, the one that comes first in the list is returned, and it
    is returned exactly as it was written.

    Args:
        versions: A non-empty list of version strings.

    Returns:
        One of the strings from the list.

    Raises:
        ValueError: If the list is empty or an entry is invalid.

    >>> max_version(["1.9", "1.10", "1.2.5"])
    '1.10'
    >>> max_version(["v3.0"])
    'v3.0'
    """
    if not versions:
        raise ValueError("versions must not be empty")
    best = versions[0]
    parse_version(best)
    for item in versions[1:]:
        if compare_versions(item, best) >= 0:
            best = item
    return best
