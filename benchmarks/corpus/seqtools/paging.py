"""Paging helpers for lists that are shown a page at a time.

Pages and item numbers are counted from 1, the way they are shown to users.
Nothing here keeps state or modifies its arguments.
"""


def page_slice(items, page, per_page=10):
    """Return the items that belong on one page.

    Page 1 holds the first per_page items, page 2 the next per_page items,
    and so on. The last page may be shorter. A page past the end of the list
    is not an error and gives an empty list.

    Args:
        items: A list, possibly empty.
        page: The page number, an int of at least 1.
        per_page: Items per page, an int of at least 1. Defaults to 10.

    Returns:
        A new list with at most per_page items.

    Raises:
        ValueError: If page or per_page is smaller than 1.

    >>> page_slice(list(range(1, 8)), 2, per_page=3)
    [4, 5, 6]
    >>> page_slice([1, 2, 3], 5)
    []
    """
    if page < 1 or per_page < 1:
        raise ValueError("page and per_page must be at least 1")
    start = (page - 1) * per_page
    return list(items[start:start + per_page])


def page_count(total, per_page=10):
    """Return how many pages are needed to show a number of items.

    The count is rounded up, so a partly filled last page counts as a page.
    Zero items need zero pages.

    Args:
        total: The number of items, an int of 0 or more.
        per_page: Items per page, an int of at least 1. Defaults to 10.

    Returns:
        The number of pages as an int.

    Raises:
        ValueError: If total is negative or per_page is smaller than 1.

    >>> page_count(25, per_page=10)
    3
    >>> page_count(0)
    0
    """
    if total < 0 or per_page < 1:
        raise ValueError("total must not be negative and per_page must be positive")
    return -(-total // per_page)


def page_window(current, total_pages, radius=2):
    """List the page numbers to show around the current page.

    The window runs from current - radius to current + radius, both ends
    included, and is cut off at page 1 and at total_pages, so it can be
    shorter than 2 * radius + 1 numbers. With no pages the window is empty.

    Args:
        current: The current page, an int from 1 to total_pages.
        total_pages: The number of pages, an int of 0 or more.
        radius: How many pages to show on each side. Defaults to 2.

    Returns:
        A list of ascending page numbers.

    Raises:
        ValueError: If total_pages is above 0 and current is outside 1 to
            total_pages.

    >>> page_window(5, 10)
    [3, 4, 5, 6, 7]
    >>> page_window(1, 3, radius=1)
    [1, 2]
    """
    if total_pages == 0:
        return []
    if not 1 <= current <= total_pages:
        raise ValueError("current must be between 1 and total_pages")
    low = max(1, current - radius)
    high = min(total_pages, current + radius)
    return list(range(low, high + 1))


def page_bounds(page, per_page, total):
    """Give the first and last item number shown on a page.

    Item numbers count from 1 and both ends are inclusive, so page 2 with 10
    per page covers items 11 to 20. On the last page the end is cut off at
    total, so the result never names an item that does not exist. A page that
    starts after the last item gives (0, 0).

    Args:
        page: The page number, an int of at least 1.
        per_page: Items per page, an int of at least 1.
        total: The number of items, an int of 0 or more.

    Returns:
        A tuple (first, last) of item numbers.

    Raises:
        ValueError: If page or per_page is smaller than 1.

    >>> page_bounds(2, 10, 25)
    (11, 20)
    >>> page_bounds(4, 10, 25)
    (0, 0)
    """
    if page < 1 or per_page < 1:
        raise ValueError("page and per_page must be at least 1")
    first = (page - 1) * per_page + 1
    if first > total:
        return (0, 0)
    return (first, min(page * per_page, total))
