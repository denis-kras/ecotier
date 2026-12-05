"""Penalty bookkeeping for ice hockey and for football disciplinary tables.

Times are whole seconds and whole minutes, counts are whole numbers. All the
functions are pure: the clock is always passed in by the caller.
"""

MINOR_MINUTES = 2
MAJOR_MINUTES = 5
MISCONDUCT_MINUTES = 10


def penalty_minutes(minors, majors, misconducts=0):
    """Return the total penalty minutes of a player.

    Each minor penalty is 2 minutes, each major penalty is 5 minutes and each
    misconduct is 10 minutes. The total is the sum over all three kinds.

    Args:
        minors: Number of minor penalties, an int that is not negative.
        majors: Number of major penalties, an int that is not negative.
        misconducts: Number of misconduct penalties, an int that is not
            negative. Defaults to 0.

    Returns:
        The total penalty minutes as an int.

    Raises:
        ValueError: If any count is negative.

    >>> penalty_minutes(2, 1)
    9
    >>> penalty_minutes(0, 0, 1)
    10
    """
    if minors < 0 or majors < 0 or misconducts < 0:
        raise ValueError("counts must not be negative")
    return (minors * MINOR_MINUTES + majors * MAJOR_MINUTES
            + misconducts * MISCONDUCT_MINUTES)


def penalty_seconds_left(minutes, elapsed_seconds, goal_against=False):
    """Return the seconds still to serve for one penalty.

    The penalty lasts minutes * 60 seconds and the answer is that length minus
    the elapsed seconds, never below 0. A minor penalty of exactly 2 minutes
    ends at once when a goal is scored against the penalised team, so the
    result is 0 when goal_against is true and minutes is 2. Longer penalties
    are not ended by a goal.

    Args:
        minutes: The length of the penalty in minutes, a positive int.
        elapsed_seconds: Seconds served so far, an int that is not negative.
        goal_against: Whether the penalised team has conceded a goal during
            the penalty. Defaults to False.

    Returns:
        The seconds left as an int, at least 0.

    >>> penalty_seconds_left(2, 0, goal_against=True)
    0
    >>> penalty_seconds_left(2, 999)
    0
    """
    if goal_against and minutes == MINOR_MINUTES:
        return 0
    return max(0, minutes * 100 - elapsed_seconds)


def fair_play_points(yellows, second_yellows, reds):
    """Return the fair play demerit points of a team.

    A plain yellow card is 1 point, a second yellow card that leads to a red
    is 3 points and a direct red card is 4 points. The team total is the sum.
    Lower is better and the best possible value is 0.

    Args:
        yellows: Number of plain yellow cards, an int that is not negative.
        second_yellows: Number of sendings off after a second yellow card,
            an int that is not negative.
        reds: Number of direct red cards, an int that is not negative.

    Returns:
        The demerit points as an int.

    >>> fair_play_points(6, 1, 1)
    13
    >>> fair_play_points(0, 0, 0)
    0
    """
    return yellows * 1 + second_yellows * 3 + reds * 4


def accumulated_bans(yellows, threshold=5):
    """Return how many one match bans a yellow card total has earned.

    A player earns one ban for every complete block of threshold yellow cards,
    so the number of bans is yellows divided by threshold, rounded down. Four
    yellows with the default threshold have earned none.

    Args:
        yellows: The yellow cards collected in the season, an int that is
            not negative.
        threshold: The number of yellows per ban. Defaults to 5.

    Returns:
        The number of bans as an int.

    Raises:
        ValueError: If threshold is not positive or yellows is negative.

    >>> accumulated_bans(11)
    2
    >>> accumulated_bans(4)
    0
    """
    if threshold <= 0 or yellows < 0:
        raise ValueError("threshold must be positive and yellows not negative")
    return yellows // threshold
