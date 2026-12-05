"""Angles and compass bearings, all in degrees.

A bearing is measured clockwise from north, with north pointing up the y axis
and east pointing along the x axis.
"""

import math


def normalize_degrees(angle):
    """Wrap an angle into the half open range from 0 up to 360.

    Whole turns are added or removed, so 360 becomes 0, -90 becomes 270 and
    725 becomes 5. The value 360 itself is never returned.

    Args:
        angle: Any angle in degrees, positive or negative.

    Returns:
        The equivalent angle as a float, at least 0 and below 360.

    >>> normalize_degrees(-90)
    270.0
    >>> normalize_degrees(725)
    5.0
    """
    wrapped = float(angle) % 360.0
    return 0.0 if wrapped >= 360.0 else wrapped


def compass_bearing(dx, dy):
    """Return the bearing of a displacement, rounded to one decimal place.

    North (positive dy) is 0, east (positive dx) is 90, south is 180 and
    west is 270. The result is at least 0 and below 360 after rounding, so a
    value that rounds up to 360.0 is reported as 0.0.

    Args:
        dx: Displacement towards east, negative towards west.
        dy: Displacement towards north, negative towards south.

    Returns:
        The bearing in degrees as a float.

    Raises:
        ValueError: If dx and dy are both 0.

    >>> compass_bearing(1, 1)
    45.0
    >>> compass_bearing(-1, 0)
    270.0
    """
    if dx == 0 and dy == 0:
        raise ValueError("a zero displacement has no bearing")
    raw = math.degrees(math.atan2(dx, dy))
    return round(raw % 360.0, 1) % 360.0


def angle_difference(a, b):
    """Return the shortest signed turn that takes direction a to direction b.

    A positive result is a clockwise turn and a negative one is a
    counter-clockwise turn. The result lies in the range from -180 (not
    included) to 180 (included), so a half turn is reported as +180.

    Args:
        a: Starting direction in degrees, any value.
        b: Target direction in degrees, any value.

    Returns:
        The signed turn in degrees as a float.

    >>> angle_difference(10, 50)
    40.0
    >>> angle_difference(350, 10)
    20.0
    """
    turn = (b - a) % 360.0
    if turn > 180.0:
        turn -= 360.0
    return turn


def rotate_toward(current, target, max_step):
    """Turn a direction towards a target by at most a fixed step.

    The turn follows the shorter way round given by angle_difference. When
    the target is within max_step degrees it is reached exactly. Otherwise
    the direction moves by exactly max_step degrees, never more. The result is
    wrapped into the range from 0 up to 360.

    Args:
        current: The present direction in degrees.
        target: The wanted direction in degrees.
        max_step: The largest turn allowed, in degrees, not negative.

    Returns:
        The new direction as a float.

    Raises:
        ValueError: If max_step is negative.

    >>> rotate_toward(350, 10, 30)
    10.0
    >>> rotate_toward(0, 0, 5)
    0.0
    """
    if max_step < 0:
        raise ValueError("max_step must not be negative")
    turn = angle_difference(current, target)
    if abs(turn) > max_step:
        turn = math.copysign(max_step, turn)
    return normalize_degrees(current + turn)
