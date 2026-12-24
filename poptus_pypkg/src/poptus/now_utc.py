import datetime as dt


def now_utc():
    """
    :return: Current timestamp as an ISO 8601 string YYYY-MM-DDThh:mm:ss.uuuuuu+00:00,
        where uuuuuu represents microseconds and the zero offset indicates UTC.
    """
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="microseconds")
