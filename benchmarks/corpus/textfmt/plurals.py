"""English plurals, counts, lists and ordinals for short user facing messages.

Words are assumed to be lower case nouns. Only the regular rules and a small
table of common irregular nouns are covered.
"""

IRREGULAR = {"man": "men", "woman": "women", "child": "children", "person": "people"}


def pluralise(word, count):
    """Return a noun in the form that suits a count.

    Only a count of exactly 1 keeps the singular, so 0 and negative counts get
    the plural. The plural follows these rules, tried in this order: nouns in
    the small irregular table (man, woman, child, person) use their special
    form; nouns ending in s, x, z, ch or sh get "es"; nouns ending in a
    consonant followed by y change the y to "ies"; every other noun gets "s".

    Args:
        word: A singular noun in lower case.
        count: The quantity, an int.

    Returns:
        The singular or plural form.

    >>> pluralise("city", 2)
    'cities'
    >>> pluralise("box", 1)
    'box'
    """
    if count == 1:
        return word
    if word in IRREGULAR:
        return IRREGULAR[word]
    if word.endswith(("s", "x", "z", "ch", "sh")):
        return word + "es"
    if len(word) > 1 and word.endswith("y") and word[-2] not in "aeiou":
        return word[:-1] + "ies"
    return word + "s"


def count_phrase(count, noun):
    """Write a count followed by the matching noun.

    The result is the count, one space and the noun in the form that
    pluralise gives for that count. A count of 0 is written as the word "no"
    instead of the digit. Negative counts keep their minus sign.

    Args:
        count: The quantity, an int.
        noun: A singular noun in lower case.

    Returns:
        The phrase as a string.

    >>> count_phrase(3, "file")
    '3 files'
    >>> count_phrase(0, "child")
    'no children'
    """
    number = "no" if count == 0 else str(count)
    return f"{number} {pluralise(noun, count)}"


def join_list(items, conjunction="and"):
    """Join items into a readable list.

    An empty list gives an empty string and one item is returned as it is. Two
    items are joined by the conjunction with spaces around it, without a
    comma. Three or more items are separated by commas, with a comma before
    the conjunction as well, as in "a, b, and c".

    Args:
        items: A list of strings.
        conjunction: The word before the last item. Defaults to "and".

    Returns:
        The joined text.

    >>> join_list(["red", "green", "blue"])
    'red, green, and blue'
    >>> join_list(["tea", "milk"], "or")
    'tea or milk'
    """
    if not items:
        return ""
    if len(items) == 1:
        return items[0]
    if len(items) == 2:
        return f"{items[0]} {conjunction} {items[1]}"
    return ", ".join(items[:-1]) + f", {conjunction} {items[-1]}"


def ordinal(number):
    """Write a whole number as an ordinal, such as 1st, 2nd or 3rd.

    The suffix is "st" for numbers that end in 1, "nd" for numbers that end in
    2 and "rd" for numbers that end in 3, and "th" for all others. The
    exception is that numbers whose last two digits are 11, 12 or 13 always get
    "th", so 11 is 11th and 112 is 112th.

    Args:
        number: An int that is not negative.

    Returns:
        The number followed by its suffix.

    Raises:
        ValueError: If number is negative.

    >>> ordinal(1)
    '1st'
    >>> ordinal(22)
    '22nd'
    """
    if number < 0:
        raise ValueError("number must not be negative")
    if number % 100 in (11, 12, 13):
        suffix = "th"
    else:
        suffix = {1: "st", 2: "nd", 3: "rd"}.get(number % 10, "th")
    return f"{number}{suffix}"
