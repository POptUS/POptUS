import shutil
import tempfile
import unittest

from pathlib import Path
from unittest import mock

import poptus


@unittest.skipIf(shutil.which("git") is None, "git is not installed")
class TestGetGitCloneInformation(unittest.TestCase):

    def _abort(self, my_exception, msg):
        # For the purposes of this test case, there is no need for the message
        # to also be logged.
        raise my_exception(msg)

    def _git(self, cwd, args, timeout_sec):
        # Wrap git calls so that we don't test through a user's git
        # configuration.
        cmd = ["git",
               "-c", "user.name=Test", "-c", "user.email=test@example.com",
               "-c", "commit.gpgsign=false",
               "-C", str(cwd)] + args
        _, stdout = poptus._run_command._run_command(cmd, False, timeout_sec,
                                                     self._abort)
        return "\n".join(stdout)

    def setUp(self):
        self.__repo = Path(tempfile.mkdtemp(dir=Path.cwd(), prefix="delete_me_"))
        self.addCleanup(shutil.rmtree, self.__repo)

        self._git(self.__repo, ["init"], 30.0)
        self.__tracked = self.__repo.joinpath("tracked.txt")
        self.__tracked.write_text("hello\n")
        self._git(self.__repo, ["add", self.__tracked], 10.0)
        self._git(self.__repo, ["commit", "-m", "initial"], 10.0)

        # Confirm correct setup of repo
        self.__head, state = poptus.get_git_clone_information(self.__repo, self._abort)
        self.assertEqual(self.__head,
                         self._git(self.__repo, ["rev-parse", "HEAD"], 10.0))
        self.assertEqual(state, "clean")

        sha_str, state_str = poptus.get_git_clone_information(str(self.__repo),
                                                              self._abort)
        self.assertEqual(sha_str, self.__head)
        self.assertEqual(state_str, state)

    def test_errors(self):
        msg = "Location of git clone does not exist or is not a directory"
        bad = Path(__file__)
        self.assertTrue(bad.exists())
        self.assertFalse(bad.is_dir())
        with self.assertRaises(ValueError) as context:
            poptus.get_git_clone_information(bad, self._abort)
        self.assertTrue(str(context.exception).startswith(msg))
        with self.assertRaises(ValueError) as context:
            poptus.get_git_clone_information(str(bad), self._abort)
        self.assertTrue(str(context.exception).startswith(msg))

        bad = self.__repo.joinpath("does_not_exist")
        self.assertFalse(bad.exists())
        with self.assertRaises(ValueError) as context:
            poptus.get_git_clone_information(bad, self._abort)
        self.assertTrue(str(context.exception).startswith(msg))
        with self.assertRaises(ValueError) as context:
            poptus.get_git_clone_information(str(bad), self._abort)
        self.assertTrue(str(context.exception).startswith(msg))

    def test_no_git(self):
        with mock.patch("shutil.which", return_value=None):
            sha, state = poptus.get_git_clone_information(self.__repo, self._abort)
        self.assertEqual(sha, "no git")
        self.assertEqual(state, "unknown")

    def test_not_in_clone(self):
        # We assume that this module will always put this folder some place
        # that is not in a git clone.  While the documentation does not
        # guarantee this, it seems reasonable.  If we're wrong, we'll get an
        # error that should hopefully be easy to study.
        with tempfile.TemporaryDirectory() as tmp_dir:
            self.assertTrue(Path(tmp_dir).is_dir())
            sha, state = poptus.get_git_clone_information(tmp_dir, self._abort)
        self.assertEqual(sha, "not git clone")
        self.assertEqual(state, "unknown")

    def test_works_from_subdirectory(self):
        sub = self.__repo.joinpath("a", "b")
        sub.mkdir(parents=True)
        self.assertEqual(poptus.get_git_clone_information(sub, self._abort),
                         (self.__head, "clean"))

    def test_modify_tracked_file(self):
        self.__tracked.write_text("changed\n")
        self.assertEqual(poptus.get_git_clone_information(self.__repo, self._abort),
                         (self.__head, "dirty"))

        self._git(self.__repo, ["add", self.__tracked], 10.0)
        self.assertEqual(
            poptus.get_git_clone_information(self.__repo, self._abort),
            (self.__head, "dirty")
        )

        self._git(self.__repo, ["commit", "-am", "modified"], 10.0)
        new_head = self._git(self.__repo, ["rev-parse", "HEAD"], 10.0)
        self.assertNotEqual(new_head, self.__head)
        sha, state = poptus.get_git_clone_information(self.__repo, self._abort)
        self.assertEqual(sha, new_head)
        self.assertEqual(state, "clean")

    def test_check_new_file(self):
        # An untracked file does not mean dirty
        new_file = self.__repo.joinpath("new.txt")
        new_file.write_text("new\n")
        self.assertEqual(
            poptus.get_git_clone_information(self.__repo, self._abort),
            (self.__head, "clean")
        )

        # But if we stage it...
        self._git(self.__repo, ["add", "new.txt"], 10.0)
        self.assertEqual(
            poptus.get_git_clone_information(self.__repo, self._abort),
            (self.__head, "dirty")
        )

        # Commit changes everything.
        self._git(self.__repo, ["commit", "-am", "new file"], 10.0)
        new_head = self._git(self.__repo, ["rev-parse", "HEAD"], 10.0)
        self.assertNotEqual(new_head, self.__head)
        sha, state = poptus.get_git_clone_information(self.__repo, self._abort)
        self.assertEqual(sha, new_head)
        self.assertEqual(state, "clean")
