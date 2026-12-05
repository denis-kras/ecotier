"""Cash rounding for tills that have no small coins, in whole cents.

Cash payments are rounded to a multiple of a step (5 cents by default).
Card payments are never rounded, so none of this applies to them.
"""


def round_cash(cents, step=5):
    """Round an amount to the nearest multiple of the cash step.

    The nearest multiple of step is returned. An amount exactly halfway
    between two multiples is rounded up, towards the larger one. An amount
    that already is a multiple is unchanged.

    Args:
        cents: The amount in cents, an int that is not negative.
        step: The smallest cash unit in cents, a positive int. Defaults to 5.

    Returns:
        The rounded amount in cents as an int.

    Raises:
        ValueError: If cents is negative or step is not positive.

    >>> round_cash(103)
    105
    >>> round_cash(101)
    100
    """
    if cents < 0 or step <= 0:
        raise ValueError("cents must not be negative and step must be positive")
    return (cents * 2 + step - 1) // (2 * step) * step


def cash_total(prices_cents, step=5):
    """Return what a customer pays in cash for a basket of items.

    The prices are added up first and only the total is rounded, once, to the
    nearest multiple of step. Rounding every price on its own would give a
    different total. Halfway totals are rounded up. An empty basket costs 0.

    Args:
        prices_cents: A list of item prices in cents, each not negative.
        step: The smallest cash unit in cents, a positive int. Defaults to 5.

    Returns:
        The cash total in cents as an int.

    >>> cash_total([102, 102, 102])
    305
    >>> cash_total([])
    0
    """
    total = sum(prices_cents)
    below = total - total % step
    if (total - below) * 2 >= step:
        return below + step
    return below


def rounding_adjustment(total_cents, step=5):
    """Return how much cash rounding changes a total.

    The value is the rounded total minus the exact total, so it is negative
    when the customer pays less and positive when the customer pays more. It
    is 0 for a total that is already a multiple of step. Halfway totals round
    up, so their adjustment is positive.

    Args:
        total_cents: The exact total in cents, not negative.
        step: The smallest cash unit in cents, a positive int. Defaults to 5.

    Returns:
        The signed adjustment in cents as an int.

    >>> rounding_adjustment(1002)
    -2
    >>> rounding_adjustment(1003)
    2
    """
    leftover = total_cents % step
    if leftover * 2 < step:
        return -leftover
    return step - leftover


def change_coins(cents, coins=(200, 100, 50, 20, 10, 5)):
    """Pay out an amount of change using as few of the largest coins as possible.

    Coins are taken greedily from the largest denomination to the smallest.
    Any remainder smaller than the smallest coin is not paid out. The list is
    in the order the coins are taken, largest first, one entry per coin.

    Args:
        cents: The change owed in cents, not negative.
        coins: Coin values in cents, largest first. Defaults to
            (200, 100, 50, 20, 10, 5).

    Returns:
        A list of coin values in cents, possibly empty.

    >>> change_coins(185)
    [100, 50, 20, 10, 5]
    >>> change_coins(4)
    []
    """
    paid = []
    left = cents
    for coin in coins:
        while left >= coin:
            paid.append(coin)
            left -= coin
    return paid
