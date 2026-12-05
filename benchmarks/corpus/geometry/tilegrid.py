"""Laying out tiles on a grid: counting, numbering and positions.

Columns and rows are counted from 0, starting at the top left cell. All sizes
are in the same unit, for example pixels or centimetres.
"""


def tiles_needed(area_w, area_h, tile_w, tile_h):
    """Return how many whole tiles are needed to cover a rectangular area.

    Tiles are laid in straight rows and columns with no gaps. A tile that
    sticks out past the edge still counts as a whole tile, so each direction
    is rounded up before the two counts are multiplied.

    Args:
        area_w: Width of the area to cover, positive.
        area_h: Height of the area to cover, positive.
        tile_w: Width of one tile, positive.
        tile_h: Height of one tile, positive.

    Returns:
        The number of tiles as an int.

    Raises:
        ValueError: If any of the four sizes is not positive.

    >>> tiles_needed(10, 10, 5, 5)
    4
    >>> tiles_needed(0.5, 1, 0.5, 0.5)
    2
    """
    if min(area_w, area_h, tile_w, tile_h) <= 0:
        raise ValueError("all sizes must be positive")
    across = -(-area_w // tile_w)
    down = -(-area_h // tile_h)
    return int(across * down)


def cell_index(col, row, columns):
    """Return the running number of a grid cell, counting row by row.

    Numbering starts at 0 in the top left cell and goes along each row from
    left to right before moving to the next row, so the index is
    row * columns + col.

    Args:
        col: Column of the cell, from 0 to columns - 1.
        row: Row of the cell, 0 or more.
        columns: Number of columns in the grid, at least 1.

    Returns:
        The index of the cell as an int.

    Raises:
        ValueError: If col is outside 0 to columns - 1, or row is negative.

    >>> cell_index(0, 0, 4)
    0
    >>> cell_index(1, 1, 4)
    5
    """
    if not 0 <= col < columns:
        raise ValueError("col must be in 0 to columns - 1")
    if row < 0:
        raise ValueError("row must not be negative")
    return row * columns + col


def cell_origin(col, row, cell_w, cell_h, gap=0):
    """Return the top left corner of a cell in a grid with gaps.

    Neighbouring cells are separated by gap in both directions, and there is
    no gap before the first column or the first row. The corner of the cell in
    column 0 and row 0 is therefore (0, 0).

    Args:
        col: Column of the cell, 0 or more.
        row: Row of the cell, 0 or more.
        cell_w: Width of every cell.
        cell_h: Height of every cell.
        gap: Space between neighbouring cells. Defaults to 0.

    Returns:
        The corner as an (x, y) tuple.

    >>> cell_origin(2, 1, 10, 20)
    (20, 20)
    >>> cell_origin(2, 1, 10, 20, gap=3)
    (26, 23)
    """
    return (col * (cell_w + gap), row * (cell_h + gap))


def fit_count(total, tile, gap=0):
    """Return how many tiles fit in one row, with gaps between them.

    Tiles of the given size are placed one after another with gap between
    neighbours. There is no gap after the last tile, so n tiles need
    n * tile + (n - 1) * gap of room. A tile that is larger than the room
    gives 0, and a tile that fits exactly counts.

    Args:
        total: The room available, not negative.
        tile: Size of one tile, positive.
        gap: Space between neighbouring tiles, not negative. Defaults to 0.

    Returns:
        The largest number of tiles that fit, as an int.

    Raises:
        ValueError: If tile is not positive or gap is negative.

    >>> fit_count(100, 20)
    5
    >>> fit_count(10, 20)
    0
    """
    if tile <= 0 or gap < 0:
        raise ValueError("tile must be positive and gap not negative")
    return int((total + gap) // (tile + gap))
