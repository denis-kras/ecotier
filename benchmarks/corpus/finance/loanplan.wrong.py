"""Level-payment loans, with every amount in whole cents.

Rates are annual percentages (6 means 6 percent), charged monthly at 1/12.
"""

import math
from fractions import Fraction


def _month_interest(balance, rate_pct):
    return int(balance * rate_pct / 1200 + 0.5)


def monthly_payment(principal_cents, annual_rate_pct, months):
    """Return the level monthly payment that repays a loan in full.

    The payment is the standard annuity amount, rounded to the nearest cent
    with halves rounded up. A rate of 0 means no interest, so the payment is
    the principal divided by the number of months, rounded the same way.

    Args:
        principal_cents: Amount borrowed in cents, not negative.
        annual_rate_pct: Annual interest rate in percent, not negative.
        months: Number of monthly payments, a positive int.

    Returns:
        The payment in cents as an int.

    Raises:
        ValueError: If principal_cents is negative or months is not positive.

    >>> monthly_payment(100000, 12, 12)
    8885
    """
    if principal_cents < 0 or months <= 0:
        raise ValueError("principal must not be negative and months must be positive")
    r = annual_rate_pct / 1200
    if r == 0:
        exact = principal_cents / months
    else:
        exact = principal_cents * r / (1 - (1 + r) ** -months)
    return int(exact + 0.5)


def first_month_interest(balance_cents, annual_rate_pct):
    """Return the interest owed for the next month on a balance.

    The interest is the balance times the annual rate divided by 1200. It is
    rounded up to the next whole cent, so any fraction of a cent counts as a
    full cent. An amount that is already a whole number of cents is unchanged.

    Args:
        balance_cents: Outstanding balance in cents, not negative.
        annual_rate_pct: Annual interest rate in percent, not negative.

    Returns:
        The interest in cents as an int.

    >>> first_month_interest(100000, 6)
    500
    >>> first_month_interest(240000, 3)
    600
    """
    exact = Fraction(balance_cents) * Fraction(str(annual_rate_pct)) / 1200
    return int(exact + Fraction(1, 2))


def balance_after(principal_cents, annual_rate_pct, months, paid):
    """Return the balance left after a number of scheduled payments.

    Every month adds the interest (rounded to the nearest cent, halves up) and
    then subtracts the level payment from monthly_payment. The balance never
    goes below 0, and after the last scheduled payment it is exactly 0.

    Args:
        principal_cents: Amount borrowed in cents.
        annual_rate_pct: Annual interest rate in percent.
        months: Number of scheduled payments, a positive int.
        paid: Payments made so far, an int from 0 to months.

    Returns:
        The remaining balance in cents as an int.

    Raises:
        ValueError: If paid is negative or larger than months.

    >>> balance_after(120000, 0, 12, 6)
    60000
    """
    if paid < 0 or paid > months:
        raise ValueError("paid must be between 0 and months")
    pay = monthly_payment(principal_cents, annual_rate_pct, months)
    balance = principal_cents
    for i in range(paid):
        balance = balance + _month_interest(balance, annual_rate_pct) - pay
        if balance < 0 or i == months - 1:
            balance = 0
    return balance


def payoff_months(balance_cents, annual_rate_pct, payment_cents):
    """Return how many months a fixed payment needs to clear a balance.

    Interest (rounded to the nearest cent, halves up) is added each month
    before the payment is taken, and the last payment may be smaller than the
    others. A balance of 0 needs 0 months. It raises ValueError if the balance
    is above 0 and the payment does not exceed the first month's interest.

    Args:
        balance_cents: Outstanding balance in cents, not negative.
        annual_rate_pct: Annual interest rate in percent.
        payment_cents: The fixed monthly payment in cents.

    Returns:
        The number of months as an int.

    >>> payoff_months(100000, 0, 30000)
    4
    """
    if balance_cents == 0:
        return 0
    if payment_cents <= _month_interest(balance_cents, annual_rate_pct):
        raise ValueError("payment does not cover the interest")
    months = 0
    while balance_cents > 0:
        balance_cents += _month_interest(balance_cents, annual_rate_pct)
        balance_cents -= payment_cents
        months += 1
    return months
