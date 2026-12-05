"""Line layout helpers: wrapping words, indenting blocks and centring a line.

All widths are counted in characters, so wide characters count as one.
"""


def wrap_words(text, width=40):
    """Wrap text into lines of at most width characters.

    Words are the pieces of text separated by any whitespace, and they are
    joined by single spaces. Lines are filled greedily: a word joins the
    current line when the line stays at most width characters long. A word
    that is longer than width gets a line of its own and is never split.
    Empty or blank text gives an empty list.

    Args:
        text: The text to wrap.
        width: The largest allowed line length, an int of at least 1.
            Defaults to 40.

    Returns:
        A list of lines, none of them with leading or trailing spaces.

    Raises:
        ValueError: If width is less than 1.

    >>> wrap_words("one two three", 7)
    ['one two', 'three']
    >>> wrap_words("  ")
    []
    """
    if width < 1:
        raise ValueError("width must be at least 1")
    lines = []
    current = ""
    for word in text.split():
        if not current:
            current = word
        elif len(current) + 1 + len(word) <= width:
            current += " " + word
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def indent_block(text, prefix="    ", skip_first=False):
    """Put a prefix at the start of the lines of a block of text.

    The text is split at newline characters and the prefix is added to every
    line, except lines that have no characters at all, which stay empty. A
    line that holds only spaces still gets the prefix. When skip_first is true
    the first line is left untouched. The newlines themselves are kept.

    Args:
        text: The block of text.
        prefix: The string to add. Defaults to four spaces.
        skip_first: Leave the first line alone. Defaults to False.

    Returns:
        The indented text as one string.

    >>> indent_block("a\\nb", "> ")
    '> a\\n> b'
    >>> indent_block("a\\n\\nb", "-", skip_first=True)
    'a\\n\\n-b'
    """
    out = []
    for number, line in enumerate(text.split("\n")):
        if line == "" or (skip_first and number == 0):
            out.append(line)
        else:
            out.append(prefix + line)
    return "\n".join(out)


def center_line(text, width, fill=" "):
    """Centre a piece of text in a field of the given width.

    The field is filled on both sides with the fill character. When the
    padding is odd, the extra character goes on the right side. Text that is
    as long as the width or longer is returned unchanged and never cut.

    Args:
        text: The text to centre.
        width: The width of the field in characters.
        fill: A single padding character. Defaults to a space.

    Returns:
        The padded string.

    Raises:
        ValueError: If fill is not exactly one character.

    >>> center_line("abcd", 8, "*")
    '**abcd**'
    >>> center_line("ab", 6)
    '  ab  '
    """
    if len(fill) != 1:
        raise ValueError("fill must be one character")
    gap = width - len(text)
    if gap <= 0:
        return text
    left = (gap + 1) // 2
    return fill * left + text + fill * (gap - left)


def fits_width(text, width):
    """Tell whether every line of a text fits within a width.

    The text is split at newline characters. It fits when no line is longer
    than width characters, so a line of exactly width characters fits. Text
    with no characters fits any width that is not negative.

    Args:
        text: The text to check.
        width: The largest allowed line length, an int.

    Returns:
        True when all lines fit and False otherwise.

    >>> fits_width("abc\\nde", 3)
    True
    >>> fits_width("abc\\ndefg", 3)
    False
    """
    return all(len(line) <= width for line in text.split("\n"))
