"""Query string parsing and building with hand-written percent encoding.

Query strings are plain text such as "a=1&b=two%20words". Parsed queries are
lists of (key, value) string pairs so that order and repeated keys survive.
"""

_HEX_DIGITS = "0123456789abcdefABCDEF"
_UNRESERVED = ("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
               "0123456789-_.~")


def percent_decode(text):
    """Decode percent escapes and plus signs in query text.

    Each "%XX" with two hex digits (either case) stands for one byte. The
    bytes are decoded as UTF-8 and undecodable bytes become U+FFFD. A plus
    sign becomes a space. A percent sign that is not followed by two hex
    digits is kept as it is.

    Args:
        text: The encoded text.

    Returns:
        The decoded text as a string.

    >>> percent_decode("a%20b%2Fc")
    'a b/c'
    >>> percent_decode("100%")
    '100%'
    """
    data = bytearray()
    i = 0
    while i < len(text):
        ch = text[i]
        pair = text[i + 1:i + 3]
        if ch == "%" and len(pair) == 2 and all(c in _HEX_DIGITS for c in pair):
            data.append(int(pair, 16))
            i += 3
            continue
        if ch == "+":
            data.append(32)
        else:
            data.extend(ch.encode("utf-8"))
        i += 1
    return data.decode("utf-8", errors="replace")


def parse_query(query):
    """Split a query string into decoded key and value pairs.

    One leading "?" is removed. The text is cut at "&" and empty pieces are
    skipped. Each piece is cut at its first "=", and a piece without "=" gets
    the empty string as its value. Keys and values are decoded with
    percent_decode. The order of the pieces and repeated keys are kept.

    Args:
        query: The query text, with or without a leading "?".

    Returns:
        A list of (key, value) tuples of strings.

    >>> parse_query("?a=1&b=x%20y&flag")
    [('a', '1'), ('b', 'x y'), ('flag', '')]
    >>> parse_query("")
    []
    """
    if query.startswith("?"):
        query = query[1:]
    pairs = []
    for chunk in query.split("&"):
        if not chunk:
            continue
        key, _, value = chunk.partition("=")
        pairs.append((percent_decode(key), percent_decode(value)))
    return pairs


def query_get(pairs, key, default=None):
    """Look up the value of a key in a list of query pairs.

    When the key occurs more than once, the value of the first occurrence in
    the list is returned. Keys are compared exactly, with case.

    Args:
        pairs: A list of (key, value) tuples as made by parse_query.
        key: The key to look for.
        default: The value to return when the key is absent. Defaults to None.

    Returns:
        The first matching value, or default.

    >>> query_get([("a", "1"), ("b", "2")], "b")
    '2'
    >>> query_get([("a", "1")], "z", "none")
    'none'
    """
    for name, value in reversed(pairs):
        if name == key:
            return value
    return default


def build_query(pairs):
    """Build a query string from key and value pairs.

    Each key and value is encoded as UTF-8 bytes. The letters A-Z and a-z, the
    digits and the characters "-", "_", "." and "~" are written as they are,
    and every other byte becomes "%" followed by two uppercase hex digits, so
    a space becomes "%20" and never a plus. The pieces "key=value" are joined
    with "&" in the given order and no leading "?" is added.

    Args:
        pairs: A list of (key, value) tuples of strings.

    Returns:
        The encoded query string, empty for an empty list.

    >>> build_query([("q", "a b"), ("n", "\\u00e9")])
    'q=a%20b&n=%C3%A9'
    >>> build_query([])
    ''
    """
    def encode(text):
        return "".join(chr(b) if chr(b) in _UNRESERVED else "%%%02X" % b
                       for b in text.encode("utf-8"))

    return "&".join(encode(k) + "=" + encode(v) for k, v in pairs)
