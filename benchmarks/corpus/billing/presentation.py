"""Presentation of invoice text: amounts, due messages, line labels, titles.

Amounts are ints in cents. Every function returns plain text.
"""


def format_money(cents, symbol="$"):
    """Format an amount of cents as text for an invoice.

    The text is the symbol, the whole units with a comma between each group
    of three digits, a point and exactly two decimals. A negative amount
    gets a minus sign in front of the symbol, for example "-$5.00". The
    symbol defaults to "$".

    Args:
        cents: The amount in cents, an int that may be negative.
        symbol: Text written before the number. Defaults to "$".

    Returns:
        The formatted string.

    >>> format_money(123456)
    '$1,234.56'
    >>> format_money(5, "EUR ")
    'EUR 0.05'
    """
    sign = "-" if cents < 0 else ""
    whole, fraction = divmod(abs(cents), 100)
    return f"{sign}{symbol}{whole:,}.{fraction:02d}"


def due_text(days_until_due):
    """Describe a due date relative to today in words.

    More than 1 day left gives "due in N days", exactly 1 day gives "due
    tomorrow" and 0 gives "due today". An invoice that is 1 day late gives
    "1 day overdue" and a later one gives "N days overdue".

    Args:
        days_until_due: Days until the due date, an int. Negative once the
            invoice is overdue.

    Returns:
        The message as a string.

    >>> due_text(5)
    'due in 5 days'
    >>> due_text(-1)
    '1 day overdue'
    """
    if days_until_due > 1:
        return f"due in {days_until_due} days"
    if days_until_due == 1:
        return "due tomorrow"
    if days_until_due == 0:
        return "due today"
    late = -days_until_due
    return f"{late} day overdue" if late == 1 else f"{late} days overdue"


def line_label(description, quantity, unit_cents):
    """Build the one-line label that is printed for an invoice line.

    The label is the description, a space, "x" and the quantity, " @ " and
    the unit price written like format_money with the dollar symbol, for
    example "Widget x3 @ $2.50".

    Args:
        description: Text describing the item.
        quantity: Number of units, an int.
        unit_cents: Price of one unit in cents, an int, not negative.

    Returns:
        The label as a string.

    >>> line_label("Widget", 3, 250)
    'Widget x3 @ $2.50'
    >>> line_label("Setup fee", 1, 120000)
    'Setup fee x1 @ $1,200.00'
    """
    return f"{description} x{quantity} @ {format_money(unit_cents)}"


def shorten_description(text, limit):
    """Shorten a description so that it fits in a fixed number of characters.

    A text of at most limit characters is returned unchanged. A longer text
    is cut to its first limit minus 3 characters followed by three points,
    so the result is exactly limit characters long.

    Args:
        text: The description.
        limit: Largest allowed length, an int of at least 4.

    Returns:
        The text, possibly shortened.

    Raises:
        ValueError: If limit is below 4.

    >>> shorten_description("Consulting hours", 20)
    'Consulting hours'
    >>> shorten_description("Annual maintenance contract", 15)
    'Annual maint...'
    """
    if limit < 4:
        raise ValueError("limit must be at least 4")
    if len(text) <= limit:
        return text
    return text[: limit - 3] + "..."
