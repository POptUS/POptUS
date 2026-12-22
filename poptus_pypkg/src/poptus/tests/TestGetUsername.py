"""
Automatic unit tests of get_username()
"""

import unittest

from unittest import mock

import poptus


class TestGetUsername(unittest.TestCase):

    def test_username(self):
        username = poptus.get_username()
        self.assertIsInstance(username, str)
        self.assertNotEqual(username, "")

    def test_failure(self):
        def mock_failure():
            raise OSError("Could not find username")

        with mock.patch("getpass.getuser", new=mock_failure):
            self.assertEqual(poptus.get_username(), "unknown")

        with mock.patch("getpass.getuser", return_value=""):
            with self.assertRaisesRegex(RuntimeError, "Username is empty"):
                poptus.get_username()
