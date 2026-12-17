"""
Automatic unittest of log_openmp_environment()
"""

import os
import unittest

from unittest import mock

import poptus


# The underlying functionality is already tested by TestGetOpenMPEnvironment.
# Therefore, we need only confirm correct logging here.
#
# IMPORTANT: All tests must mock os.environ to avoid altering the user's actual
# environment
class TestLogOpenmpEnvironment(unittest.TestCase):

    def setUp(self):
        self.__base = {"PATH": "/usr/bin", "HOME": "/home/user"}
        self.__env_vars = {
            "OMP_NUM_THREADS": "4", "OMP_SCHEDULE": "dynamic",
            "KMP_AFFINITY": "compact", "KMP_BLOCKTIME": "0",
            "GOMP_CPU_AFFINITY": "0-3", "GOMP_STACKSIZE": "1024"}

    def _log(self, msg):
        self.assertTrue(isinstance(msg, str))
        lines = [e.strip() for e in msg.split("\n")]
        self.assertFalse("" in lines)
        self.assertEqual(len(lines), len(self.__env_vars) + 1)
        self.assertEqual(lines[0], "OpenMP-related environment variables")
        for each in lines[1:]:
            key, value = each.split("=")
            self.assertTrue(key.strip() in self.__env_vars)
            self.assertEqual(value.strip(), self.__env_vars[key.strip()])

    def _log_no_env_var(self, msg):
        self.assertTrue(isinstance(msg, str))
        lines = [e.strip() for e in msg.split("\n")]
        self.assertFalse("" in lines)
        self.assertEqual(1, len(lines))
        self.assertEqual(
            lines[0], "No OpenMP-related environment variables found"
        )

    def testNoEnvVars(self):
        with mock.patch.dict(os.environ, self.__base, clear=True):
            poptus.log_openmp_environment(self._log_no_env_var)

    def testWithEnvVars(self):
        env = {**self.__base, **self.__env_vars}
        with mock.patch.dict(os.environ, env, clear=True):
            poptus.log_openmp_environment(self._log)
