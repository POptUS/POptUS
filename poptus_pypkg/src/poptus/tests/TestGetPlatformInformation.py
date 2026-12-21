"""
Automatic unit tests of get_platform_information()
"""

import unittest

import poptus


class TestGetPlatformInformation(unittest.TestCase):
    def test_content(self):
        KEYS = {
            "Hostname", "Machine",
            "OS", "OSVersion",
            "Platform", "PlatformVersion"
        }

        info = poptus.get_platform_information()

        self.assertEqual(set(info), KEYS)
        for key, value in info.items():
            self.assertTrue(isinstance(value, str))
            self.assertNotEqual(value, "")
