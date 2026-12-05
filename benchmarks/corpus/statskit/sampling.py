"""Deterministic sampling: picking items from a list without randomness.

Every function selects by position or by group label only, so the same
input always gives the same sample. Inputs are never modified.
"""


def every_nth(values, step, offset=0):
    """Return every step-th item, starting at a given position.

    The items taken are those at positions offset, offset + step,
    offset + 2 * step and so on, as long as they exist. The offset
    defaults to 0, which makes the first item the first one taken.

    Args:
        values: A list of any items.
        step: The distance between taken positions, a positive int.
        offset: The position of the first item taken, an int from 0 up.
            Defaults to 0.

    Returns:
        A new list of the selected items in their original order.

    Raises:
        ValueError: If step is below 1 or offset is negative.

    >>> every_nth([10, 20, 30, 40, 50], 2)
    [10, 30, 50]
    >>> every_nth(list("abcdef"), 3)
    ['a', 'd']
    """
    if step < 1 or offset < 0:
        raise ValueError("step must be at least 1 and offset not negative")
    return list(values[offset::step])


def systematic_sample(values, k):
    """Return k items spread evenly over the list.

    The items taken are those at positions floor(i * n / k) for i from 0
    to k - 1, where n is the length of the list. The first item is always
    taken when k is at least 1. With k equal to n every item is returned.

    Args:
        values: A list of any items.
        k: How many items to take, an int from 0 to len(values).

    Returns:
        A new list of k items in their original order.

    Raises:
        ValueError: If k is negative or larger than len(values).

    >>> systematic_sample(list(range(10)), 4)
    [0, 2, 5, 7]
    >>> systematic_sample(["x", "y"], 2)
    ['x', 'y']
    """
    n = len(values)
    if k < 0 or k > n:
        raise ValueError("k must be between 0 and len(values)")
    return [values[i * n // k] for i in range(k)]


def stratified_take(values, groups, per_group):
    """Return the first few items of every group.

    The list groups holds one label per item. For each label, the first
    per_group items that carry it are kept, counted in list order. Groups
    with fewer items keep all of theirs. The kept items stay in their
    original order, mixed across groups as they were.

    Args:
        values: A list of any items.
        groups: A list of hashable labels, as long as values.
        per_group: How many items to keep per label, an int from 0 up.

    Returns:
        A new list of the kept items.

    Raises:
        ValueError: If the lists differ in length or per_group is negative.

    >>> stratified_take([1, 2, 3, 4, 5], "aabab", 2)
    [1, 2, 3, 5]
    >>> stratified_take([1, 2], "aa", 0)
    []
    """
    if len(values) != len(groups) or per_group < 0:
        raise ValueError("lists must have equal length and per_group >= 0")
    seen = {}
    kept = []
    for item, label in zip(values, groups):
        seen[label] = seen.get(label, 0) + 1
        if seen[label] <= per_group:
            kept.append(item)
    return kept


def head_tail_sample(values, n):
    """Return items from the start and the end of the list.

    The sample holds the first ceil(n / 2) items followed by the last
    floor(n / 2) items, so an odd n takes the extra item from the start.
    If n is at least len(values) the whole list is returned as a copy.

    Args:
        values: A list of any items.
        n: The sample size, an int that is not negative.

    Returns:
        A new list of at most n items.

    Raises:
        ValueError: If n is negative.

    >>> head_tail_sample(list(range(10)), 4)
    [0, 1, 8, 9]
    >>> head_tail_sample([1, 2, 3], 5)
    [1, 2, 3]
    """
    if n < 0:
        raise ValueError("n must not be negative")
    if n >= len(values):
        return list(values)
    head = (n + 1) // 2
    tail = n // 2
    return list(values[:head]) + (list(values[-tail:]) if tail else [])
