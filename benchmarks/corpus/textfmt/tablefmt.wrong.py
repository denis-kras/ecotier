"""Plain text tables: padding cells, measuring columns and drawing rows.

Cells are measured with len(). The functions return strings and never print.
"""

ALIGNMENTS = ("left", "right", "center")


def align_cell(text, width, align="left"):
    """Pad a cell to a width according to an alignment.

    The alignment is "left" (text first, padding after it), "right" (padding
    first) or "center". When a centred cell needs an odd amount of padding,
    the extra space goes on the left. The alignment defaults to "left". Text
    that is as long as the width or longer is returned unchanged.

    Args:
        text: The cell text.
        width: The wanted width in characters.
        align: One of "left", "right" and "center". Defaults to "left".

    Returns:
        The padded text.

    Raises:
        ValueError: If align is not one of the three names.

    >>> align_cell("ab", 5, "right")
    '   ab'
    >>> align_cell("ab", 6, "center")
    '  ab  '
    """
    if align not in ALIGNMENTS:
        raise ValueError(f"unknown alignment: {align}")
    gap = width - len(text)
    if gap <= 0:
        return text
    if align == "left":
        return text + " " * gap
    if align == "right":
        return " " * gap + text
    right = (gap + 1) // 2
    return " " * (gap - right) + text + " " * right


def column_widths(rows):
    """Measure the width of every column in a list of rows.

    The width of a column is the length of its longest cell, where each cell
    is converted with str() first. The number of columns is the length of the
    longest row, and a row with no cell in a column counts as 0 there. No rows
    give an empty list.

    Args:
        rows: A list of lists of cells.

    Returns:
        A list of ints.

    >>> column_widths([["id", "name"], [7, "Bo"]])
    [2, 4]
    >>> column_widths([])
    []
    """
    count = max((len(row) for row in rows), default=0)
    widths = [0] * count
    for row in rows:
        for index, cell in enumerate(row):
            widths[index] = max(widths[index], len(str(cell)))
    return widths


def render_rows(rows, aligns=None, gap=2):
    """Draw rows as lines of aligned text.

    Each cell is padded to the width of its column, and the cells of a row are
    joined by gap spaces. A row with too few cells is filled up with empty
    cells. Spaces at the end of each line are removed. The aligns argument is
    a list with one alignment name per column, and columns that it does not
    cover are aligned left. The lines are joined by newline characters.

    Args:
        rows: A list of lists of cells, which are converted with str().
        aligns: A list of alignment names, or None for all left.
        gap: Number of spaces between columns. Defaults to 2.

    Returns:
        The table as one string, empty for no rows.

    >>> print(render_rows([["id", "name"], ["7", "Bo"]], ["right"]))
    id  name
     7  Bo
    """
    widths = column_widths(rows)
    aligns = list(aligns or [])
    lines = []
    for row in rows:
        cells = []
        for index, width in enumerate(widths):
            text = str(row[index]) if index < len(row) else ""
            mode = aligns[index] if index < len(aligns) else "left"
            cells.append(align_cell(text, width, mode))
        lines.append((" " * gap).join(cells).rstrip())
    return "\n".join(lines)


def rule_line(widths, gap=2, char="-"):
    """Draw a separator line for a table with the given column widths.

    Each column contributes the character repeated width times, and the
    columns are joined by gap spaces. No columns give an empty string.

    Args:
        widths: A list of column widths.
        gap: Number of spaces between columns. Defaults to 2.
        char: The character that draws the line. Defaults to "-".

    Returns:
        The separator as a string.

    Raises:
        ValueError: If char is not exactly one character.

    >>> rule_line([2, 4])
    '--  ----'
    """
    if len(char) != 1:
        raise ValueError("char must be one character")
    return (" " * gap).join(char * width for width in widths)
