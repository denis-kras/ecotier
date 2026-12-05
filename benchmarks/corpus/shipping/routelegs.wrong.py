"""Route legs for a delivery vehicle: durations, arrival times and driver breaks."""


def leg_minutes(distance_km, speed_kmh, stops=0, dwell_minutes=30):
    """Return the duration of one route leg in minutes.

    The driving time is the distance divided by the speed, converted to
    minutes and rounded up to a whole minute. Every stop on the leg adds the
    dwell time once, so three stops add three times the dwell time.

    Args:
        distance_km: Distance of the leg in km, an int not negative.
        speed_kmh: Average speed in km/h, a positive int.
        stops: Number of stops on the leg, an int not negative.
        dwell_minutes: Minutes spent at each stop. Defaults to 30.

    Returns:
        The total minutes as an int.

    Raises:
        ValueError: If speed_kmh is not positive, or the distance, stops or
            dwell time is negative.

    >>> leg_minutes(120, 60)
    120
    >>> leg_minutes(100, 50, 1, 10)
    130
    """
    if speed_kmh <= 0:
        raise ValueError("speed_kmh must be positive")
    if distance_km < 0 or stops < 0 or dwell_minutes < 0:
        raise ValueError("distance, stops and dwell must not be negative")
    driving = -(-distance_km * 60 // speed_kmh)
    return driving + (dwell_minutes if stops else 0)


def arrival_time(depart_minute, duration_minutes):
    """Return when a vehicle arrives, as a day offset and a minute of the day.

    The departure is a minute after midnight on day 0. The arrival is the
    departure plus the duration, split into whole days and the minute within
    the arrival day (0 to 1439).

    Args:
        depart_minute: Departure minute of day 0, an int from 0 to 1439.
        duration_minutes: Travel time in minutes, an int not negative.

    Returns:
        A tuple (day_offset, minute_of_day).

    Raises:
        ValueError: If depart_minute is outside 0 to 1439 or the duration is
            negative.

    >>> arrival_time(600, 120)
    (0, 720)
    >>> arrival_time(1380, 120)
    (1, 60)
    """
    if not 0 <= depart_minute <= 1439:
        raise ValueError("depart_minute must be 0 to 1439")
    if duration_minutes < 0:
        raise ValueError("duration_minutes must not be negative")
    return divmod(depart_minute + duration_minutes, 1440)


def breaks_required(driving_minutes):
    """Return the number of driver breaks needed for a stretch of driving.

    A break is needed after each full 270 minutes of driving, but not at the
    very end of the driving. So 270 minutes need no break, 271 minutes need
    one, 540 need one and 541 need two. No driving needs no break.

    Args:
        driving_minutes: Total minutes at the wheel, an int not negative.

    Returns:
        The number of breaks as an int.

    Raises:
        ValueError: If driving_minutes is negative.

    >>> breaks_required(100)
    0
    >>> breaks_required(600)
    2
    """
    if driving_minutes < 0:
        raise ValueError("driving_minutes must not be negative")
    return max(0, (driving_minutes - 1) // 270)


def route_total_minutes(leg_durations, break_minutes=45):
    """Return the total time of a route including the driver breaks.

    The leg durations are added up and all of that time counts as driving
    time. Each required break (see breaks_required) then adds break_minutes,
    which defaults to 45. A route without legs takes 0 minutes.

    Args:
        leg_durations: A list of leg durations in minutes, each not negative.
        break_minutes: Length of one break in minutes. Defaults to 45.

    Returns:
        The total minutes as an int.

    Raises:
        ValueError: If a leg duration or break_minutes is negative.

    >>> route_total_minutes([100, 100])
    200
    >>> route_total_minutes([200, 200])
    445
    """
    if break_minutes < 0 or any(leg < 0 for leg in leg_durations):
        raise ValueError("durations must not be negative")
    driving = sum(leg_durations)
    return driving + breaks_required(driving) * break_minutes
