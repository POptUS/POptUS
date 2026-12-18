"""
Automatic unittest of now_utc()
"""

import unittest
import datetime as dt

from unittest import mock

import poptus


class TestNowUtc(unittest.TestCase):
    def test_now_utc(self):
        # Set test to confirm that hour is reported in military time.
        fake = dt.datetime(
            year=2012, month=6, day=3,
            hour=23, minute=59, second=59, microsecond=123_456

        )
        with mock.patch("datetime.datetime", wraps=dt.datetime) as dtw:
            dtw.now.return_value = fake
            utc = poptus.now_utc()
        self.assertTrue(isinstance(utc, str))

        datetime, timezone = utc.split()
        self.assertEqual(timezone, "UTC")
        date, time = datetime.split("T")

        y, m, d = date.split("-")
        self.assertEqual(int(y), fake.year)
        self.assertEqual(int(m), fake.month)
        self.assertEqual(int(d), fake.day)

        time, us = time.split(".")
        h, m, s = time.split(":")
        self.assertEqual(int(h), fake.hour)
        self.assertEqual(int(m), fake.minute)
        self.assertEqual(int(s), fake.second)
        self.assertEqual(int(us), fake.microsecond)
