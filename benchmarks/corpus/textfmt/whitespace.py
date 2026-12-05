"""Whitespace cleanup: spaces, blank lines, tabs and line endings.

Newline characters are treated as line breaks and are not counted as the
spaces that some functions collapse.
"""
import re


def collapse_spaces(text):
    """Squeeze the spaces inside every line of a text.

    Each run of spaces and tab characters becomes one space. Then the spaces
    at the start and at the end of every line are removed. Line breaks are
    kept as they are, so the number of lines does not change.

    Args:
        text: The text to clean.

    Returns:
        The cleaned text.

    >>> collapse_spaces("  a   b\\t\\tc  ")
    'a b c'
    >>> collapse_spaces("x  y\\n  z ")
    'x y\\nz'
    """
    lines = []
    for line in text.split("\n"):
        lines.append(re.sub(r"[ \t]+", " ", line).strip(" "))
    return "\n".join(lines)


def strip_blank_edges(text):
    """Remove the empty lines at the start and the end of a text.

    A line is empty when it has no characters or only spaces, tabs or other
    whitespace. Such lines are removed from the top and from the bottom until
    a line with visible text is found. Empty lines between lines of text are
    kept, and so is the spacing inside and in front of the first kept line.
    The result has no newline at its end. A text with only empty lines gives an
    empty string.

    Args:
        text: The text to clean.

    Returns:
        The trimmed text.

    >>> strip_blank_edges("\\n\\n  a\\n\\nb  \\n \\n")
    '  a\\n\\nb  '
    >>> strip_blank_edges(" \\n ")
    ''
    """
    lines = text.split("\n")
    start, end = 0, len(lines)
    while start < end and not lines[start].strip():
        start += 1
    while end > start and not lines[end - 1].strip():
        end -= 1
    return "\n".join(lines[start:end])


def expand_tabs_to(text, tabsize=4):
    """Replace tab characters by spaces up to the next tab stop.

    Tab stops are at the columns that are multiples of tabsize, counted from
    the start of each line, which begins at column 0 after every newline. A
    tab moves to the next stop, so it is replaced by between 1 and tabsize
    spaces, and a tab that is exactly at a stop is replaced by tabsize spaces.

    Args:
        text: The text that may contain tabs.
        tabsize: The distance between tab stops, an int of at least 1.
            Defaults to 4.

    Returns:
        The text without tab characters.

    Raises:
        ValueError: If tabsize is less than 1.

    >>> expand_tabs_to("\\tx", 4)
    '    x'
    >>> expand_tabs_to("\\t\\ty", 2)
    '    y'
    """
    if tabsize < 1:
        raise ValueError("tabsize must be at least 1")
    out = []
    column = 0
    for char in text:
        if char == "\t":
            pad = tabsize - column % tabsize
            out.append(" " * pad)
            column += pad
        else:
            out.append(char)
            column = 0 if char == "\n" else column + 1
    return "".join(out)


def normalize_newlines(text, newline="\n"):
    """Make every line ending in a text the same.

    The two character ending carriage return plus line feed, a lone carriage
    return and a lone line feed are all line endings, and each one is replaced
    by the newline argument. The two character ending counts as one line
    ending. Text without line endings is returned unchanged.

    Args:
        text: The text to convert.
        newline: The ending to use. Defaults to a single line feed.

    Returns:
        The converted text.

    >>> normalize_newlines("a\\r\\nb\\rc\\nd")
    'a\\nb\\nc\\nd'
    >>> normalize_newlines("a\\nb", "\\r\\n")
    'a\\r\\nb'
    """
    return re.sub(r"\r\n|\r|\n", lambda match: newline, text)
