"""Rounding rules for tax amounts that come out as fractions of a cent.

Every function works on exact integer fractions, so there is no float error.
Denominators and steps must be positive.
"""


def round_half_up(numerator, denominator):
    """Round a fraction to a whole number, halves going away from zero.

    A fraction that lies exactly halfway between two integers is rounded to
    the one that is further from zero. Negative numerators are rounded
    symmetrically: the result for -n is minus the result for n.

    Args:
        numerator: The numerator, an int that may be negative.
        denominator: The denominator, a positive int.

    Returns:
        The rounded value as an int.

    Raises:
        ValueError: If denominator is not positive.

    >>> round_half_up(5, 2)
    3
    >>> round_half_up(7, 3)
    2
    """
    if denominator <= 0:
        raise ValueError("denominator must be positive")
    size = abs(numerator)
    rounded = (2 * size + denominator) // (2 * denominator)
    return -rounded if numerator < 0 else rounded


def round_half_even(numerator, denominator):
    """Round a non-negative fraction to a whole number, halves to even.

    A fraction exactly halfway between two integers is rounded to the even
    one, so 2.5 becomes 2 and 3.5 becomes 4. Every other fraction is rounded
    to the nearest integer.

    Args:
        numerator: The numerator, an int that is not negative.
        denominator: The denominator, a positive int.

    Returns:
        The rounded value as an int.

    Raises:
        ValueError: If numerator is negative or denominator is not positive.

    >>> round_half_even(5, 2)
    2
    >>> round_half_even(7, 2)
    4
    """
    if numerator < 0 or denominator <= 0:
        raise ValueError("need numerator >= 0 and denominator > 0")
    whole, rest = divmod(numerator, denominator)
    twice = 2 * rest
    if twice > denominator or (twice == denominator and whole % 2 == 1):
        whole += 1
    return whole


def round_to_step(cents, step):
    """Round an amount to the nearest multiple of a step.

    The step is the smallest coin or note unit, for example 5 cents. An amount
    exactly halfway between two multiples is rounded up to the larger one.

    Args:
        cents: The amount in cents, an int that is not negative.
        step: The step in cents, a positive int.

    Returns:
        The rounded amount in cents, a multiple of step.

    Raises:
        ValueError: If cents is negative or step is not positive.

    >>> round_to_step(1237, 5)
    1235
    >>> round_to_step(1238, 5)
    1240
    """
    if cents < 0 or step <= 0:
        raise ValueError("need cents >= 0 and step > 0")
    count, rest = divmod(cents, step)
    if 2 * rest >= step:
        count += 1
    return count * step


def distribute_tax(total, weights):
    """Split a tax total over lines in proportion to their weights.

    Every line first gets its proportional share rounded down. The cents that
    are left over are then given out one each, to the lines with the largest
    fractional remainder first. Lines with equal remainders are served in list
    order, earlier ones first. The shares always add up to the total.

    Args:
        total: The amount to split in cents, an int that is not negative.
        weights: A list of non-negative ints that are not all 0.

    Returns:
        A list of shares in cents, one per weight.

    Raises:
        ValueError: If the weights add up to 0.

    >>> distribute_tax(100, [1, 1, 1])
    [34, 33, 33]
    >>> distribute_tax(10, [3, 1])
    [8, 2]
    """
    whole = sum(weights)
    if whole <= 0:
        raise ValueError("weights must add up to more than 0")
    shares = [total * weight // whole for weight in weights]
    order = sorted(range(len(weights)), key=lambda i: (-(total * weights[i] % whole), i))
    for index in order[: total - sum(shares)]:
        shares[index] += 1
    return shares
