"""Golf handicap arithmetic for one player on one course.

Handicaps are whole numbers of strokes. Stroke index 1 is the hardest hole
of the course and 18 the easiest, and every course here has 18 holes.
"""

import math


def course_handicap(index, slope, course_rating, par):
    """Return the course handicap from a handicap index.

    The value is index * slope / 113 + (course_rating - par), rounded to the
    nearest whole stroke, with a value exactly halfway rounded up toward the
    higher number. The result may be negative for a very good player on an
    easy course.

    Args:
        index: The player's handicap index, a number.
        slope: The slope rating of the tees, a positive number.
        course_rating: The course rating of the tees, a number.
        par: The par of the course, an int.

    Returns:
        The course handicap as an int.

    Raises:
        ValueError: If slope is not positive.

    >>> course_handicap(10.0, 113, 72.0, 72)
    10
    >>> course_handicap(18.0, 130, 71.0, 72)
    20
    """
    if slope <= 0:
        raise ValueError("slope must be positive")
    raw = index * slope / 113 + (course_rating - par)
    return math.floor(raw + 0.5)


def playing_handicap(handicap, allowance_percent=95):
    """Return the playing handicap after the competition allowance.

    The course handicap is multiplied by the allowance percentage and divided
    by 100, then rounded to the nearest whole stroke with a value exactly
    halfway rounded up. A playing handicap is never below 0, so a negative
    result is returned as 0.

    Args:
        handicap: The course handicap, an int.
        allowance_percent: The share of the handicap that is given, a number
            from 0 to 100. Defaults to 95.

    Returns:
        The playing handicap as an int, at least 0.

    >>> playing_handicap(20)
    19
    >>> playing_handicap(10, 100)
    10
    """
    value = math.floor(handicap * allowance_percent / 100 + 0.5)
    return max(0, value)


def strokes_on_hole(handicap, stroke_index):
    """Return the strokes a player receives on a single hole.

    Every hole gives handicap // 18 strokes. The holes whose stroke index is
    less than or equal to handicap % 18 give one more stroke, so the hardest
    holes get the extra strokes first.

    Args:
        handicap: The playing handicap, an int that is not negative.
        stroke_index: The stroke index of the hole, an int from 1 to 18.

    Returns:
        The strokes received on the hole as an int.

    Raises:
        ValueError: If stroke_index is outside 1 to 18 or handicap is negative.

    >>> strokes_on_hole(10, 5)
    1
    >>> strokes_on_hole(20, 15)
    1
    """
    if not 1 <= stroke_index <= 18 or handicap < 0:
        raise ValueError("stroke_index must be 1 to 18 and handicap not negative")
    extra = 1 if stroke_index <= handicap % 18 else 0
    return handicap // 18 + extra


def capped_hole_score(gross, par, strokes):
    """Return the hole score that counts for handicap purposes.

    A score is capped at net double bogey, which is par plus 2 plus the
    strokes the player receives on the hole. A gross score above that cap is
    reduced to the cap; a gross score at or below the cap is kept unchanged.

    Args:
        gross: The strokes actually played on the hole, a positive int.
        par: The par of the hole, a positive int.
        strokes: The handicap strokes received on the hole, an int that is
            not negative.

    Returns:
        The capped score as an int.

    >>> capped_hole_score(5, 4, 1)
    5
    >>> capped_hole_score(6, 4, 0)
    6
    """
    cap = par + 2 + strokes
    return min(gross, cap)
