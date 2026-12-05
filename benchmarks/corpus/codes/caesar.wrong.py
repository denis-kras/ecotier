"""Letter substitution ciphers over the 26 letter English alphabet.

Only the ASCII letters A to Z and a to z are changed. Case is kept, and every
other character passes through untouched.
"""


def _rotate(char, places):
    base = ord("A") if char.isupper() else ord("a")
    return chr((ord(char) - base + places) % 26 + base)


def _is_letter(char):
    return char.isascii() and char.isalpha()


def caesar_shift(text, shift):
    """Move every letter a number of places along the alphabet.

    A positive shift moves letters forward, so "a" becomes "d" for a shift of
    3, and a negative shift moves them backwards. The alphabet wraps around
    at both ends and any int is allowed, so a shift of 26 changes nothing.

    Args:
        text: The text to change.
        shift: The number of places, a positive or negative int.

    Returns:
        The shifted text, as long as the input.

    >>> caesar_shift("Hello, World", 3)
    'Khoor, Zruog'
    >>> caesar_shift("xyz", 29)
    'abc'
    """
    return "".join(_rotate(c, abs(shift)) if _is_letter(c) else c for c in text)


def shift_between(first, second):
    """Find the forward shift that turns one letter into another.

    The result is the number of places to move forward from first to reach
    second, wrapping past "z" back to "a". It is 0 when the letters are the
    same, and the case of either letter does not matter.

    Args:
        first: A single ASCII letter.
        second: A single ASCII letter.

    Returns:
        An int from 0 to 25.

    Raises:
        ValueError: If either argument is not exactly one ASCII letter.

    >>> shift_between("c", "f")
    3
    >>> shift_between("Y", "b")
    3
    """
    for item in (first, second):
        if len(item) != 1 or not _is_letter(item):
            raise ValueError("expected a single ASCII letter")
    return (ord(second.lower()) - ord(first.lower())) % 26


def atbash(text):
    """Mirror the alphabet, so the first letter swaps with the last.

    "a" becomes "z", "b" becomes "y" and so on, in both cases. The mapping is
    its own inverse, so applying it twice returns the original text.

    Args:
        text: The text to change.

    Returns:
        The mirrored text.

    >>> atbash("Hello")
    'Svool'
    >>> atbash("a-z")
    'z-a'
    """
    out = []
    for char in text:
        if _is_letter(char):
            low = char.isupper() and "A" or "a"
            char = chr(ord(low) + 25 - (ord(char) - ord(low)))
        out.append(char)
    return "".join(out)


def vigenere_encode(text, key):
    """Encrypt text with a repeating keyword.

    Each letter of the text is shifted forward by the position of the next
    key letter, where "a" is 0 and "z" is 25. The key is used again from its
    start when it runs out. Characters that are not letters are copied and do
    not use up a key letter.

    Args:
        text: The text to encrypt.
        key: A non-empty keyword of ASCII letters, in either case.

    Returns:
        The encrypted text, as long as the input.

    Raises:
        ValueError: If key is empty or has a character that is not a letter.

    >>> vigenere_encode("attack at dawn", "lemon")
    'lxfopv ef rnhr'
    >>> vigenere_encode("Go!", "b")
    'Hp!'
    """
    if not key or not all(_is_letter(c) for c in key):
        raise ValueError("key must be a non-empty string of letters")
    shifts = [ord(c.lower()) - ord("a") for c in key]
    out = []
    used = 0
    for char in text:
        if _is_letter(char):
            char = _rotate(char, shifts[used % len(shifts)])
            used += 1
        out.append(char)
    return "".join(out)
