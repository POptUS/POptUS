"""
Automatic unittest of get_platform_information()
"""

import unittest

import poptus


class TestGetPlatformInformation(unittest.TestCase):
    def testContent(self):
        KEYS = {
            "Hostname", "Machine", "Processor",
            "OS", "OSVersion",
            "Platform", "PlatformVersion"
        }

        info = poptus.get_platform_information()

        self.assertEqual(set(info), KEYS)
        for key, value in info.items():
            self.assertTrue(isinstance(value, str))
            print(key, value)
            # self.assertNotEqual(value, "")
