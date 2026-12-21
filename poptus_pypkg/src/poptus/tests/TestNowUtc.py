"""
Automatic unit tests of now_utc()
"""

import unittest
import datetime as dt

from unittest import mock

import poptus


class TestNowUtc(unittest.TestCase):
    def test_now_utc(self):
        # Set one test to confirm that hour is reported in 24-hour time.  Also
        # test zero padding of single-digit values
        FAKES = [
            dt.datetime(
                year=2012, month=11, day=30,
                hour=23, minute=59, second=59, microsecond=123_456,
                tzinfo=dt.timezone.utc
            ),
            dt.datetime(
                year=2012, month=6, day=3,
                hour=3, minute=5, second=9, microsecond=4,
                tzinfo=dt.timezone.utc
            )
        ]
        EXPECTED = [
            "2012-11-30T23:59:59.123456+0000",
            "2012-06-03T03:05:09.000004+0000"
        ]
        for fake, expected_utc in zip(FAKES, EXPECTED):
            with mock.patch("datetime.datetime", wraps=dt.datetime) as dtw:
                dtw.now.return_value = fake
                utc = poptus.now_utc()
            self.assertIsInstance(utc, str)
            self.assertEqual(utc, expected_utc)
