"""
Automatic unit tests of now_utc()
"""

import unittest
import datetime as dt

from unittest import mock

import poptus


class TestNowUtc(unittest.TestCase):
    def test_mock(self):
        # Set one test to confirm that hour is reported in 24-hour time.  Also
        # test zero padding of single-digit values
        FAKES = [
            ("2012-11-30T23:59:59.123456+00:00",
             dt.datetime(year=2012, month=11, day=30,
                         hour=23, minute=59, second=59, microsecond=123_456,
                         tzinfo=dt.timezone.utc)),
            ("2012-06-03T03:05:09.000004+00:00",
             dt.datetime(
                 year=2012, month=6, day=3,
                 hour=3, minute=5, second=9, microsecond=4,
                 tzinfo=dt.timezone.utc
             ))
        ]

        for expected, fake in FAKES:
            # Mocking datetime's functionality is not straightforward.  We
            # accept mocking the entire module for this single test under the
            # unfortunate but reasonable assumption that now_utc() is
            # implemented to use datetime.datetime.now() and no other
            # functionality in datetime.datetime.  If the implementation is
            # changed, this test should let us know that it needs updating as
            # well by failing.
            with mock.patch("datetime.datetime", wraps=dt.datetime) as dtw:
                dtw.now.return_value = fake
                utc = poptus.now_utc()
                dtw.now.assert_called_once_with(dt.timezone.utc)
            self.assertIsInstance(utc, str)
            self.assertEqual(utc, expected)

    def test_real(self):
        # Confirm datetime details:
        # fromisoformat() does not accept 24:00:00 even though some versions of
        # ISO 8601 do.
        dt.datetime.fromisoformat("1999-12-31T23:59:59")
        dt.datetime.fromisoformat("2000-01-01T00:00:00")
        # This "failed" with Python 3.14 on an Ubuntu 26.04 runner
        # with self.assertRaises(ValueError):
        #     dt.datetime.fromisoformat("1999-12-31T24:00:00")
        # datetime does not accept year 0 even though ISO 8601 does.
        self.assertEqual(dt.datetime.min, dt.datetime(1, 1, 1, 0, 0))
        self.assertEqual(dt.datetime.max, dt.datetime(9999, 12, 31, 23, 59, 59, 999999))

        # Check actual functionality and that result is compatible with
        # Python's fromisoformat(), which users might want to use.
        lower = dt.datetime.now(dt.timezone.utc)
        utc = poptus.now_utc()
        upper = dt.datetime.now(dt.timezone.utc)

        # Check string format of result
        timestamp, offset = utc.split("+")
        date, time = timestamp.split("T")
        year, month, day = date.split("-")
        time, usec = time.split(".")
        hour, minutes, sec = time.split(":")

        self.assertEqual(len(year), 4)
        self.assertEqual(len(month), 2)
        self.assertEqual(len(day), 2)
        self.assertTrue(0 <= int(year) <= 9999)
        self.assertTrue(1 <= int(month) <= 12)
        self.assertTrue(1 <= int(day) <= 31)

        self.assertEqual(len(hour), 2)
        self.assertEqual(len(minutes), 2)
        self.assertEqual(len(sec), 2)
        self.assertEqual(len(usec), 6)
        # Assume that now_utc() could produce standard-conforming hour values
        # even if the implementation never will.
        self.assertTrue(0 <= int(hour) <= 24)
        self.assertTrue(0 <= int(minutes) <= 59)
        self.assertTrue(0 <= int(sec) <= 59)
        self.assertTrue(0 <= int(usec) <= 999999)

        self.assertEqual(offset, "00:00")

        # Check validity of values
        self.assertTrue(lower <= dt.datetime.fromisoformat(utc) <= upper)
