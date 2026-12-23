import os
import sys
import unittest
import warnings

from pathlib import Path
from unittest import mock

import poptus
from poptus._get_python_environment import get_python_environment


# IMPORTANT: All tests that run the actual function but want to control
# environment variables must mock os.environ to avoid altering the user's actual
# environment
class TestGetPythonEnvironment(unittest.TestCase):

    def _abort(self, my_exception, msg):
        # For the purposes of this test case, there is no need for the message
        # to also be logged.
        raise my_exception(msg)

    def test_environment(self):
        KEYS = {
            "Python", "PythonFlags", "EnvironmentVariables",
            "Packages",
            "NumPy"
        }
        PYTHON_KEYS = {
            "sys.executable", "sys.prefix", "sys.base_prefix",
            "PythonVersion", "PythonCompiler", "PythonBuildDate"
        }
        FLAG_KEYS = {
            "bytes_warning": int,
            "context_aware_warnings": int,
            "debug": int,
            "dev_mode": bool,
            "dont_write_bytecode": int,
            "gil": int,
            "hash_randomization": int,
            "ignore_environment": int,
            "inspect": int,
            "int_max_str_digits": int,
            "interactive": int,
            "isolated": int,
            "no_site": int,
            "no_user_site": int,
            "optimize": int,
            "quiet": int,
            "safe_path": bool,
            "thread_inherit_context": int,
            "utf8_mode": int,
            "verbose": int,
            "warn_default_encoding": int
        }
        NOT_FLAGS_KEYS = {"n_fields", "n_sequence_fields", "n_unnamed_fields"}
        NUMPY_KEYS = {
            "Compilers", "Machine Information", "Build Dependencies",
            "Python Information", "SIMD Extensions"
        }

        # Get information with actual os.environ, but don't check the env vars
        py_env = get_python_environment(self._abort)

        self.assertEqual(set(py_env), KEYS)

        self.assertEqual(set(py_env["Python"]), PYTHON_KEYS)
        for value in py_env["Python"].values():
            self.assertIsInstance(value, str)
            self.assertNotEqual(value, "")

        n_checked = 0
        for key, value in py_env["PythonFlags"].items():
            if key in NOT_FLAGS_KEYS:
                self.assertIsInstance(value, int)
                continue
            elif key not in FLAG_KEYS:
                warnings.warn(f"Unknown Python flag setting - key={key}/value={value}")
                continue

            value_type = FLAG_KEYS[key]
            if value_type == int:
                self.assertTrue(poptus.is_integer(value))
            elif value_type == bool:
                self.assertIsInstance(value, bool)
            else:
                raise RuntimeError(f"Unexpected type value {value_type}")
            n_checked += 1
        self.assertTrue(n_checked > 0)

        # We expect at least these two packages
        expected = {"poptus", "numpy"}
        names_lower = set([n.lower() for n in py_env["Packages"].keys()])
        self.assertTrue(expected.issubset(names_lower))

        for value in py_env["Packages"].values():
            self.assertEqual(len(value), 4)
            for each in value:
                self.assertIsInstance(each, str)
                self.assertNotEqual(each, "")
            self.assertNotEqual(value[0].lower(), "n/a")
            location = value[1]
            if location.lower() == "n/a":
                self.assertEqual(value[2].lower(), "n/a")
                self.assertEqual(value[3].lower(), "n/a")
            elif value[2] == "no git":
                self.assertTrue(Path(location).is_dir())
                self.assertEqual(value[3].lower(), "unknown")
            elif value[2] == "not git clone":
                self.assertTrue(Path(location).is_dir())
                self.assertEqual(value[3].lower(), "unknown")
            else:
                self.assertTrue(Path(location).is_dir())
                self.assertNotEqual(value[2].lower(), "n/a")
                self.assertIn(value[3].lower(), {"clean", "dirty"})

        self.assertEqual(set(py_env["NumPy"]), NUMPY_KEYS)

        for key in {"Compilers", "Machine Information"}:
            cfg = py_env["NumPy"][key]
            self.assertTrue(len(cfg) > 0)
            for name, setup in cfg.items():
                self.assertIsInstance(name, str)
                self.assertNotEqual(name, "")
                self.assertIsInstance(setup, dict)
                self.assertTrue(len(setup) > 0)
                for key, value in setup.items():
                    self.assertIsInstance(key, str)
                    self.assertNotEqual(key, "")
                    self.assertIsInstance(value, str)
                    self.assertNotEqual(value, "")

        build = py_env["NumPy"]["Build Dependencies"]
        self.assertTrue(len(build) > 0)
        for name, setup in build.items():
            self.assertIsInstance(name, str)
            self.assertNotEqual(name, "")
            self.assertIsInstance(setup, dict)
            self.assertTrue(len(setup) > 0)
            for key, value in setup.items():
                self.assertIsInstance(key, str)
                self.assertNotEqual(key, "")
                if isinstance(value, str):
                    self.assertNotEqual(value, "")
                else:
                    self.assertIsInstance(value, bool)

        cfg = py_env["NumPy"]["Python Information"]
        self.assertTrue(len(cfg) > 0)
        for key, value in cfg.items():
            self.assertIsInstance(key, str)
            self.assertNotEqual(key, "")
            self.assertIsInstance(value, str)
            self.assertNotEqual(value, "")

        simd = py_env["NumPy"]["SIMD Extensions"]
        self.assertTrue(len(simd) > 0)
        for name, setup in simd.items():
            self.assertIsInstance(name, str)
            self.assertNotEqual(name, "")
            self.assertIsInstance(setup, list)
            self.assertTrue(len(setup) > 0)
            for each in setup:
                self.assertIsInstance(each, str)
                self.assertNotEqual(each, "")

    def test_python_env_vars(self):
        BASE = {"PATH": "/usr/bin", "HOME": "/home/user"}
        PATH_VALUE = "my_path"
        # This needs to be a valid value for the tests to run.
        HOME_VALUE = sys.base_prefix

        with mock.patch.dict(os.environ, BASE, clear=True):
            info = get_python_environment(self._abort)
        self.assertEqual(info["EnvironmentVariables"], {})

        expected = {"PYTHONPATH": ""}
        env = {**expected, **BASE}
        with mock.patch.dict(os.environ, env, clear=True):
            info = get_python_environment(self._abort)
        self.assertEqual(info["EnvironmentVariables"], expected)

        expected = {"PYTHONPATH": PATH_VALUE}
        env = {**expected, **BASE}
        with mock.patch.dict(os.environ, env, clear=True):
            info = get_python_environment(self._abort)
        self.assertEqual(info["EnvironmentVariables"], expected)

        expected = {"PYTHONHOME": HOME_VALUE}
        env = {**expected, **BASE}
        with mock.patch.dict(os.environ, env, clear=True):
            info = get_python_environment(self._abort)
        self.assertEqual(info["EnvironmentVariables"], expected)

        expected = {"PYTHONPATH": PATH_VALUE,
                    "PYTHONHOME": HOME_VALUE}
        env = {**expected, **BASE}
        with mock.patch.dict(os.environ, env, clear=True):
            info = get_python_environment(self._abort)
        self.assertEqual(info["EnvironmentVariables"], expected)

        # Case sensitive
        expected = {"PYTHONPATH": PATH_VALUE}
        bad = {"PYTHON_PATH": "bad", "PYTHONHoME": "bad"}
        env = {**BASE, **bad, **expected}
        with mock.patch.dict(os.environ, env, clear=True):
            info = get_python_environment(self._abort)
        self.assertEqual(info["EnvironmentVariables"], expected)
