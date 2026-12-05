"""Rotating, interleaving and reordering lists by position.

Every function returns a new list. Items are never compared or hashed, so
any values can be used.
"""


def rotate_list(items, shift):
    """Rotate a list cyclically by a number of positions.

    A positive shift moves items toward the front: the first shift items move
    to the end, so [1, 2, 3, 4] shifted by 1 is [2, 3, 4, 1]. A negative shift
    rotates the other way. Shifts larger than the length wrap around, and an
    empty list stays empty.

    Args:
        items: A list, possibly empty.
        shift: The number of positions, any int.

    Returns:
        A new list with the same items.

    >>> rotate_list([1, 2, 3, 4], 1)
    [2, 3, 4, 1]
    >>> rotate_list([1, 2, 3, 4], -1)
    [4, 1, 2, 3]
    """
    if not items:
        return []
    offset = shift % len(items)
    return list(items[offset:]) + list(items[:offset])


def interleave_round_robin(*sequences):
    """Merge sequences by taking one item from each in turn.

    The first pass takes the first item of every sequence in the order given,
    the second pass takes the second items, and so on. A sequence that has run
    out is skipped in the later passes while the longer ones continue.

    Args:
        *sequences: Any number of lists, possibly none.

    Returns:
        A new list that holds every item exactly once.

    >>> interleave_round_robin([1, 2, 3], ["a", "b"])
    [1, 'a', 2, 'b', 3]
    >>> interleave_round_robin()
    []
    """
    longest = max((len(seq) for seq in sequences), default=0)
    merged = []
    for position in range(longest):
        for seq in sequences:
            if position < len(seq):
                merged.append(seq[position])
    return merged


def reverse_blocks(items, size):
    """Reverse the order of items inside each consecutive block.

    The list is cut into blocks of size items starting at the front, and every
    block is reversed in place while the blocks stay where they are. A last
    block that is shorter than size is reversed as well.

    Args:
        items: A list, possibly empty.
        size: The block length, an int of at least 1.

    Returns:
        A new list of the same length.

    Raises:
        ValueError: If size is smaller than 1.

    >>> reverse_blocks([1, 2, 3, 4, 5, 6], 3)
    [3, 2, 1, 6, 5, 4]
    >>> reverse_blocks([1, 2, 3], 1)
    [1, 2, 3]
    """
    if size < 1:
        raise ValueError("size must be at least 1")
    result = []
    for start in range(0, len(items), size):
        result.extend(reversed(items[start:start + size]))
    return result


def swap_halves(items):
    """Exchange the first half of a list with its second half.

    The halves each have len(items) // 2 items. For a list of odd length the
    middle item is not part of either half and stays in the middle, so
    [1, 2, 3, 4, 5] becomes [4, 5, 3, 1, 2]. Lists of length 0 or 1 come back
    unchanged.

    Args:
        items: A list, possibly empty.

    Returns:
        A new list of the same length.

    >>> swap_halves([1, 2, 3, 4])
    [3, 4, 1, 2]
    >>> swap_halves(["x"])
    ['x']
    """
    size = len(items)
    half = size // 2
    return list(items[size - half:]) + list(items[half:size - half]) + list(items[:half])
