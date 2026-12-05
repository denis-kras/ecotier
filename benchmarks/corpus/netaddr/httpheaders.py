"""Parsers for a few common HTTP header values, working on plain strings."""


def parse_content_type(value):
    """Split a Content-Type value into a media type and its parameters.

    The media type is lowercased. Parameter names are lowercased, values keep
    their case, and one pair of double quotes around a value is removed. A
    parameter without "=" is skipped and a repeated name keeps its last value.

    Args:
        value: The header value text.

    Returns:
        A tuple (media_type, params) with a string and a dict of strings.

    >>> parse_content_type('Text/HTML; charset="UTF-8"')
    ('text/html', {'charset': 'UTF-8'})
    """
    parts = [part.strip() for part in value.split(";")]
    params = {}
    for part in parts[1:]:
        name, equals, text = part.partition("=")
        if not equals:
            continue
        text = text.strip()
        if len(text) >= 2 and text[0] == text[-1] == '"':
            text = text[1:-1]
        params[name.strip().lower()] = text
    return parts[0].lower(), params


def parse_accept(value):
    """Order the media ranges of an Accept value by preference.

    The value is a comma separated list of media ranges with an optional
    "q=" weight each, and a missing weight counts as 1. Ranges are returned
    lowercased, best weight first; equal weights keep the written order. A
    weight of 0, or one that is not a number, makes the range unacceptable
    and it is left out.

    Args:
        value: The header value text.

    Returns:
        A list of media range strings, most preferred first.

    >>> parse_accept("text/html, application/json;q=0.5, */*;q=0.1")
    ['text/html', 'application/json', '*/*']
    """
    entries = []
    for index, item in enumerate(value.split(",")):
        pieces = [piece.strip() for piece in item.split(";")]
        if not pieces[0]:
            continue
        weight = 1.0
        for piece in pieces[1:]:
            if piece.lower().startswith("q="):
                try:
                    weight = float(piece[2:])
                except ValueError:
                    weight = 0.0
        if weight > 0:
            entries.append((-weight, index, pieces[0].lower()))
    return [entry[2] for entry in sorted(entries)]


def cache_max_age(value):
    """Read the max-age lifetime from a Cache-Control value.

    Directive names are compared without regard to case. The first "max-age"
    directive decides, and "s-maxage" is a different directive that is
    ignored. The value, with optional double quotes, must be made of digits.

    Args:
        value: The header value text.

    Returns:
        The lifetime in seconds as an int, or None if there is no max-age
        directive or its value is not a whole number.

    >>> cache_max_age("public, max-age=3600")
    3600
    """
    for item in value.split(","):
        name, equals, number = item.strip().partition("=")
        if equals and name.strip().lower() == "max-age":
            number = number.strip().strip('"')
            return int(number) if number.isascii() and number.isdigit() else None
    return None


def parse_byte_range(value, size):
    """Resolve a single Range header value against a resource size.

    The value is "bytes=first-last", "bytes=first-" or "bytes=-count", and
    the result holds inclusive offsets. An open range runs to the last byte.
    A suffix range covers the last count bytes, or the whole resource if count
    is larger than size. A last offset beyond the end is cut back to size - 1.

    Args:
        value: The header value text.
        size: The resource size in bytes, an int of at least 1.

    Returns:
        A tuple (start, end) of inclusive offsets.

    Raises:
        ValueError: If the unit is not "bytes", the text is malformed, the
            suffix count is 0, or the start is at or after size.

    >>> parse_byte_range("bytes=0-99", 1000)
    (0, 99)
    >>> parse_byte_range("bytes=-500", 1000)
    (500, 999)
    """
    unit, equals, spec = value.strip().partition("=")
    first, dash, last = spec.strip().partition("-")
    digits = first + last
    if unit.strip().lower() != "bytes" or not equals or size < 1 or not dash             or not digits.isascii() or not digits.isdigit():
        raise ValueError("malformed or unsupported range")
    if not first:
        if int(last) == 0:
            raise ValueError("empty suffix range")
        return max(size - int(last), 0), size - 1
    start = int(first)
    end = int(last) if last else size - 1
    if start >= size or end < start:
        raise ValueError("unsatisfiable range")
    return start, min(end, size - 1)
