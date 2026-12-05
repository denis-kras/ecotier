"""Break-even analysis for a small shop, with money in dollars.

Fixed costs are paid whatever is sold. Each unit sold earns its price minus
its own unit cost, which is called the contribution of that unit.
"""

import math


def contribution_margin_pct(price, unit_cost):
    """Return the share of a unit's price that is left after its unit cost.

    The value is (price - unit_cost) / price as a percentage, rounded to 2
    decimals. It is negative when the unit is sold below cost.

    Args:
        price: Selling price of one unit, greater than 0.
        unit_cost: Variable cost of one unit, not negative.

    Returns:
        The percentage as a float rounded to 2 decimals.

    Raises:
        ValueError: If price is 0 or negative.

    >>> contribution_margin_pct(40, 25)
    37.5
    """
    if price <= 0:
        raise ValueError("price must be positive")
    return round((price - unit_cost) / price * 100, 2)


def breakeven_units(fixed_costs, price, unit_cost):
    """Return the smallest whole number of units that covers the fixed costs.

    Selling exactly that many units earns at least the fixed costs back, so
    the fraction of a unit is always rounded up, never down. Fixed costs of 0
    need 0 units.

    Args:
        fixed_costs: Total fixed costs for the period, not negative.
        price: Selling price of one unit.
        unit_cost: Variable cost of one unit.

    Returns:
        The number of units as an int.

    Raises:
        ValueError: If price is not greater than unit_cost, because no number
            of units could ever break even.

    >>> breakeven_units(1000, 25, 15)
    100
    >>> breakeven_units(1005, 25, 15)
    101
    """
    if price <= unit_cost:
        raise ValueError("price must be greater than unit_cost")
    return math.ceil(fixed_costs / (price - unit_cost))


def breakeven_revenue(fixed_costs, margin_pct):
    """Return the sales revenue at which a business breaks even.

    The revenue is the fixed costs divided by the contribution margin, which
    is given as a percentage (40 means 40 percent). The result is rounded to
    2 decimals.

    Args:
        fixed_costs: Total fixed costs for the period, not negative.
        margin_pct: Contribution margin in percent, greater than 0.

    Returns:
        The break-even revenue as a float rounded to 2 decimals.

    Raises:
        ValueError: If margin_pct is 0 or negative.

    >>> breakeven_revenue(30000, 40)
    75000.0
    """
    if margin_pct <= 0:
        raise ValueError("margin_pct must be positive")
    return round(fixed_costs / (margin_pct / 100), 2)


def margin_of_safety_pct(sales, breakeven_sales):
    """Return how far sales are above the break-even point, as a percentage.

    The value is (sales - breakeven_sales) / sales * 100, rounded to 1
    decimal. It is never negative: when sales are at or below the break-even
    point the result is 0.0, not a negative number.

    Args:
        sales: Actual sales for the period, greater than 0.
        breakeven_sales: The break-even sales for the same period.

    Returns:
        The margin of safety in percent as a float rounded to 1 decimal.

    Raises:
        ValueError: If sales is 0 or negative.

    >>> margin_of_safety_pct(120000, 90000)
    25.0
    """
    if sales <= 0:
        raise ValueError("sales must be positive")
    gap = (sales - breakeven_sales) / sales * 100
    if gap < 0:
        return 0.0
    return round(gap, 1)
