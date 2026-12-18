"""
Automatic unittest of get_username()
"""

import unittest

import poptus


class TestGetUsername(unittest.TestCase):

    def test_username(self):
        username = poptus.get_username()
        self.assertTrue(isinstance(username, str))
        self.assertNotEqual(username, "")
