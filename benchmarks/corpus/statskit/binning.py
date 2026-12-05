"""Histogram binning: bin edges, bin lookup, counts and a bin-count rule.

A set of bins is described by its edges, a list of numbers in increasing
order. Edges e0, e1, ... define the bins [e0, e1), [e1, e2) and so on.
"""

import bisect
import math


def equal_width_edges(lo, hi, bins):
    """Return the edges of bins of equal width between lo and hi.

    The result has bins + 1 edges. Edge i is lo + (hi - lo) * i / bins. The
    first edge is exactly lo and the last edge is exactly hi.

    Args:
        lo: The lower end of the range.
        hi: The upper end of the range, which must be above lo.
        bins: The number of bins, a positive int.

    Returns:
        A list of bins + 1 floats in increasing order.

    Raises:
        ValueError: If bins is below 1 or hi is not above lo.

    >>> equal_width_edges(0, 10, 5)
    [0.0, 2.0, 4.0, 6.0, 8.0, 10.0]
    >>> equal_width_edges(-1, 1, 2)
    [-1.0, 0.0, 1.0]
    """
    if bins < 1:
        raise ValueError("bins must be at least 1")
    if hi <= lo:
        raise ValueError("hi must be above lo")
    edges = [float(lo + (hi - lo) * i / bins) for i in range(bins)]
    edges.append(float(hi))
    return edges


def bin_index(value, edges):
    """Return the index of the bin that holds the value.

    Every bin includes its lower edge and excludes its upper edge, except
    for the last bin, which also includes its upper edge. A value below the
    first edge or above the last edge belongs to no bin and gives None.

    Args:
        value: The number to place.
        edges: At least two edges in increasing order.

    Returns:
        The bin index as an int from 0 to len(edges) - 2, or None.

    Raises:
        ValueError: If there are fewer than two edges.

    >>> bin_index(4, [0, 2, 4, 6])
    2
    >>> bin_index(7, [0, 2, 4, 6])
    """
    if len(edges) < 2:
        raise ValueError("at least two edges are required")
    if value < edges[0] or value > edges[-1]:
        return None
    if value == edges[-1]:
        return len(edges) - 2
    return bisect.bisect_right(edges, value) - 1


def histogram_counts(values, edges):
    """Count how many values fall in each bin.

    Values are placed with the same rules as bin_index. Values that belong
    to no bin are left out of the counts, and nothing is raised for them.

    Args:
        values: A list of numbers, possibly empty.
        edges: At least two edges in increasing order.

    Returns:
        A list of ints, one per bin, in bin order.

    Raises:
        ValueError: If there are fewer than two edges.

    >>> histogram_counts([1, 2, 3, 6, 9], [0, 3, 6])
    [2, 2]
    >>> histogram_counts([], [0, 1, 2])
    [0, 0]
    """
    counts = [0] * (len(edges) - 1)
    for v in values:
        idx = bin_index(v, edges)
        if idx is not None:
            counts[idx] += 1
    return counts


def sturges_bin_count(n):
    """Return the number of bins that Sturges' rule suggests.

    The rule is log2(n) rounded up to a whole number, plus 1. Sturges'
    rule for a single value gives 1 bin.

    Args:
        n: The number of values, a positive int.

    Returns:
        The suggested number of bins as an int.

    Raises:
        ValueError: If n is below 1.

    >>> sturges_bin_count(8)
    4
    >>> sturges_bin_count(1)
    1
    """
    if n < 1:
        raise ValueError("n must be at least 1")
    return math.ceil(math.log2(n)) + 1
