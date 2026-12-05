"""Run-length encoding and run statistics for sequences.

A run is a maximal stretch of equal neighbouring items. The functions do not
modify their arguments.
"""


def rle_encode(items):
    """Encode a list as (item, count) pairs, one pair per run.

    The pairs are in input order, every count is at least 1, and equal items
    that are not neighbours form separate runs. An empty list gives an empty
    list.

    Args:
        items: A list, possibly empty.

    Returns:
        A list of (item, count) tuples.

    >>> rle_encode(["a", "a", "b", "a"])
    [('a', 2), ('b', 1), ('a', 1)]
    >>> rle_encode([])
    []
    """
    runs = []
    for item in items:
        if runs and runs[-1][0] == item:
            runs[-1][1] += 1
        else:
            runs.append([item, 1])
    return [(item, count) for item, count in runs]


def rle_decode(pairs):
    """Expand (item, count) pairs back into a flat list.

    Each item is repeated count times, in the order of the pairs. A count of 0
    is allowed and contributes nothing, and neighbouring pairs with equal items
    are simply concatenated.

    Args:
        pairs: A list of (item, count) pairs with int counts of 0 or more.

    Returns:
        The expanded list.

    Raises:
        ValueError: If a count is negative.

    >>> rle_decode([("x", 3), ("y", 1)])
    ['x', 'x', 'x', 'y']
    >>> rle_decode([("x", 0)])
    []
    """
    result = []
    for item, count in pairs:
        if count < 0:
            raise ValueError("count must not be negative")
        result.extend([item] * count)
    return result


def longest_run(items):
    """Find the longest run of equal neighbouring items.

    The answer is the item together with the length of its run. When several
    runs share the greatest length, the earliest of them in the list is
    reported. An empty list has no run and gives None.

    Args:
        items: A list, possibly empty.

    Returns:
        An (item, length) tuple, or None for an empty list.

    >>> longest_run([1, 1, 2, 2, 2, 3])
    (2, 3)
    >>> longest_run([])
    """
    best = None
    for item, count in rle_encode(items):
        if best is None or count >= best[1]:
            best = (item, count)
    return best


def rle_text(text):
    """Compress a string into counts followed by characters.

    Each run of the same character becomes its decimal length and then the
    character, so "aaab" turns into "3a1b". A single character is still written
    with the count 1. An empty string gives an empty string.

    Args:
        text: A string without digit characters.

    Returns:
        The compressed string.

    Raises:
        ValueError: If text contains a digit.

    >>> rle_text("aaabcc")
    '3a1b2c'
    >>> rle_text("")
    ''
    """
    if any(ch.isdigit() for ch in text):
        raise ValueError("text must not contain digits")
    return "".join(f"{count}{ch}" for ch, count in rle_encode(text))
