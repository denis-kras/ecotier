"""Limited overs cricket arithmetic: rates, overs notation and chases.

An over has 6 legal balls. Runs and balls are whole numbers, and every rate
is a float rounded with the built-in round function.
"""

BALLS_PER_OVER = 6


def run_rate(runs, balls):
    """Return the run rate in runs per over.

    The run rate is runs divided by balls, times 6, rounded to two decimal
    places. A team that has faced no balls has a run rate of 0.0 rather than
    an error.

    Args:
        runs: Runs scored, an int that is not negative.
        balls: Legal balls bowled, an int that is not negative.

    Returns:
        The run rate as a float.

    >>> run_rate(30, 24)
    7.5
    >>> run_rate(12, 6)
    12.0
    """
    if balls == 0:
        return 0.0
    return round(runs * BALLS_PER_OVER / balls, 2)


def overs_text(balls):
    """Write a number of legal balls in the usual overs notation.

    The text is the number of complete overs, a dot and the balls left over in
    the unfinished over, where an over is 6 balls. So 26 balls are "4.2" and
    24 balls are "4.0". The part after the dot is a single digit from 0 to 5.

    Args:
        balls: The number of legal balls bowled, an int that is not negative.

    Returns:
        The notation as a string such as "4.2".

    Raises:
        ValueError: If balls is negative.

    >>> overs_text(0)
    '0.0'
    >>> overs_text(5)
    '0.5'
    """
    if balls < 0:
        raise ValueError("balls must not be negative")
    complete, left = divmod(balls, BALLS_PER_OVER)
    return f"{complete}.{left}"


def required_rate(target, runs, balls_left):
    """Return the run rate the chasing side still needs.

    The runs still needed are target minus runs. The required rate is that
    number divided by balls_left, times 6, rounded to two decimal places.
    When the chase is already won, that is when runs are at least the target,
    the required rate is 0.0.

    Args:
        target: The total needed to win, a positive int.
        runs: The runs scored so far, an int that is not negative.
        balls_left: Legal balls remaining, a positive int.

    Returns:
        The required run rate as a float.

    Raises:
        ValueError: If balls_left is not positive.

    >>> required_rate(180, 100, 60)
    8.0
    >>> required_rate(100, 120, 12)
    0.0
    """
    if balls_left <= 0:
        raise ValueError("balls_left must be positive")
    needed = max(0, target - runs)
    return round(needed * BALLS_PER_OVER / balls_left, 2)


def strike_rate(runs, balls_faced):
    """Return a batter's strike rate in runs per 100 balls.

    The strike rate is runs divided by balls_faced, times 100, rounded to one
    decimal place. A batter who has faced no balls has a strike rate of 0.0.

    Args:
        runs: Runs scored by the batter, an int that is not negative.
        balls_faced: Balls the batter has faced, an int that is not negative.

    Returns:
        The strike rate as a float.

    >>> strike_rate(50, 40)
    125.0
    >>> strike_rate(0, 0)
    0.0
    """
    if balls_faced == 0:
        return 0.0
    return round(runs * 100 / balls_faced, 1)
