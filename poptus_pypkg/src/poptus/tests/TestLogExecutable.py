"""
Automatic unittest of log_executable()
"""

import shutil
import sys
import unittest

from pathlib import Path
from unittest import mock

import poptus


class TestLogExecutable(unittest.TestCase):
    def _log_no_tool(self, msg):
        expected = [
            "Executable information",
            self.__exe,
            "Unable to collect external dependence information with ldd or otool"
        ]

        self.assertTrue(isinstance(msg, str))
        lines = [e.strip() for e in msg.split("\n") if e.strip() != ""]
        self.assertEqual(len(lines), len(expected))
        for i, each in enumerate(expected):
            self.assertEqual(lines[i], each)

    def _log(self, msg):
        expected = ["Executable information", self.__exe, "-" * 80]

        self.assertTrue(isinstance(msg, str))
        lines = [e.strip() for e in msg.split("\n") if e.strip() != ""]
        self.assertTrue(len(lines) >= len(expected) + 1)
        for i, each in enumerate(expected):
            self.assertEqual(lines[i], each)

    def _error(self, msg):
        # TODO: No tests intentionally trigger failures that would use this.
        self.assertTrue(False)

    def setUp(self):
        # Resolve path down to base Python in case this is run through a venv.
        self.__exe = str(Path(sys.executable).resolve())

    def testNoTool(self):
        with mock.patch("shutil.which", return_value=None):
            poptus.log_executable(self.__exe, self._log_no_tool, self._error)

    @unittest.skipIf((shutil.which("ldd") is None) and
                     (shutil.which("otool") is None), "No util available")
    def testTool(self):
        poptus.log_executable(self.__exe, self._log, self._error)
