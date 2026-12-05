"""Shorten strings to a limit: from the end, from the middle, paths and words.

Limits are in characters, and a marker such as "..." counts towards them.
"""


def truncate_end(text, limit, marker="..."):
    """Cut a text at the end so that it is at most limit characters long.

    A text of at most limit characters (so exactly limit as well) is returned
    unchanged. A longer text is replaced by its first limit minus len(marker)
    characters followed by the marker, which makes the result exactly limit
    characters long.

    Args:
        text: The text to shorten.
        limit: The largest allowed length, an int.
        marker: Put where text was cut. Defaults to "...".

    Returns:
        The original or the shortened text.

    Raises:
        ValueError: If limit is smaller than len(marker).

    >>> truncate_end("hello world", 8)
    'hello...'
    >>> truncate_end("short", 10)
    'short'
    """
    if limit < len(marker):
        raise ValueError("limit is smaller than the marker")
    if len(text) <= limit:
        return text
    return text[:limit - len(marker)] + marker


def truncate_middle(text, limit, marker="..."):
    """Cut a text in the middle, keeping both of its ends.

    A text of at most limit characters is returned unchanged. Otherwise the
    result is the beginning of the text, the marker and the end of the text,
    and it is exactly limit characters long. When the number of kept
    characters is odd, the beginning keeps one more than the end.

    Args:
        text: The text to shorten.
        limit: The largest allowed length, an int.
        marker: What to put where text was cut. Defaults to "...".

    Returns:
        The original or the shortened text.

    Raises:
        ValueError: If limit is smaller than len(marker).

    >>> truncate_middle("abcdefghij", 7)
    'ab...ij'
    >>> truncate_middle("abcdefghij", 8)
    'abc...ij'
    """
    if limit < len(marker):
        raise ValueError("limit is smaller than the marker")
    if len(text) <= limit:
        return text
    keep = limit - len(marker)
    head = (keep + 1) // 2
    tail = keep - head
    return text[:head] + marker + (text[len(text) - tail:] if tail else "")


def shorten_path(path, limit):
    """Shorten a slash separated path by dropping folders from the left.

    A path of at most limit characters is returned unchanged. Otherwise the
    leading components are removed one at a time and replaced by ".../" until
    the result is at most limit characters. The last component is never
    removed, so the result can be longer than limit. A path without a slash
    is returned unchanged.

    Args:
        path: The path, using "/" as separator.
        limit: The largest wanted length.

    Returns:
        The original or the shortened path.

    >>> shorten_path("/home/user/projects/app/main.py", 20)
    '.../app/main.py'
    """
    if len(path) <= limit or "/" not in path:
        return path
    parts = path.split("/")
    for start in range(1, len(parts) - 1):
        candidate = ".../" + "/".join(parts[start:])
        if len(candidate) <= limit:
            return candidate
    return ".../" + parts[-1]


def excerpt_words(text, max_words, marker="..."):
    """Return the first words of a text.

    Words are separated by any whitespace and are joined by single spaces.
    The marker is added, after a space, only when at least one word was left
    out, so a text of max_words words or fewer comes back without it.

    Args:
        text: The text.
        max_words: How many words to keep, an int of at least 1.
        marker: Added when words were dropped. Defaults to "...".

    Returns:
        The excerpt as a string.

    Raises:
        ValueError: If max_words is less than 1.

    >>> excerpt_words("the quick brown fox", 2)
    'the quick ...'
    """
    if max_words < 1:
        raise ValueError("max_words must be at least 1")
    words = text.split()
    kept = " ".join(words[:max_words])
    if len(words) > max_words:
        return kept + " " + marker
    return kept
