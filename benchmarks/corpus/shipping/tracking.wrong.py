"""Tracking status rules: transitions, final states, attempts and returns."""

_FINAL = ("delivered", "returned")
_MOVES = {
    ("label_created", "pickup"): "in_transit",
    ("in_transit", "arrive_hub"): "in_transit",
    ("in_transit", "out_for_delivery"): "out_for_delivery",
    ("out_for_delivery", "delivered"): "delivered",
    ("out_for_delivery", "attempt_failed"): "delivery_attempted",
    ("delivery_attempted", "out_for_delivery"): "out_for_delivery",
    ("delivery_attempted", "return_started"): "returned",
}


def next_status(current, event):
    """Return the tracking status after a scan event.

    A final status ("delivered" or "returned") never changes, whatever the
    event. The event "lost" moves any other status to "exception". For the
    other statuses the listed moves apply: label_created with pickup gives
    in_transit, in_transit with out_for_delivery gives out_for_delivery,
    out_for_delivery with delivered gives delivered, out_for_delivery with
    attempt_failed gives delivery_attempted, delivery_attempted with
    out_for_delivery gives out_for_delivery, and delivery_attempted with
    return_started gives returned. An event that is not listed for the status
    leaves the status as it is.

    Args:
        current: The current status as text.
        event: The scan event as text.

    Returns:
        The new status as text.

    >>> next_status("label_created", "pickup")
    'in_transit'
    >>> next_status("delivered", "pickup")
    'delivered'
    """
    if current in _FINAL:
        return current
    if event == "lost":
        return "exception"
    return _MOVES.get((current, event), current)


def is_final(status):
    """Tell whether a status ends the life of a parcel.

    Only "delivered" and "returned" are final. The comparison is exact, so a
    status in a different letter case is not final.

    Args:
        status: The status as text.

    Returns:
        True for a final status, otherwise False.

    >>> is_final("returned")
    True
    >>> is_final("in_transit")
    False
    """
    return status in _FINAL


def attempts_left(failed_attempts, max_attempts=3):
    """Return the delivery attempts that remain for a parcel.

    The result is max_attempts minus the failed attempts, but never below 0:
    a parcel that has used up or passed its attempts has 0 left.

    Args:
        failed_attempts: Failed attempts so far, an int not negative.
        max_attempts: Attempts allowed in total. Defaults to 3.

    Returns:
        The remaining attempts as an int from 0 upwards.

    Raises:
        ValueError: If failed_attempts is negative.

    >>> attempts_left(1)
    2
    >>> attempts_left(5)
    0
    """
    if failed_attempts < 0:
        raise ValueError("failed_attempts must not be negative")
    return max(0, max_attempts - failed_attempts)


def return_due(status, failed_attempts, days_held, max_attempts=3, max_days=7):
    """Tell whether a parcel must now go back to the sender.

    A parcel with a final status is never due. Any other parcel is due when
    either condition holds: the failed attempts have reached max_attempts
    (equal counts as reached), or it has been held for more than max_days days
    (exactly max_days is not more).

    Args:
        status: The current status as text.
        failed_attempts: Failed delivery attempts, an int not negative.
        days_held: Days the parcel has been held, an int not negative.
        max_attempts: Attempts allowed. Defaults to 3.
        max_days: Days it may be held. Defaults to 7.

    Returns:
        True when the parcel is due for return, otherwise False.

    >>> return_due("delivered", 5, 20)
    False
    >>> return_due("in_transit", 0, 2)
    False
    """
    if is_final(status):
        return False
    return failed_attempts >= max_attempts and days_held > max_days
