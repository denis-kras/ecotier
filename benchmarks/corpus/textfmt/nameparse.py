"""Person names: splitting, initials, honorifics and display styles.

Names are Western style: given names first and the family name last.
"""

HONORIFICS = ("mr", "mrs", "ms", "dr", "prof")
STYLES = ("first_last", "last_first", "short")


def split_name(full_name):
    """Split a full name into first, middle and last name.

    In "Last, First Middle" the part before the first comma is the last name.
    Otherwise the first word is the first name, the last word is the last name
    and the words between are the middle names, joined by single spaces. A
    name of one word has that word as first name and empty middle and last.

    Args:
        full_name: The name as one string.

    Returns:
        A tuple (first, middle, last) of strings.

    Raises:
        ValueError: If full_name has no words, or has a comma with no word
            after it.

    >>> split_name("Hopper, Grace")
    ('Grace', '', 'Hopper')
    """
    if "," in full_name:
        last, _, rest = full_name.partition(",")
        words = rest.split()
        if not words:
            raise ValueError("name has no first name after the comma")
        return (words[0], " ".join(words[1:]), " ".join(last.split()))
    words = full_name.split()
    if not words:
        raise ValueError("name has no words")
    if len(words) == 1:
        return (words[0], "", "")
    return (words[0], " ".join(words[1:-1]), words[-1])


def initials(name, limit=3):
    """Return the capital initials of the words of a name.

    The first letter of each word, in the order of the words and in upper
    case, is taken, and the result holds at most limit letters: the first
    limit initials are kept. There are no dots or spaces in the result.

    Args:
        name: The name to read.
        limit: The largest number of initials, an int of at least 1.
            Defaults to 3.

    Returns:
        A string of initials, empty when the name has no words.

    Raises:
        ValueError: If limit is less than 1.

    >>> initials("grace brewster hopper")
    'GBH'
    """
    if limit < 1:
        raise ValueError("limit must be at least 1")
    letters = "".join(word[0].upper() for word in name.split())
    return letters[:limit]


def format_name(full_name, style="first_last"):
    """Write a name in a chosen display style.

    The name is split with split_name. The style "first_last" gives all parts
    in natural order, "last_first" gives "Last, First Middle", and "short"
    gives the first initial, a dot, a space and the last name, as in
    "G. Hopper". Empty parts are left out, and a one word name is returned
    as it is in every style.

    Args:
        full_name: The name as one string.
        style: One of "first_last", "last_first" and "short".

    Returns:
        The formatted name.

    Raises:
        ValueError: If style is not one of the three names.

    >>> format_name("Grace Hopper", "short")
    'G. Hopper'
    """
    if style not in STYLES:
        raise ValueError(f"unknown style: {style}")
    first, middle, last = split_name(full_name)
    if not last:
        return first
    if style == "short":
        return f"{first[0]}. {last}"
    if style == "last_first":
        return f"{last}, " + " ".join(part for part in (first, middle) if part)
    return " ".join(part for part in (first, middle, last) if part)


def strip_title(name):
    """Remove a leading honorific such as Dr or Mrs from a name.

    The first word is compared with mr, mrs, ms, dr and prof, ignoring case
    and one full stop at its end, and is removed when it matches. Only the
    first word is examined. The words that are left are joined by single
    spaces, so a name that is only an honorific gives an empty string.

    Args:
        name: The name, possibly with an honorific.

    Returns:
        The name without the honorific.

    >>> strip_title("Dr. Grace Hopper")
    'Grace Hopper'
    """
    words = name.split()
    if words:
        head = words[0].lower()
        if head.endswith("."):
            head = head[:-1]
        if head in HONORIFICS:
            words = words[1:]
    return " ".join(words)
