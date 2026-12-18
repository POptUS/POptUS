import os
import shutil

from pathlib import Path

from ._run_command import _run_command

_SUCCESS = 0


def _run_git_command(path, args, check, timeout_sec):
    cwd = Path(path).resolve()
    if not cwd.is_dir():
        raise ValueError(
            f"Location of git clone does not exist or is not a directory ({cwd})"
        )

    return _run_command(['git', '-C', str(cwd)] + args, check, timeout_sec, print)


def get_git_clone_information(path):
    """
    :return: (**sha**, **state**) for the git clone that contains the directory
        **path**.  **sha** is set to 'no git' if the ``git`` command cannot be
        found or 'not git clone' if **path** is not contained in a git clone.
        In both cases, **state** is set to 'unknown'.  Otherwise,

        * **sha** is the SHA of the git commit of the clone
        * **state** is "dirty" if there are modified files in the working tree
          or staged files; "clean", otherwise.
    """
    TIMEOUT_SEC = 5.0

    if shutil.which("git", mode=os.F_OK | os.X_OK) is None:
        return "no git", "unknown"

    # Give up if it's not a git clone
    code, stdout = _run_git_command(
        path, ["rev-parse", "--is-inside-work-tree"], False, TIMEOUT_SEC
    )
    if code != _SUCCESS:
        return "not git clone", "unknown"
    assert stdout == ["true"]

    # https://stackoverflow.com/questions/949314/
    #        how-to-retrieve-the-hash-for-the-current-commit-in-git
    _, git_sha = _run_git_command(
        path, ['rev-parse', 'HEAD'], True, TIMEOUT_SEC
    )
    assert len(git_sha) == 1
    git_sha = git_sha[0]

    # https://stackoverflow.com/questions/3882838/
    #          whats-an-easy-way-to-detect-modified-files-in-a-git-workspace
    code, _ = _run_git_command(
        path, ['diff-index', '--quiet', 'HEAD'], False, TIMEOUT_SEC
    )
    state = 'clean' if code == _SUCCESS else 'dirty'

    return git_sha, state
