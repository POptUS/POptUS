import os
import shutil
import tempfile
import unittest

import subprocess as sbp

from pathlib import Path
from unittest import mock

import poptus


@unittest.skipIf(shutil.which("git") is None, "git is not installed")
class TestGetGitCloneInformation(unittest.TestCase):

    def _git(self, cwd, args):
        # Wrap git calls so that we don't test through a user's git
        # configuration.
        result = sbp.run(
            ["git",
             "-c", "user.name=Test", "-c", "user.email=test@example.com",
             "-c", "commit.gpgsign=false",
             "-C", str(cwd)] + args,
            check=True, capture_output=True,
        )
        return result.stdout.decode().strip()

    def setUp(self):
        self.__repo = Path.cwd().joinpath("delete_me")
        if self.__repo.is_dir():
            shutil.rmtree(self.__repo)
        elif self.__repo.is_file():
            os.remove(self.__repo)
        os.mkdir(self.__repo)

        self._git(self.__repo, ["init"])
        self.__tracked = self.__repo.joinpath("tracked.txt")
        self.__tracked.write_text("hello\n")
        self._git(self.__repo, ["add", self.__tracked])
        self._git(self.__repo, ["commit", "-m", "initial"])

        # Confirm correct setup of repo
        self.__head, state = poptus.get_git_clone_information(self.__repo)
        self.assertEqual(self.__head, self._git(self.__repo, ["rev-parse", "HEAD"]))
        self.assertEqual(state, "clean")

        sha_str, state_str = poptus.get_git_clone_information(str(self.__repo))
        self.assertEqual(sha_str, self.__head)
        self.assertEqual(state_str, state)

    def tearDown(self):
        if self.__repo.exists():
            shutil.rmtree(self.__repo)

    def testErrors(self):
        pattern = "Location of git clone does not exist or is not a directory*"
        bad = Path(__file__)
        self.assertTrue(bad.exists())
        self.assertFalse(bad.is_dir())
        with self.assertRaisesRegex(ValueError, pattern):
            poptus.get_git_clone_information(bad)
        with self.assertRaisesRegex(ValueError, pattern):
            poptus.get_git_clone_information(str(bad))

        bad = self.__repo.joinpath("does_not_exist")
        self.assertFalse(bad.exists())
        with self.assertRaisesRegex(ValueError, pattern):
            poptus.get_git_clone_information(bad)
        with self.assertRaisesRegex(ValueError, pattern):
            poptus.get_git_clone_information(str(bad))

    def testNoGit(self):
        with mock.patch("shutil.which", return_value=None) as which:
            sha, state = poptus.get_git_clone_information(self.__repo)
        self.assertEqual(sha, "no git")
        self.assertEqual(state, "unknown")

    def testNotInClone(self):
        # We assume that this module will always put this folder some place that
        # is not in a git clone.  While the documentation does not guarantee
        # this, it seems reasonable.  If we're wrong, we'll get an error that
        # should hopefully be easily to study.
        with tempfile.TemporaryDirectory() as tmp_dir:
            self.assertTrue(Path(tmp_dir).is_dir())
            sha, state = poptus.get_git_clone_information(tmp_dir)
        self.assertEqual(sha, "not git clone")
        self.assertEqual(state, "unknown")

    def testWorksFromSubdirectory(self):
        sub = self.__repo.joinpath("a", "b")
        sub.mkdir(parents=True)
        self.assertEqual(poptus.get_git_clone_information(sub), (self.__head, "clean"))

    def testModifyTrackedFile(self):
        self.__tracked.write_text("changed\n")
        self.assertEqual(
            poptus.get_git_clone_information(self.__repo), (self.__head, "dirty")
        )

        self._git(self.__repo, ["add", self.__tracked])
        self.assertEqual(
            poptus.get_git_clone_information(self.__repo), (self.__head, "dirty")
        )

        self._git(self.__repo, ["commit", "-am", "modified"])
        new_head = self._git(self.__repo, ["rev-parse", "HEAD"])
        self.assertNotEqual(new_head, self.__head)
        sha, state = poptus.get_git_clone_information(self.__repo)
        self.assertEqual(sha, new_head)
        self.assertEqual(state, "clean")

    def testCheckNewFile(self):
        # An untracked file does not mean dirty
        new_file = self.__repo.joinpath("new.txt")
        new_file.write_text("new\n")
        self.assertEqual(
            poptus.get_git_clone_information(self.__repo), (self.__head, "clean")
        )

        # But if we stage it...
        self._git(self.__repo, ["add", "new.txt"])
        self.assertEqual(
            poptus.get_git_clone_information(self.__repo), (self.__head, "dirty")
        )

        # Commit changes everything.
        self._git(self.__repo, ["commit", "-am", "new file"])
        new_head = self._git(self.__repo, ["rev-parse", "HEAD"])
        self.assertNotEqual(new_head, self.__head)
        sha, state = poptus.get_git_clone_information(self.__repo)
        self.assertEqual(sha, new_head)
        self.assertEqual(state, "clean")
