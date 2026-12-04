import os
import unittest

from unittest import mock

from poptus import get_openmp_environment

# IMPORTANT: All tests must mock os.environ to avoid altering the user's actual
# environment
class TestGetOpenMPEnvironment(unittest.TestCase):

    def setUp(self):
        # Always test with some unrelated env vars
        self.__base = {"PATH": "/usr/bin", "HOME": "/home/user"}

        self.__OMP = {"OMP_NUM_THREADS": "4", "OMP_SCHEDULE": "dynamic"} 
        self.__KMP = {"KMP_AFFINITY": "compact", "KMP_BLOCKTIME": "0"}
        self.__GOMP = {"GOMP_CPU_AFFINITY": "0-3", "GOMP_STACKSIZE": "1024"}

    def testIndividually(self):
        for family in [self.__OMP, self.__KMP, self.__GOMP]:
            env = {**self.__base, **family}

            with mock.patch.dict(os.environ, self.__base, clear=True):
                self.assertEqual(get_openmp_environment(), {})
            with mock.patch.dict(os.environ, env, clear=True):
                self.assertEqual(get_openmp_environment(), family)

    def testAllFamilies(self):
        env = self.__base.copy()
        with mock.patch.dict(os.environ, env, clear=True):
            self.assertEqual(get_openmp_environment(), {})

        env = {**self.__base, **self.__OMP}
        with mock.patch.dict(os.environ, env, clear=True):
            self.assertEqual(get_openmp_environment(), self.__OMP)

        expected = {**self.__OMP, **self.__KMP}
        env = {**self.__base, **expected}
        with mock.patch.dict(os.environ, env, clear=True):
            self.assertEqual(get_openmp_environment(), expected)

        expected = {**self.__OMP, **self.__KMP, **self.__GOMP}
        env = {**self.__base, **expected}
        with mock.patch.dict(os.environ, env, clear=True):
            self.assertEqual(get_openmp_environment(), expected)

    def testPrefixWithUnderscoreOnly(self):
        env = {"MY_OMP_NUM_THREADS": "5",
               "OMPNUM_THREADS": "6",
               "OMP_": "2",
               "OMP_NUM_THREADS": "4",
               "XKMP_AFFINITY": "compact",
               "KMPAFFINITY": "scatter",
               "KMP_": "everywhere",
               "YOUR_GOMP_AFFINITY": "compact",
               "GOMPAFFINITY": "scatter",
               "GOMP_": "1-3"}
        with mock.patch.dict(os.environ, env, clear=True):
            self.assertEqual(get_openmp_environment(), {"OMP_NUM_THREADS": "4"})

    def testCase(self):
        env = {"oMP_NUM_THREADS": "4",
               "KmP_AFFINITY": "scatter",
               "GoMP_AFFINITY": "512",
               "OMP_stacksize": "1M",
               "KMP_affinity": "compact",
               "GOMP_stacksize": "1024"}
        expected = {"OMP_stacksize": "1M",
                    "KMP_affinity": "compact",
                    "GOMP_stacksize": "1024"}
        with mock.patch.dict(os.environ, env, clear=True):
            self.assertEqual(get_openmp_environment(), expected)

    def testEmptyEnvVars(self):
        expected = {"OMP_STACKSIZE": "",
                    "KMP_AFFINITY": "",
                    "GOMP_STACKSIZE": ""}
        env = {**self.__base, **expected}

        with mock.patch.dict(os.environ, env, clear=True):
            self.assertEqual(get_openmp_environment(), expected)

    def testReadOnly(self):
        env = {**self.__base, **self.__OMP}
        with mock.patch.dict(os.environ, env, clear=True):
            get_openmp_environment()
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
