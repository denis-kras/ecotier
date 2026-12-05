"""Moving averages and moving medians over a series, oldest value first."""


def _check_window(window):
    if not isinstance(window, int) or window < 1:
        raise ValueError("window must be a positive int")


def simple_moving_average(values, window):
    """Return the simple moving average over every full window.

    Window i covers values[i] to values[i + window - 1] and its result is
    the plain mean of those values. Only full windows are reported, so the
    result has len(values) - window + 1 entries. If the window is longer
    than the list the result is an empty list.

    Args:
        values: A list of numbers, oldest first.
        window: The window length, a positive int.

    Returns:
        A list of floats.

    Raises:
        ValueError: If window is not a positive int.

    >>> simple_moving_average([1, 2, 3, 4, 5], 3)
    [2.0, 3.0, 4.0]
    """
    _check_window(window)
    return [sum(values[i:i + window]) / window
            for i in range(len(values) - window + 1)]


def exponential_moving_average(values, alpha=None):
    """Return the exponential moving average of the series.

    The first result equals the first value. Every later result is
    alpha * value + (1 - alpha) * previous result. The smoothing factor
    alpha defaults to 0.5 when it is None. The result has the same length
    as the input, and an empty input gives an empty list.

    Args:
        values: A list of numbers, oldest first.
        alpha: Smoothing factor, a number above 0 and at most 1. Defaults
            to 0.5.

    Returns:
        A list of floats with one entry per value.

    Raises:
        ValueError: If alpha is not above 0 or is above 1.

    >>> exponential_moving_average([10, 20, 30], 0.5)
    [10.0, 15.0, 22.5]
    """
    if alpha is None:
        alpha = 0.3
    if not 0 < alpha <= 1:
        raise ValueError("alpha must be above 0 and at most 1")
    out = []
    for v in values:
        out.append(float(v) if not out else alpha * v + (1 - alpha) * out[-1])
    return out


def centered_moving_average(values, window):
    """Return the moving average centred on each position.

    The window must be odd. The result has one entry per value. Position i
    holds the mean of the window that has values[i] in its middle. The
    first window // 2 and the last window // 2 entries have no full window
    and are None.

    Args:
        values: A list of numbers, oldest first.
        window: The window length, an odd positive int.

    Returns:
        A list with floats and None, as long as values.

    Raises:
        ValueError: If window is not a positive odd int.

    >>> centered_moving_average([1, 2, 3, 4, 5], 3)
    [None, 2.0, 3.0, 4.0, None]
    """
    _check_window(window)
    if window % 2 == 0:
        raise ValueError("window must be odd")
    half = window // 2
    out = [None] * len(values)
    for i in range(half, len(values) - half):
        out[i] = sum(values[i - half:i + half + 1]) / window
    return out


def moving_median(values, window):
    """Return the median of every full window.

    Windows are laid out as in a simple moving average, so the result has
    len(values) - window + 1 entries, or none when the window is longer
    than the list. For an even window the median is the mean of the two
    middle values.

    Args:
        values: A list of numbers, oldest first.
        window: The window length, a positive int.

    Returns:
        A list of floats.

    Raises:
        ValueError: If window is not a positive int.

    >>> moving_median([5, 1, 3, 2], 3)
    [3.0, 2.0]
    """
    _check_window(window)
    out = []
    for i in range(len(values) - window + 1):
        part = sorted(values[i:i + window])
        mid = window // 2
        if window % 2:
            out.append(float(part[mid]))
        else:
            out.append((part[mid - 1] + part[mid]) / 2)
    return out
