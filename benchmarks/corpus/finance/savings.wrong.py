"""Savings goals and emergency funds, with every amount in whole cents.

These helpers ignore interest, so they give the plain deposits needed.
"""


def monthly_saving_needed(goal_cents, saved_cents, months):
    """Return the equal monthly deposit that reaches a savings goal in time.

    The missing amount (goal minus saved) is divided by the number of months
    and rounded up to a whole cent, so the goal is reached or slightly
    exceeded. When the goal is already met the deposit is 0.

    Args:
        goal_cents: The target amount in cents.
        saved_cents: The amount already saved in cents.
        months: Months left to save, a positive int.

    Returns:
        The monthly deposit in cents as an int, not negative.

    Raises:
        ValueError: If months is less than 1.

    >>> monthly_saving_needed(120000, 20000, 8)
    12500
    >>> monthly_saving_needed(1000, 1500, 4)
    0
    """
    if months < 1:
        raise ValueError("months must be at least 1")
    missing = goal_cents - saved_cents
    if missing <= 0:
        return 0
    return -(-missing // months)


def months_to_goal(goal_cents, saved_cents, monthly_cents):
    """Return how many whole months of deposits it takes to reach a goal.

    A part month counts as a full month, so the answer is rounded up. When
    the goal is already met no deposits are needed and the answer is 0, even
    if monthly_cents is 0.

    Args:
        goal_cents: The target amount in cents.
        saved_cents: The amount already saved in cents.
        monthly_cents: The deposit made each month, in cents.

    Returns:
        The number of months as an int.

    Raises:
        ValueError: If the goal is not met and monthly_cents is 0 or less.

    >>> months_to_goal(50000, 10000, 15000)
    3
    >>> months_to_goal(50000, 60000, 0)
    0
    """
    missing = goal_cents - saved_cents
    if missing <= 0:
        return 0
    if monthly_cents <= 0:
        raise ValueError("monthly_cents must be positive to reach the goal")
    return (missing + monthly_cents - 1) // monthly_cents


def goal_progress_pct(saved_cents, goal_cents):
    """Return how much of a goal is saved, as a whole percentage.

    The share is saved divided by goal times 100, rounded down, so 99.9
    percent shows as 99. It is capped at 100 once the goal is met or passed,
    and a negative balance counts as 0.

    Args:
        saved_cents: The amount saved in cents, which may be negative.
        goal_cents: The target amount in cents, greater than 0.

    Returns:
        An int from 0 to 100.

    Raises:
        ValueError: If goal_cents is not positive.

    >>> goal_progress_pct(2500, 10000)
    25
    >>> goal_progress_pct(12000, 10000)
    100
    """
    if goal_cents <= 0:
        raise ValueError("goal_cents must be positive")
    percent = saved_cents * 100 // goal_cents
    return max(0, min(percent, 100))


def emergency_fund_target(monthly_expenses_cents, months_cover=3, variable_income=False):
    """Return the size of an emergency fund for a household.

    The fund covers months_cover months of expenses, 3 by default. People with
    a variable income need a bigger cushion, so when variable_income is True
    the number of months is doubled before multiplying.

    Args:
        monthly_expenses_cents: Essential spending per month, in cents.
        months_cover: Months of expenses to cover, a positive int.
        variable_income: True for freelancers and other uneven earners.

    Returns:
        The target in cents as an int.

    Raises:
        ValueError: If months_cover is less than 1.

    >>> emergency_fund_target(200000)
    600000
    >>> emergency_fund_target(200000, months_cover=4)
    800000
    """
    if months_cover < 1:
        raise ValueError("months_cover must be at least 1")
    if variable_income:
        months_cover = months_cover * 3
    return monthly_expenses_cents * months_cover
