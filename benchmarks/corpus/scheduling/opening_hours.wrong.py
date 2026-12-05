"""Weekly opening hours of a shop, as minutes since midnight.

Opening hours are a dict that maps a weekday (0 is Monday, 6 is Sunday) to an
(opens, closes) tuple with opens < closes. A weekday that is missing from the
dict is a closed day. The current time is always passed in.
"""


def is_open(hours, weekday, minute):
    """Tell whether the shop is open at a given moment.

    The shop is open from its opening minute, which is included, up to its
    closing minute, which is not included. A weekday that is not in hours is
    closed all day.

    Args:
        hours: Opening hours as a dict of weekday to (opens, closes).
        weekday: Day of the week, an int from 0 to 6.
        minute: Minutes since midnight, an int from 0 to 1439.

    Returns:
        True when the shop is open and False otherwise.

    >>> h = {0: (540, 1020)}
    >>> is_open(h, 0, 540)
    True
    >>> is_open(h, 3, 600)
    False
    """
    if weekday not in hours:
        return False
    opens, closes = hours[weekday]
    return opens <= minute <= closes


def minutes_until_close(hours, weekday, minute):
    """Return how many minutes remain until the shop closes today.

    When the shop is open (see is_open) the answer is the closing minute
    minus the given minute, so it is at least 1. When the shop is closed, or
    the given minute is the closing minute itself, the answer is 0.

    Args:
        hours: Opening hours as a dict of weekday to (opens, closes).
        weekday: Day of the week, an int from 0 to 6.
        minute: Minutes since midnight, an int from 0 to 1439.

    Returns:
        The remaining open minutes as an int.

    >>> h = {2: (480, 720)}
    >>> minutes_until_close(h, 2, 600)
    120
    >>> minutes_until_close(h, 2, 720)
    0
    """
    if not is_open(hours, weekday, minute):
        return 0
    return hours[weekday][1] - minute


def next_opening(hours, weekday, minute):
    """Find the next moment at which the shop opens.

    The search looks for an opening that starts strictly after the given
    moment: first the rest of the given day, then each of the following 7
    days, so that the same weekday one week later is also considered. An
    opening at exactly the given minute does not count.

    Args:
        hours: Opening hours as a dict of weekday to (opens, closes).
        weekday: Day of the week, an int from 0 to 6.
        minute: Minutes since midnight, an int from 0 to 1439.

    Returns:
        A (weekday, minute) tuple, or None when the shop never opens.

    >>> h = {0: (540, 1020), 4: (600, 900)}
    >>> next_opening(h, 0, 700)
    (4, 600)
    >>> next_opening({}, 0, 700)
    """
    for offset in range(8):
        day = (weekday + offset) % 7
        if day in hours:
            opens = hours[day][0]
            if offset > 0 or opens > minute:
                return (day, opens)
    return None


def weekly_open_hours(hours):
    """Return the total opening time of one week in hours.

    The open minutes of every listed weekday are added up and divided by 60.
    The result is a float rounded to one decimal place. An empty dict gives
    0.0.

    Args:
        hours: Opening hours as a dict of weekday to (opens, closes).

    Returns:
        The weekly opening time in hours as a float.

    >>> weekly_open_hours({0: (540, 1020), 1: (540, 1020)})
    16.0
    >>> weekly_open_hours({})
    0.0
    """
    total = sum(closes - opens for opens, closes in hours.values())
    return round(total / 60, 1)
