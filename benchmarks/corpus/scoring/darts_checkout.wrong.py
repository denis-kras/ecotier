"""Helpers for the 501 game of darts: dart values, busts and checkouts.

Scores are whole points. A leg starts at 501 and counts down to exactly zero.
"""

_FACTORS = {"single": 1, "double": 2, "triple": 3}
_NO_CHECKOUT = frozenset({159, 162, 163, 165, 166, 168, 169})


def dart_value(ring, number=0):
    """Return the points scored by one dart.

    The ring "single", "double" or "triple" scores the board number times 1, 2
    or 3 respectively, where the number is an int from 1 to 20. The ring
    "outer_bull" scores 25 and the ring "bull" scores 50; the number is
    ignored for both. A ring "miss" scores 0.

    Args:
        ring: One of "single", "double", "triple", "outer_bull", "bull" and
            "miss".
        number: The board number from 1 to 20. Defaults to 0 and is only used
            by the three numbered rings.

    Returns:
        The points as an int.

    Raises:
        ValueError: If the ring is unknown, or a numbered ring gets a number
            outside 1 to 20.

    >>> dart_value("triple", 20)
    60
    >>> dart_value("bull")
    50
    """
    if ring == "bull":
        return 50
    if ring == "outer_bull":
        return 25
    if ring == "miss":
        return 0
    if ring not in _FACTORS:
        raise ValueError("unknown ring: " + str(ring))
    if not 1 <= number <= 20:
        raise ValueError("number must be 1 to 20")
    return _FACTORS[ring] * number


def is_bust(remaining, visit_total, double_out=True):
    """Tell whether a visit of three darts is a bust.

    A visit is a bust when its total is larger than the remaining score. With
    double_out set, a visit that leaves exactly 1 point is also a bust,
    because no double can finish from 1. Reaching exactly 0 is never a bust
    on this test.

    Args:
        remaining: Points left before the visit, a positive int.
        visit_total: Points scored by the visit, an int that is not negative.
        double_out: Whether the leg must be finished on a double. Defaults to
            True.

    Returns:
        True when the visit is a bust and False otherwise.

    >>> is_bust(40, 60)
    True
    >>> is_bust(40, 20)
    False
    """
    left = remaining - visit_total
    if left < 0:
        return True
    if double_out and left == 1:
        return True
    return False


def checkout_possible(score):
    """Tell whether a score can be finished with three darts.

    Only scores from 2 up to and including 170 can be checked out with three
    darts ending on a double. Of those, 159, 162, 163, 165, 166, 168 and 169
    cannot be made. Every other score from 2 to 170 can.

    Args:
        score: The remaining points, an int.

    Returns:
        True when the score can be finished in three darts, else False.

    >>> checkout_possible(100)
    True
    >>> checkout_possible(169)
    False
    """
    if score < 2 or score >= 170:
        return False
    return score not in _NO_CHECKOUT


def visit_average(total_points, darts_thrown):
    """Return the three-dart average of a player.

    The average is the points scored per dart multiplied by 3 and rounded to
    one decimal place with the built-in round function.

    Args:
        total_points: All points scored so far, an int that is not negative.
        darts_thrown: The number of darts thrown, a positive int.

    Returns:
        The three-dart average as a float.

    Raises:
        ValueError: If darts_thrown is not positive.

    >>> visit_average(180, 3)
    180.0
    >>> visit_average(100, 6)
    50.0
    """
    if darts_thrown <= 0:
        raise ValueError("darts_thrown must be positive")
    return round(total_points * 3 / darts_thrown, 1)
