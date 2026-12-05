"""Run-length coding of text that contains no digits.

Every run is written as a count digit followed by the repeated character.
"""


def rle_encode(text, max_run=9):
    """Encode text as pairs of a count digit and a character.

    Each run of equal characters becomes its length followed by the character,
    and a single character is written with the count 1. A run longer than
    max_run is cut into pieces of max_run characters, with the shorter rest
    last, so the digit never exceeds max_run. The empty text encodes to the
    empty string.

    Args:
        text: The text to encode. It must not contain digits.
        max_run: The longest count to write, an int from 1 to 9. Defaults
            to 9.

    Returns:
        The encoded string.

    Raises:
        ValueError: If text has a digit or max_run is outside 1 to 9.

    >>> rle_encode("aaabcc")
    '3a1b2c'
    >>> rle_encode("zz")
    '2z'
    """
    if not 1 <= max_run <= 9:
        raise ValueError("max_run must be from 1 to 9")
    if any(ch.isdigit() for ch in text):
        raise ValueError("text must not contain digits")
    out = []
    index = 0
    while index < len(text):
        end = index
        while end < len(text) and text[end] == text[index]:
            end += 1
        for start in range(index, end, max_run):
            out.append(str(min(max_run, end - start)) + text[index])
        index = end
    return "".join(out)


def rle_decode(encoded):
    """Expand a string of count and character pairs back into text.

    Characters are read two at a time: a digit from 1 to 9 and then the
    character to repeat. The empty string decodes to the empty string.

    Args:
        encoded: The encoded text.

    Returns:
        The decoded text.

    Raises:
        ValueError: If the length is odd, a count is not a digit from 1 to 9,
            or a repeated character is itself a digit.

    >>> rle_decode("3a1b2c")
    'aaabcc'
    >>> rle_decode("2x2x1x")
    'xxxxx'
    """
    if len(encoded) % 2:
        raise ValueError("encoded text must have an even length")
    out = []
    for i in range(0, len(encoded), 2):
        count, char = encoded[i], encoded[i + 1]
        if count not in "123456789" or char.isdigit():
            raise ValueError("bad pair %r" % (encoded[i:i + 2],))
        out.append(char * int(count))
    return "".join(out)


def longest_run(text):
    """Find the longest run of one repeated character.

    When several runs are equally long the one that starts first wins. For
    the empty text the answer is an empty character and a length of 0.

    Args:
        text: Any text.

    Returns:
        A tuple of the character and the length of its run.

    >>> longest_run("aabbbcc")
    ('b', 3)
    >>> longest_run("")
    ('', 0)
    """
    best_char, best_len = "", 0
    run_len = 0
    for index, char in enumerate(text):
        run_len = run_len + 1 if index and text[index - 1] == char else 1
        if run_len > best_len:
            best_char, best_len = char, run_len
    return best_char, best_len


def encoding_saves_space(text):
    """Tell whether the default encoding is strictly shorter than the text.

    The encoding is the one rle_encode gives with its default max_run. A text
    whose encoding has the same length, such as "aabb", does not count as
    saving space. The empty text does not save space either.

    Args:
        text: The text to test. It must not contain digits.

    Returns:
        True when the encoded form has fewer characters than the text.

    Raises:
        ValueError: If text contains a digit.

    >>> encoding_saves_space("aaaaab")
    True
    >>> encoding_saves_space("abc")
    False
    """
    return len(rle_encode(text)) < len(text)
