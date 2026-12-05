"""Password policy scoring by simple, readable rules.

A score is a small whole number. Only the shape of the text is looked at:
there are no dictionaries and nothing is stored.
"""

import string

MAX_SCORE = 10


def length_points(password):
    """Return the points earned by the length of a password.

    Fewer than 8 characters earn 0 points, 8 to 11 characters earn 1 point,
    12 to 15 characters earn 2 points and 16 or more characters earn 3
    points. Every character counts as one, spaces included.

    Args:
        password: The password text, a str that may be empty.

    Returns:
        The points as an int from 0 to 3.

    >>> length_points("hunter22")
    1
    >>> length_points("short")
    0
    """
    size = len(password)
    if size >= 16:
        return 3
    if size >= 12:
        return 2
    if size >= 8:
        return 1
    return 0


def class_count(password):
    """Count how many kinds of characters a password uses.

    The four kinds are lower case ASCII letters, upper case ASCII letters,
    ASCII digits and everything else (punctuation, spaces and non-ASCII
    characters). Each kind is counted once, however often it occurs.

    Args:
        password: The password text, a str that may be empty.

    Returns:
        The number of kinds present, an int from 0 to 4.

    >>> class_count("abcDEF12")
    3
    >>> class_count("")
    0
    """
    kinds = set()
    for ch in password:
        if ch in string.ascii_lowercase:
            kinds.add("lower")
        elif ch in string.ascii_uppercase:
            kinds.add("upper")
        elif ch in string.digits:
            kinds.add("digit")
        else:
            kinds.add("other")
    return len(kinds)


def score_password(password):
    """Score a password from 0 to 10.

    The raw score is three times the length points plus the number of
    character kinds. An empty password always scores 0. The score is capped
    at 10, so no password can score higher than that.

    Args:
        password: The password text, a str that may be empty.

    Returns:
        The score as an int from 0 to 10.

    >>> score_password("abc")
    1
    >>> score_password("Tr4v3ller")
    6
    """
    if not password:
        return 0
    raw = 3 * length_points(password) + class_count(password)
    return min(raw, MAX_SCORE)


def strength_label(score):
    """Turn a score into a label for the sign-up form.

    Scores of 0 to 3 are "weak", 4 to 6 are "fair" and 7 and above are
    "strong". Negative scores are treated like 0.

    Args:
        score: The score, an int.

    Returns:
        One of "weak", "fair" and "strong".

    >>> strength_label(5)
    'fair'
    >>> strength_label(9)
    'strong'
    """
    if score >= 7:
        return "strong"
    if score >= 4:
        return "fair"
    return "weak"
