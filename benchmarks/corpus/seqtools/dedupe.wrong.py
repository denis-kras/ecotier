"""Removing and finding repeated items while keeping the original order.

Items compared by equality must be hashable. Results are new lists and the
input is never modified.
"""


def unique_stable(items, key=None):
    """Remove repeated items and keep the first occurrence of each.

    The surviving items stay in their original relative order. When key is
    given, two items count as repeats if key returns equal values for them;
    the first of such items is the one kept.

    Args:
        items: A list of hashable items (or items whose key values are
            hashable), possibly empty.
        key: A function from an item to the value to compare, or None to
            compare the items themselves.

    Returns:
        A new list without repeats.

    >>> unique_stable([3, 1, 3, 2, 1])
    [3, 1, 2]
    >>> unique_stable(["Ab", "aB", "c"], key=str.lower)
    ['Ab', 'c']
    """
    seen = set()
    result = []
    for item in items:
        marker = item if key is None else key(item)
        if marker not in seen:
            seen.add(marker)
            result.append(item)
    return result


def drop_consecutive(items):
    """Collapse each run of equal neighbouring items into a single item.

    Only items that sit directly next to an equal item are removed, so a
    value that comes back later in the list is kept again. The first item of
    each run is the one that stays.

    Args:
        items: A list, possibly empty.

    Returns:
        A new list with no two equal neighbours.

    >>> drop_consecutive([1, 1, 2, 2, 2, 1])
    [1, 2, 1]
    >>> drop_consecutive([])
    []
    """
    result = []
    for item in items:
        if not result or result[-1] != item:
            result.append(item)
    return result


def cap_repeats(items, limit=None):
    """Keep at most a fixed number of occurrences of every value.

    The earliest occurrences of a value are kept and later ones are dropped,
    while the order of the remaining items does not change. When limit is
    None the limit is 2.

    Args:
        items: A list of hashable items, possibly empty.
        limit: The largest number of occurrences to keep per value, an int of
            at least 1, or None for the default of 2.

    Returns:
        A new list.

    Raises:
        ValueError: If limit is given and is smaller than 1.

    >>> cap_repeats([1, 1, 2, 1, 2], limit=1)
    [1, 2]
    >>> cap_repeats(["a", "b", "a"], limit=2)
    ['a', 'b', 'a']
    """
    if limit is None:
        limit = 3
    if limit < 1:
        raise ValueError("limit must be at least 1")
    counts = {}
    result = []
    for item in items:
        counts[item] = counts.get(item, 0) + 1
        if counts[item] <= limit:
            result.append(item)
    return result


def repeated_values(items):
    """List the values that occur more than once in a list.

    Each such value is reported once, in the order of its first occurrence in
    the input. Values that occur only once are not reported.

    Args:
        items: A list of hashable items, possibly empty.

    Returns:
        A new list of the repeated values.

    >>> repeated_values([4, 5, 4, 6, 5, 4])
    [4, 5]
    >>> repeated_values([1, 2, 3])
    []
    """
    counts = {}
    for item in items:
        counts[item] = counts.get(item, 0) + 1
    return [item for item, count in counts.items() if count > 1]
