"""
Automatic unit tests of get_platform_information()
"""

import unittest.mock

from poptus._get_platform_information import get_platform_information


class TestGetPlatformInformation(unittest.TestCase):
    def setUp(self):
        self.__UNKNOWN = "unknown"
        self.__KEYS = {"Hostname", "Machine",
                       "OS", "OSVersion",
                       "Platform", "PlatformVersion"}

    def test_error(self):
        def mock_error():
            raise RuntimeError("Could not determine hostname")

        with unittest.mock.patch("socket.gethostname", new=mock_error):
            info = get_platform_information()
        self.assertEqual(set(info), self.__KEYS)
        for key, value in info.items():
            self.assertIsInstance(value, str)
            if key == "Hostname":
                self.assertEqual(value, self.__UNKNOWN)
            else:
                self.assertNotEqual(value, "")

    def test_content(self):
        info = get_platform_information()

        self.assertEqual(set(info), self.__KEYS)
        for value in info.values():
            self.assertIsInstance(value, str)
            self.assertNotEqual(value, "")
