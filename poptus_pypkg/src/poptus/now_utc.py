import datetime as dt


def now_utc():
    """
    :return: Current date/time as an ISO 8601 string YYYY-mm-ddTHH:MM:SS.uuuuuu+0000,
        where uuuuuu represents microseconds and the zero offset indicates UTC.
    """
    return dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%f%z')
