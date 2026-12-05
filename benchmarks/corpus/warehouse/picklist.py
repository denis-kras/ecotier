"""Building pick lists for a warehouse with numbered aisles and bays.

A location is an aisle number and a bay number, both positive ints. Quantities
are whole units. The functions never change the lists that are passed in.
"""


def sort_pick_lines(lines):
    """Order pick lines into a walking route through the aisles.

    Each line is a tuple (aisle, bay, sku, qty). Aisles are visited in
    ascending order. In an odd-numbered aisle the bays are visited in
    ascending order, and in an even-numbered aisle they are visited in
    descending order, so the picker walks up one aisle and back down the next.
    Lines at the same aisle and bay keep their input order.

    Args:
        lines: A list of (aisle, bay, sku, qty) tuples, possibly empty.

    Returns:
        A new list with the same tuples in route order.

    >>> sort_pick_lines([(3, 2, "B", 1), (1, 5, "A", 2), (1, 1, "C", 4)])
    [(1, 1, 'C', 4), (1, 5, 'A', 2), (3, 2, 'B', 1)]
    >>> sort_pick_lines([])
    []
    """
    def key(line):
        aisle, bay = line[0], line[1]
        return (aisle, bay if aisle % 2 == 1 else -bay)

    return sorted(lines, key=key)


def merge_lines(lines):
    """Combine pick lines that ask for the same sku into one line.

    Each line is a tuple (sku, qty). The quantities of equal skus are added
    together. The merged lines are listed in the order in which each sku first
    appears in the input.

    Args:
        lines: A list of (sku, qty) tuples, possibly empty.

    Returns:
        A list of (sku, total_qty) tuples with one entry per sku.

    >>> merge_lines([("A", 2), ("B", 1), ("A", 3)])
    [('A', 5), ('B', 1)]
    >>> merge_lines([])
    []
    """
    totals = {}
    for sku, qty in lines:
        totals[sku] = totals.get(sku, 0) + qty
    return list(totals.items())


def split_batches(lines, max_lines):
    """Cut a pick list into batches that each hold at most max_lines lines.

    The lines are taken in their given order. Every batch except possibly the
    last holds exactly max_lines lines. An empty list gives no batches.

    Args:
        lines: A list of pick lines of any kind.
        max_lines: The largest number of lines in a batch, an int of at least
            1.

    Returns:
        A list of lists of lines.

    Raises:
        ValueError: If max_lines is less than 1.

    >>> split_batches([1, 2, 3, 4, 5], 2)
    [[1, 2], [3, 4], [5]]
    >>> split_batches([], 3)
    []
    """
    if max_lines < 1:
        raise ValueError("max_lines must be at least 1")
    return [list(lines[i:i + max_lines]) for i in range(0, len(lines), max_lines)]


def short_picks(lines, stock):
    """List the skus that cannot be picked in full from the stock on hand.

    Each line is a tuple (sku, qty) and stock maps a sku to the units on hand.
    A sku is short when its requested quantity is more than its stock, and a
    sku that is missing from stock has 0 units. Requests for the same sku are
    not added together. Each short sku is listed once, in alphabetical order.

    Args:
        lines: A list of (sku, qty) tuples, possibly empty.
        stock: A dict from sku to units on hand.

    Returns:
        A sorted list of the short skus.

    >>> short_picks([("A", 5), ("B", 2)], {"A": 4, "B": 2})
    ['A']
    >>> short_picks([("Z", 1)], {})
    ['Z']
    """
    short = {sku for sku, qty in lines if qty > stock.get(sku, 0)}
    return sorted(short)
