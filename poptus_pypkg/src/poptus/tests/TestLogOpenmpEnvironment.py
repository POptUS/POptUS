"""
Automatic unit tests of log_openmp_environment()
"""

import os
import unittest

from unittest import mock

import poptus


# The underlying functionality is already tested by TestGetOpenmpEnvironment.
# Therefore, we need only confirm correct logging here.
#
# IMPORTANT: All tests that run the actual function but want to control
# environment variables must mock os.environ to avoid altering the user's actual
# environment
class TestLogOpenmpEnvironment(unittest.TestCase):

    def setUp(self):
        # dictionary values should not be in alphabetic order
        self.__base = {"PATH": "/usr/bin", "HOME": "/home/user"}
        self.__env_vars = {
            "OMP_SCHEDULE": "dynamic", "OMP_NUM_THREADS": "4",
            "KMP_AFFINITY": "compact", "KMP_BLOCKTIME": "0",
            "GOMP_STACKSIZE": "1024", "GOMP_CPU_AFFINITY": "0-3"}

    def test_no_env_vars(self):
        EXPECTED = "No OpenMP-related environment variables found"

        log = mock.Mock()
        with mock.patch.dict(os.environ, self.__base, clear=True):
            poptus.log_openmp_environment(log)
        log.assert_called_once_with(EXPECTED)

    def test_with_env_vars(self):
        EXPECTED = (
            "OpenMP-related environment variables\n"
            "\tGOMP_CPU_AFFINITY = 0-3\n"
            "\tGOMP_STACKSIZE = 1024\n"
            "\tKMP_AFFINITY = compact\n"
            "\tKMP_BLOCKTIME = 0\n"
            "\tOMP_NUM_THREADS = 4\n"
            "\tOMP_SCHEDULE = dynamic"
        )

        log = mock.Mock()
        env = {**self.__base, **self.__env_vars}
        with mock.patch.dict(os.environ, env, clear=True):
            poptus.log_openmp_environment(log)
        log.assert_called_once_with(EXPECTED)
