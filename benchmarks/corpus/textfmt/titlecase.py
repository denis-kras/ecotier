"""Letter case conversions: titles, sentences and identifier styles.

Only the ASCII rules of str.upper and str.lower are relied on, and no function
here looks at language or locale.
"""
import re

SMALL_WORDS = frozenset(
    "a an and as at but by for in of on or the to".split()
)


def title_case(text):
    """Write a text as a title.

    Words are separated by any whitespace and are joined by single spaces.
    Every word is written with a capital first letter and the rest in lower
    case, except the small words a, an, and, as, at, but, by, for, in, of, on,
    or, the and to, which stay in lower case. The first word and the last word
    are always capitalised, even when they are small words.

    Args:
        text: The text to convert.

    Returns:
        The title as a string, empty when text has no words.

    >>> title_case("the lord of the rings")
    'The Lord of the Rings'
    >>> title_case("WAR AND PEACE")
    'War and Peace'
    """
    words = text.lower().split()
    last = len(words) - 1
    out = []
    for index, word in enumerate(words):
        if 0 < index < last and word in SMALL_WORDS:
            out.append(word)
        else:
            out.append(word[:1].upper() + word[1:])
    return " ".join(out)


def sentence_case(text):
    """Write a text with capitals only where a sentence begins.

    The first letter of the text and the first letter after each full stop,
    exclamation mark or question mark are made upper case. Every other letter
    is made lower case. Characters that are not letters are kept as they are.

    Args:
        text: The text to convert.

    Returns:
        The converted text.

    >>> sentence_case("hELLO there. how ARE you?")
    'Hello there. How are you?'
    >>> sentence_case("")
    ''
    """
    out = []
    capital_next = True
    for char in text:
        if char.isalpha():
            out.append(char.upper() if capital_next else char.lower())
            capital_next = False
        else:
            out.append(char)
            if char in ".!?":
                capital_next = True
    return "".join(out)


def camel_to_words(name):
    """Split a camel case identifier into lower case words.

    A space is put before an upper case letter that follows a lower case
    letter or a digit. A run of capitals is kept together as one word, and its
    last capital starts a new word when a lower case letter follows it. The
    words are written in lower case.

    Args:
        name: An identifier such as "parseHTTPResponse".

    Returns:
        The words in lower case, separated by single spaces.

    >>> camel_to_words("parseHTTPResponse")
    'parse http response'
    >>> camel_to_words("userName2Go")
    'user name2 go'
    """
    out = []
    for index, char in enumerate(name):
        if index > 0 and char.isupper():
            before = name[index - 1]
            after = name[index + 1] if index + 1 < len(name) else ""
            if before.islower() or before.isdigit():
                out.append(" ")
            elif before.isupper() and after.islower():
                out.append(" ")
        out.append(char.lower())
    return "".join(out)


def snake_case(text):
    """Convert free text to snake case.

    The words are the runs of ASCII letters and digits in the text, so spaces
    and punctuation only separate words. The words are written in lower case
    and joined by single underscores. Text without any letter or digit gives
    an empty string.

    Args:
        text: The text to convert.

    Returns:
        The snake case string.

    >>> snake_case("Hello, Big World!")
    'hello_big_world'
    >>> snake_case("--")
    ''
    """
    words = re.findall(r"[A-Za-z0-9]+", text)
    return "_".join(word.lower() for word in words)
