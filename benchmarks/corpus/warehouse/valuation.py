"""Stock valuation from purchase layers, in whole cents.

A layer is a tuple (qty, unit_cost_cents) for a lot of units bought at one
price. Layers are listed oldest first. All money values are integers in cents.
"""


def average_cost(layers):
    """Return the weighted average unit cost of all layers.

    The total cost of all layers is divided by the total quantity. The result
    is rounded half up to a whole cent, so 100.5 cents becomes 101.

    Args:
        layers: A list of (qty, unit_cost_cents) tuples with positive
            quantities.

    Returns:
        The average cost per unit in cents, an int.

    Raises:
        ValueError: If the layers are empty or the total quantity is 0.

    >>> average_cost([(10, 100), (10, 200)])
    150
    >>> average_cost([(2, 90), (1, 90)])
    90
    """
    qty = sum(q for q, _ in layers)
    if qty <= 0:
        raise ValueError("layers must hold at least one unit")
    total = sum(q * cost for q, cost in layers)
    return (2 * total + qty) // (2 * qty)


def fifo_issue_cost(layers, qty):
    """Return the cost of issuing units from stock on a first in, first out basis.

    Units are taken from the oldest layer first and then from the following
    layers, each at its own unit cost. Issuing 0 units costs 0.

    Args:
        layers: A list of (qty, unit_cost_cents) tuples, oldest first.
        qty: The number of units to issue, an int that is not negative.

    Returns:
        The total cost of the issued units in cents.

    Raises:
        ValueError: If qty is negative or larger than the units in all layers.

    >>> fifo_issue_cost([(5, 100), (5, 120)], 7)
    740
    >>> fifo_issue_cost([(5, 100)], 0)
    0
    """
    if qty < 0 or qty > sum(q for q, _ in layers):
        raise ValueError("qty must be from 0 to the units in stock")
    cost = 0
    left = qty
    for layer_qty, unit_cost in layers:
        take = min(left, layer_qty)
        cost += take * unit_cost
        left -= take
    return cost


def remaining_layers(layers, qty):
    """Return the layers that are left after a first in, first out issue.

    Fully used layers are dropped and a partly used layer keeps only its
    remaining units at the same unit cost. The remaining layers stay in their
    original order.

    Args:
        layers: A list of (qty, unit_cost_cents) tuples, oldest first.
        qty: The number of units issued, an int that is not negative and at
            most the units in all layers.

    Returns:
        A new list of (qty, unit_cost_cents) tuples.

    >>> remaining_layers([(5, 100), (5, 120)], 7)
    [(3, 120)]
    >>> remaining_layers([(5, 100)], 0)
    [(5, 100)]
    """
    left = qty
    result = []
    for layer_qty, unit_cost in layers:
        if left >= layer_qty:
            left -= layer_qty
        else:
            result.append((layer_qty - left, unit_cost))
            left = 0
    return result


def write_down(layers, market_cents):
    """Return the loss from valuing stock at the lower of cost and market.

    Each layer whose unit cost is above the market price loses the difference
    for every unit in the layer. Layers at or below the market price lose
    nothing and are never written up, so the loss is never negative.

    Args:
        layers: A list of (qty, unit_cost_cents) tuples, possibly empty.
        market_cents: The current market price per unit in cents.

    Returns:
        The total write-down in cents, an int that is not negative.

    >>> write_down([(5, 100), (5, 120)], 110)
    50
    >>> write_down([(5, 100)], 150)
    0
    """
    return sum(q * (cost - market_cents) for q, cost in layers if cost > market_cents)
