"""Audit log levels and helpers for deciding what gets recorded.

There are six levels, from lowest to highest: verbose, info, notice, warn,
error and alert. Level names are lower case strings.
"""

_LEVELS = ("verbose", "info", "notice", "warn", "error", "alert")


def level_value(name):
    """Return the numeric value of an audit level.

    The values are verbose 10, info 20, notice 30, warn 40, error 50 and
    alert 60. Names must be given in lower case exactly as listed.

    Args:
        name: The level name, a str.

    Returns:
        The value as an int from 10 to 60.

    Raises:
        ValueError: If the name is not one of the six levels.

    >>> level_value("notice")
    30
    >>> level_value("alert")
    60
    """
    if name not in _LEVELS:
        raise ValueError("unknown audit level: %r" % (name,))
    return (_LEVELS.index(name) + 1) * 10


def should_record(event_level, threshold):
    """Tell whether an event is important enough to be recorded.

    An event is recorded when its level is at or above the threshold level,
    so an event with exactly the threshold level is recorded. An event at
    level alert is always recorded, whatever the threshold.

    Args:
        event_level: The level name of the event.
        threshold: The lowest level name that is recorded.

    Returns:
        True when the event is recorded and False otherwise.

    Raises:
        ValueError: If either level name is unknown.

    >>> should_record("error", "warn")
    True
    >>> should_record("info", "notice")
    False
    """
    value = level_value(event_level)
    return value >= level_value(threshold) or value == 60


def escalate(level, steps=1):
    """Raise an audit level by a number of steps.

    Each step moves one level up the list, for example from info to notice.
    The result stops at alert: asking for more steps than there are levels
    left still gives alert. A negative number of steps is not allowed.

    Args:
        level: The starting level name.
        steps: How many levels to move up, an int that is not negative.
            Defaults to 1.

    Returns:
        The resulting level name as a str.

    Raises:
        ValueError: If the level is unknown or steps is negative.

    >>> escalate("info")
    'notice'
    >>> escalate("warn", 1)
    'error'
    """
    if steps < 0:
        raise ValueError("steps must not be negative")
    index = _LEVELS.index(level) if level in _LEVELS else -1
    if index < 0:
        raise ValueError("unknown audit level: %r" % (level,))
    return _LEVELS[min(index + steps, len(_LEVELS) - 1)]


def redact_fields(record, fields):
    """Return a copy of a log record with sensitive values masked.

    Every key of the record whose name matches one of the fields is given
    the value "***". Names are compared without regard to upper or lower
    case, so "Password" matches the field "password". Other keys keep their
    values and the input record is left as it is.

    Args:
        record: A dict with str keys.
        fields: An iterable of field names to hide.

    Returns:
        A new dict with the same keys.

    >>> redact_fields({"user": "ann", "token": "abc"}, ["token"])
    {'user': 'ann', 'token': '***'}
    >>> redact_fields({}, ["token"])
    {}
    """
    hide = {f.lower() for f in fields}
    return {k: ("***" if k.lower() in hide else v) for k, v in record.items()}
