"""
Automatic unit tests of get_username()
"""

import unittest

from unittest import mock

from poptus._get_username import get_username


class TestGetUsername(unittest.TestCase):

    def test_username(self):
        username = get_username()
        self.assertIsInstance(username, str)
        self.assertNotEqual(username, "")

    def test_failure(self):
        def mock_failure():
            raise OSError("Could not find username")

        with mock.patch("getpass.getuser", new=mock_failure):
            self.assertEqual(get_username(), "unknown")

        with mock.patch("getpass.getuser", return_value=""):
            with self.assertRaisesRegex(RuntimeError, "Username is empty"):
                get_username()
