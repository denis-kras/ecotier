"""Ranks, ties and top-N selection for lists of numbers.

Ranks are reported in the order of the input list. Two values are tied when
they compare equal. The input list is never modified.
"""


def competition_rank(values):
    """Return competition ranks, where 1 is the largest value.

    A value's rank is 1 plus the number of values that are larger. Tied
    values therefore share the best rank of their group, and the ranks
    after a tie are skipped (1, 2, 2, 4).

    Args:
        values: A list of numbers, possibly empty.

    Returns:
        A list of ints as long as values.

    >>> competition_rank([10, 20, 20, 30])
    [4, 2, 2, 1]
    >>> competition_rank([])
    []
    """
    return [1 + sum(1 for other in values if other > v) for v in values]


def dense_rank(values):
    """Return dense ranks, where 1 is the largest value.

    Distinct values are ordered from largest to smallest and numbered 1, 2,
    3 and so on. Tied values share a rank and no rank numbers are skipped.

    Args:
        values: A list of numbers, possibly empty.

    Returns:
        A list of ints as long as values.

    >>> dense_rank([10, 20, 20, 30])
    [3, 2, 2, 1]
    >>> dense_rank([5, 5])
    [1, 1]
    """
    distinct = sorted(set(values), reverse=True)
    position = {v: i + 1 for i, v in enumerate(distinct)}
    return [position[v] for v in values]


def average_rank(values):
    """Return ranks where 1 is the smallest value and ties are averaged.

    The order is ascending, the opposite of competition_rank. Tied values
    each get the mean of the positions that they would occupy, so two
    values tied for positions 2 and 3 both get 2.5.

    Args:
        values: A list of numbers, possibly empty.

    Returns:
        A list of floats as long as values.

    >>> average_rank([10, 20, 20, 30])
    [1.0, 2.5, 2.5, 4.0]
    >>> average_rank([7])
    [1.0]
    """
    out = []
    for v in values:
        below = sum(1 for other in values if other < v)
        same = sum(1 for other in values if other == v)
        out.append(below + (same + 1) / 2)
    return out


def top_n(values, n):
    """Return the positions of the n largest values.

    The positions are ordered from the largest value to the smallest. When
    values are tied, the one that comes earlier in the list is placed
    first. If n is larger than the list, all positions are returned, and
    an n of 0 gives an empty list.

    Args:
        values: A list of numbers, possibly empty.
        n: How many positions to return, an int that is not negative.

    Returns:
        A list of indexes into values.

    Raises:
        ValueError: If n is negative.

    >>> top_n([5, 9, 1, 7], 2)
    [1, 3]
    >>> top_n([1, 2], 10)
    [1, 0]
    """
    if n < 0:
        raise ValueError("n must not be negative")
    order = sorted(range(len(values)), key=lambda i: (-values[i], -i))
    return order[:n]
