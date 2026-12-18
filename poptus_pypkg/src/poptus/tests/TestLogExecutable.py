"""
Automatic unittest of log_executable()
"""

import inspect
import os
import shutil
import sys
import unittest

import subprocess as sbp

from pathlib import Path
from unittest import mock

import poptus

# This is unfortunate coupling between the code and its tests.  Maintain this
# synchronized to code's implementation.  Try to use this so that a test will
# fail if this is not maintained correctly.
_KNOWN_TOOLS = {"otool", "objdump"}


class TestLogExecutable(unittest.TestCase):

    def setUp(self):
        self.__RUN_ERR = "Unable to run command with subprocess"

        # Empty directory to be used as each test case sees fit.  Create so that
        # developers can inspect its contents by commenting out its deletion in
        # tearDown.
        self.__dir = Path.cwd().joinpath("delete_me")
        if self.__dir.is_file():
            os.remove(self.__dir)
        elif self.__dir.is_dir():
            shutil.rmtree(self.__dir)
        os.mkdir(self.__dir)

        self.__exe = Path(sys.executable).resolve()
        self.assertTrue(self.__exe.is_absolute())
        self.assertFalse(self.__exe.is_symlink())
        self.assertNotEqual(shutil.which(self.__exe, mode=os.F_OK | os.X_OK), None)
        self.__exe_all = (self.__exe, str(self.__exe))

        self.__symlink_to_exe = self.__dir.joinpath("symlink_to_exe.x")
        self.__symlink_to_exe.symlink_to(self.__exe, target_is_directory=False)
        self.assertTrue(self.__symlink_to_exe.is_absolute())
        self.assertTrue(self.__symlink_to_exe.is_symlink())

        self.__exe_rel_path = self.__exe.relative_to(self.__exe.parents[1])
        self.assertFalse(self.__exe_rel_path.is_absolute())
        self.assertFalse(self.__exe_rel_path.is_symlink())

        self.__log = mock.Mock(name="log")
        self.__error = mock.Mock(name="error")

    def tearDown(self):
        shutil.rmtree(self.__dir)

    def test_bad_exe(self):
        INIT_PY = Path(inspect.getfile(poptus)).resolve()
        INSTALL_PATH = INIT_PY.parent
        NOT_A_FILE = INSTALL_PATH.joinpath("Im_not_a_real_file.duh!")
        NOT_PATHLIKE = (None, 1.1, True, [self.__exe])
        # Make each of these a str so that we can test both str & Path below
        NOT_AN_EXE = {str(INSTALL_PATH), str(NOT_A_FILE), str(INIT_PY)}
        NOT_ABS_PATH = ("", ".", Path(""), self.__exe_rel_path)

        self.assertEqual(shutil.which(INIT_PY, mode=os.F_OK | os.X_OK), None)
        self.assertFalse(NOT_A_FILE.exists())

        for bad in NOT_PATHLIKE:
            with self.subTest(f"bad={bad}"):
                expected = f"Given exe not a string or Path ({bad})"

                self.__log.reset_mock()
                self.__error.reset_mock()
                with self.assertRaises(TypeError):
                    poptus.log_executable(bad, self.__log, self.__error)
                self.__log.assert_not_called()
                self.__error.assert_called_once_with(expected)

        bad = self.__symlink_to_exe
        expected = f"Given exe is a symbolic link ({bad})"
        self.__log.reset_mock()
        self.__error.reset_mock()
        with self.assertRaises(ValueError):
            poptus.log_executable(bad, self.__log, self.__error)
        self.__log.assert_not_called()
        self.__error.assert_called_once_with(expected)

        for bad in NOT_ABS_PATH:
            with self.subTest(f"bad={bad}"):
                expected = f"Given exe is not an absolute path ({Path(bad)})"
                self.__log.reset_mock()
                self.__error.reset_mock()
                with self.assertRaises(ValueError):
                    poptus.log_executable(bad, self.__log, self.__error)
                self.__log.assert_not_called()
                self.__error.assert_called_once_with(expected)

        for bad in NOT_AN_EXE:
            expected = (
                "Given exe not a file, does not exist, or is not an executable ({})"
            )
            expected = expected.format(Path(bad))

            with self.subTest(f"bad={bad}"):
                self.assertIsInstance(bad, str)
                self.__log.reset_mock()
                self.__error.reset_mock()
                with self.assertRaises(FileNotFoundError):
                    poptus.log_executable(bad, self.__log, self.__error)
                self.__log.assert_not_called()
                self.__error.assert_called_once_with(expected)

                self.__log.reset_mock()
                self.__error.reset_mock()
                with self.assertRaises(FileNotFoundError):
                    poptus.log_executable(Path(bad), self.__log, self.__error)
                self.__log.assert_not_called()
                self.__error.assert_called_once_with(expected)

    def test_no_tool(self):
        EXPECTED = (
            "Executable information\n"
            f"\t{self.__exe}\n"
            "\tUnable to collect external dependency information with otool or objdump"
        )

        def mock_which(exe, mode):
            if exe in _KNOWN_TOOLS:
                return None
            self.assertEqual(str(exe), str(self.__exe))
            return exe

        for exe in self.__exe_all:
            self.__log.reset_mock()
            self.__error.reset_mock()
            with mock.patch("shutil.which", new=mock_which):
                poptus.log_executable(exe, self.__log, self.__error)
            self.__log.assert_called_once_with(EXPECTED)
            self.__error.assert_not_called()

    @unittest.skipIf(all([shutil.which(t) is None for t in _KNOWN_TOOLS]),
                     "No util available")
    def test_subprocess_errors(self):
        CODE = 1234
        TIMEOUT = 5.1
        STDOUT = ["I am a stdout line", "I am a second stdout line"]
        STDERR = ["I am a stderr line", "I am a second stderr line"]

        def mock_run_error(cmd, *args, **kwargs):
            raise sbp.CalledProcessError(
                CODE, cmd,
                output="\n".join(STDOUT).encode(),
                stderr="\n".join(STDERR).encode()
            )

        def mock_timeout(cmd, *args, **kwargs):
            raise sbp.TimeoutExpired(
                cmd, TIMEOUT,
                output="\n".join(STDOUT).encode(),
                stderr="\n".join(STDERR).encode()
            )

        def mock_catch_all(cmd, *args, **kwargs):
            raise TypeError("Abnormal failure")

        messages = []
        with mock.patch("subprocess.run", new=mock_run_error):
            with self.assertRaisesRegex(RuntimeError, self.__RUN_ERR):
                poptus.log_executable(self.__exe, self.__log, messages.append)
        self.__log.assert_not_called()
        self.assertEqual(len(messages), 1)
        msg = messages[0]
        self.assertIsInstance(msg, str)
        lines = [e for e in msg.split("\n")]
        self.assertEqual(len(lines), 8)
        self.assertEqual(lines[0], f"Unable to run command (Return code {CODE})")
        self.assertTrue(lines[1].startswith("\tsubprocess command:"))
        self.assertEqual(lines[2], "\tstdout")
        for i, each in enumerate(STDOUT):
            self.assertEqual(lines[3 + i], f"\t\t{each}")
        self.assertEqual(lines[5], "\tstderr")
        for i, each in enumerate(STDERR):
            self.assertEqual(lines[6 + i], f"\t\t{each}")

        messages = []
        self.__log.reset_mock()
        with mock.patch("subprocess.run", new=mock_timeout):
            with self.assertRaisesRegex(RuntimeError, self.__RUN_ERR):
                poptus.log_executable(self.__exe, self.__log, messages.append)
        self.__log.assert_not_called()
        self.assertEqual(len(messages), 1)
        msg = messages[0]
        self.assertIsInstance(msg, str)
        lines = [e for e in msg.split("\n")]
        self.assertEqual(len(lines), 8)
        self.assertEqual(lines[0], f"Command timed out ({TIMEOUT} seconds)")
        self.assertTrue(lines[1].startswith("\tsubprocess command:"))
        self.assertEqual(lines[2], "\tstdout")
        for i, each in enumerate(STDOUT):
            self.assertEqual(lines[3 + i], f"\t\t{each}")
        self.assertEqual(lines[5], "\tstderr")
        for i, each in enumerate(STDERR):
            self.assertEqual(lines[6 + i], f"\t\t{each}")

        messages = []
        self.__log.reset_mock()
        with mock.patch("subprocess.run", new=mock_catch_all):
            with self.assertRaisesRegex(RuntimeError, self.__RUN_ERR):
                poptus.log_executable(self.__exe, self.__log, messages.append)
        self.__log.assert_not_called()
        self.assertEqual(len(messages), 1)
        msg = messages[0]
        self.assertIsInstance(msg, str)
        self.assertTrue(msg.startswith("Unable to run"))

    @unittest.skipIf(all([shutil.which(t) is None for t in _KNOWN_TOOLS]),
                     "No util available")
    def test_tool(self):
        for exe in self.__exe_all:
            expected = ["Executable information", f"\t{exe}", "\t" + "-" * 80]

            messages = []
            poptus.log_executable(exe, messages.append, self.__error)
            self.__error.assert_not_called()
            self.assertEqual(len(messages), 1)
            msg = messages[0]
            self.assertIsInstance(msg, str)
            lines = [e for e in msg.split("\n")]
            self.assertTrue(len(lines) > len(expected))
            for each in lines:
                self.assertIsInstance(each, str)
                self.assertNotEqual(each, "")
            for i, each in enumerate(expected):
                self.assertEqual(lines[i], each)
