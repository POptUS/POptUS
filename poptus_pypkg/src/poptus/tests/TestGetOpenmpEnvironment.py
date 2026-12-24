import os
import unittest

from unittest import mock

from poptus._get_openmp_environment import get_openmp_environment


# IMPORTANT: All tests that run the actual function but want to control
# environment variables must mock os.environ to avoid altering the user's actual
# environment
class TestGetOpenMPEnvironment(unittest.TestCase):

    def setUp(self):
        # Always test with some unrelated env vars
        self.__base = {"PATH": "/usr/bin", "HOME": "/home/user"}

        self.__OMP = {"OMP_SCHEDULE": "dynamic", "OMP_NUM_THREADS": "4"}
        self.__KMP = {"KMP_BLOCKTIME": "0", "KMP_AFFINITY": "compact"}
        self.__GOMP = {"GOMP_STACKSIZE": "1024", "GOMP_CPU_AFFINITY": "0-3"}

    def test_combinations(self):
        with mock.patch.dict(os.environ, self.__base, clear=True):
            self.assertEqual(get_openmp_environment(), {})

        for family in [self.__OMP, self.__KMP, self.__GOMP]:
            env = {**self.__base, **family}
            with mock.patch.dict(os.environ, env, clear=True):
                self.assertEqual(get_openmp_environment(), family)

        expected = {**self.__OMP, **self.__KMP}
        env = {**self.__base, **expected}
        with mock.patch.dict(os.environ, env, clear=True):
            self.assertEqual(get_openmp_environment(), expected)

        expected = {**self.__OMP, **self.__KMP, **self.__GOMP}
        env = {**self.__base, **expected}
        with mock.patch.dict(os.environ, env, clear=True):
            self.assertEqual(get_openmp_environment(), expected)

    def test_bad_names(self):
        expected = {**self.__OMP,
                    "OMP_": "2",
                    "KMP_": "everywhere",
                    "GOMP_": "1-3",
                    "OMP_stackSize": "1M",
                    "KMP_afFinity": "compact",
                    "GOMP_stacksIze": "1024"}
        bad = {"MY_OMP_NUM_THREADS": "5",
               "OMPNUM_THREADS": "6",
               "XKMP_AFFINITY": "compact",
               "KMPAFFINITY": "scatter",
               "YOUR_GOMP_AFFINITY": "compact",
               "GOMPAFFINITY": "scatter",
               "oMP_NUM_THREADS": "4",
               "KmP_AFFINITY": "scatter",
               "GoMP_AFFINITY": "512"}
        env = {**bad, **expected}
        with mock.patch.dict(os.environ, env, clear=True):
            self.assertEqual(get_openmp_environment(), expected)

    def test_empty_env_vars(self):
        expected = {"OMP_STACKSIZE": "",
                    "KMP_AFFINITY": "",
                    "GOMP_STACKSIZE": ""}
        env = {**self.__base, **expected}

        with mock.patch.dict(os.environ, env, clear=True):
            self.assertEqual(get_openmp_environment(), expected)

    def test_read_only(self):
        value = "value"
        new_key = "OMP_NOT_ORIGINALLY_INCLUDED"
        env = {**self.__base, **self.__OMP}
        with mock.patch.dict(os.environ, env, clear=True):
            result = get_openmp_environment()
            self.assertNotIn(new_key, result)
            self.assertEqual(dict(os.environ), env)

            result[new_key] = value
            self.assertEqual(dict(os.environ), env)

        key, value = ("OMP_NUM_THREADS", 4)
        env = {**self.__base, key: str(value)}
        with mock.patch.dict(os.environ, env, clear=True):
            result = get_openmp_environment()
            self.assertEqual(result[key], str(value))

            new_value = value + 1
            os.environ[key] = str(new_value)
            self.assertNotEqual(result[key], str(new_value))

            result_new = get_openmp_environment()
            self.assertEqual(result_new[key], str(new_value))
