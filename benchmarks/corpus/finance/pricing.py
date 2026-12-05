"""Setting and discounting prices from costs, in dollars.

Markup is a percentage of the cost. Margin is a percentage of the selling
price. The two are different numbers for the same price.
"""

from fractions import Fraction


def price_from_markup(cost, markup_pct):
    """Return the selling price for a cost plus a percentage markup.

    The price is cost * (1 + markup_pct / 100), rounded to 2 decimals. A
    markup of 0 sells at cost and a negative markup sells below cost.

    Args:
        cost: Cost of the item, not negative.
        markup_pct: Markup on cost in percent.

    Returns:
        The price as a float rounded to 2 decimals.

    >>> price_from_markup(40, 25)
    50.0
    """
    return round(cost * (1 + markup_pct / 100), 2)


def price_from_margin(cost, margin_pct):
    """Return the selling price that gives a wanted margin on the price.

    The margin is a share of the selling price, so the price is
    cost / (1 - margin_pct / 100), rounded to 2 decimals.

    Args:
        cost: Cost of the item, not negative.
        margin_pct: Wanted margin in percent, from 0 up to but excluding 100.

    Returns:
        The price as a float rounded to 2 decimals.

    Raises:
        ValueError: If margin_pct is below 0 or is 100 or more.

    >>> price_from_margin(60, 40)
    100.0
    """
    if margin_pct < 0 or margin_pct >= 100:
        raise ValueError("margin_pct must be at least 0 and below 100")
    return round(cost / (1 - margin_pct / 100), 2)


def markup_to_margin(markup_pct):
    """Convert a markup on cost into the equivalent margin on price.

    The margin is markup / (100 + markup) as a percentage, rounded to 2
    decimals, so a 100 percent markup is a 50 percent margin. A markup of 0
    gives 0.0.

    Args:
        markup_pct: Markup on cost in percent, greater than -100.

    Returns:
        The margin in percent as a float rounded to 2 decimals.

    Raises:
        ValueError: If markup_pct is -100 or lower.

    >>> markup_to_margin(100)
    50.0
    """
    if markup_pct <= -100:
        raise ValueError("markup_pct must be above -100")
    return round(markup_pct / (100 + markup_pct) * 100, 2)


def max_discount_pct(price, cost, min_margin_pct):
    """Return the biggest whole-percent discount that keeps a minimum margin.

    The discounted price must still give a margin of at least min_margin_pct,
    and a price exactly on the limit is allowed. The discount is rounded down
    to a whole percent and is 0 when even the full price is below the minimum
    margin. It is capped at 50 percent, even if a bigger discount would keep
    the margin.

    Args:
        price: Full selling price, greater than 0.
        cost: Cost of the item, not negative.
        min_margin_pct: Lowest allowed margin in percent, from 0 to below 100.

    Returns:
        The discount as an int from 0 to 50.

    >>> max_discount_pct(100, 60, 20)
    25
    >>> max_discount_pct(100, 90, 20)
    0
    """
    margin = 1 - Fraction(str(min_margin_pct)) / 100
    floor_price = Fraction(str(cost)) / margin
    discount = int((1 - floor_price / Fraction(str(price))) * 100)
    if discount < 0:
        return 0
    return min(discount, 50)
