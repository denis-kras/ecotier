"""URL slugs: building them, keeping them unique, checking and reading them.

A slug is lower case ASCII letters and digits in groups that are separated by
single hyphens, for example "my-first-post".
"""
import re
import unicodedata


def make_slug(text, max_length=50):
    """Turn a title into a slug.

    Accents are removed first (letters such as e with an acute accent become
    plain e) and characters that have no ASCII form are dropped. The result is
    lower case. Every run of characters that are not letters or digits becomes
    one hyphen, and hyphens at the start and the end are removed. The slug is
    then cut to at most max_length characters, and a hyphen that the cut leaves
    at the end is removed as well.

    Args:
        text: The title to convert.
        max_length: The largest allowed slug length, an int of at least 1.
            Defaults to 50.

    Returns:
        The slug, which is an empty string when nothing usable is left.

    Raises:
        ValueError: If max_length is less than 1.

    >>> make_slug("Hello, World!")
    'hello-world'
    >>> make_slug("Cr\\u00e8me Br\\u00fbl\\u00e9e")
    'creme-brulee'
    """
    if max_length < 1:
        raise ValueError("max_length must be at least 1")
    plain = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    slug = re.sub(r"[^a-z0-9]+", "-", plain.lower()).strip("-")
    return slug[:max_length].rstrip("-")


def unique_slug(slug, taken):
    """Make a slug that is not in a collection of used slugs.

    The slug itself is returned when it is not taken. Otherwise a hyphen and a
    number are added, trying 2, then 3, then 4 and so on, and the first
    candidate that is not taken is returned. The number is not capped.

    Args:
        slug: The wanted slug.
        taken: Any collection of slugs that supports the in operator.

    Returns:
        A slug that is not in taken.

    >>> unique_slug("news", {"news", "news-2"})
    'news-3'
    >>> unique_slug("about", {"news"})
    'about'
    """
    if slug not in taken:
        return slug
    number = 2
    while f"{slug}-{number}" in taken:
        number += 1
    return f"{slug}-{number}"


def slug_to_title(slug):
    """Turn a slug back into a readable title.

    The slug is split at hyphens, empty pieces are ignored, and each piece is
    written with a capital first letter and the rest in lower case. The pieces
    are joined by single spaces. An empty slug gives an empty string.

    Args:
        slug: The slug to read.

    Returns:
        The title as a string.

    >>> slug_to_title("my-first-post")
    'My First Post'
    >>> slug_to_title("-web--3d-")
    'Web 3d'
    """
    pieces = [piece for piece in slug.split("-") if piece]
    return " ".join(piece.capitalize() for piece in pieces)


def is_valid_slug(value):
    """Tell whether a string is a well formed slug.

    A valid slug is not empty and holds only the lower case letters a to z,
    the digits 0 to 9 and hyphens. It does not start or end with a hyphen and
    it has no two hyphens in a row. A single character is valid when it is a
    letter or a digit.

    Args:
        value: The string to check.

    Returns:
        True for a valid slug and False otherwise.

    >>> is_valid_slug("a-b-1")
    True
    >>> is_valid_slug("a--b")
    False
    """
    if not value or value[0] == "-" or value[-1] == "-":
        return False
    if "--" in value:
        return False
    allowed = "abcdefghijklmnopqrstuvwxyz0123456789-"
    return all(char in allowed for char in value)
