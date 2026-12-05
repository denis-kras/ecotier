"""Discount rules for invoices: tiers, percent off, stacking and offers.

Money is an int number of cents. Percentages are numbers from 0 to 100.
"""


def tier_discount_percent(spend_cents, tiers):
    """Return the discount percent earned by a customer's spend.

    Tiers is a list of (threshold_cents, percent) pairs in any order. The
    customer earns the percent of the tier with the highest threshold that
    the spend reaches, and a spend exactly equal to a threshold does reach
    it. A spend below every threshold, or an empty list of tiers, earns 0.

    Args:
        spend_cents: Spend in cents, an int that is not negative.
        tiers: A list of (threshold_cents, percent) pairs.

    Returns:
        The percent as a number, 0 when no tier is reached.

    >>> tier_discount_percent(60000, [(10000, 5), (50000, 10)])
    10
    >>> tier_discount_percent(5000, [(10000, 5)])
    0
    """
    best_threshold = None
    percent = 0
    for threshold, tier_percent in tiers:
        reached = spend_cents >= threshold
        if reached and (best_threshold is None or threshold > best_threshold):
            best_threshold = threshold
            percent = tier_percent
    return percent


def apply_percent_off(amount_cents, percent):
    """Return the price after a percentage discount.

    The discount is amount_cents times percent divided by 100, rounded down
    to a whole cent, so a customer never receives more than the stated
    percent. The result is the amount minus that discount.

    Args:
        amount_cents: Price in cents, an int that is not negative.
        percent: Discount in whole percent, an int from 0 to 100.

    Returns:
        The discounted price in cents as an int.

    Raises:
        ValueError: If percent is below 0 or above 100.

    >>> apply_percent_off(2000, 25)
    1500
    >>> apply_percent_off(999, 100)
    0
    """
    if percent < 0 or percent > 100:
        raise ValueError("percent must be 0 to 100")
    return amount_cents - amount_cents * percent // 100


def stack_discounts(percents):
    """Combine successive percentage discounts into one equivalent percent.

    Each discount applies to the price left by the one before it, so 10 and
    20 combine to 28 and not to 30. The result is rounded to 2 decimal
    places. An empty list gives 0.0.

    Args:
        percents: A list of numbers from 0 to 100.

    Returns:
        The combined percent as a float.

    >>> stack_discounts([10, 20])
    28.0
    >>> stack_discounts([])
    0.0
    """
    remaining = 1.0
    for percent in percents:
        remaining *= 1 - percent / 100
    return round((1 - remaining) * 100, 2)


def best_offer_price(amount_cents, offers):
    """Return the lowest price the customer can get from a list of offers.

    Each offer is a pair ("percent", n) for n percent off or ("fixed", c) for
    c cents off. Only one offer is used, the one that gives the lowest price,
    and a fixed offer never takes the price below 0. With no offers the price
    is unchanged.

    Args:
        amount_cents: Price in cents, an int that is not negative.
        offers: A list of (kind, value) pairs, kind "percent" or "fixed".

    Returns:
        The lowest price in cents as an int.

    Raises:
        ValueError: If an offer has any other kind.

    >>> best_offer_price(10000, [("percent", 10), ("fixed", 500)])
    9000
    >>> best_offer_price(300, [("fixed", 500)])
    0
    """
    best = amount_cents
    for kind, value in offers:
        if kind == "percent":
            price = apply_percent_off(amount_cents, value)
        elif kind == "fixed":
            price = max(0, amount_cents - value)
        else:
            raise ValueError("unknown offer kind: " + str(kind))
        best = min(best, price)
    return best
