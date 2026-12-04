import os
import shutil

import subprocess as sbp

from pathlib import Path

_SUCCESS = 0


def _run_git_command(path, args):
    cwd = Path(path).resolve()
    if not cwd.is_dir():
        raise ValueError(
            f"Location of git clone does not exist or is not a directory ({cwd})"
        )

    cmd = ['git', '-C', str(cwd)] + args
    try:
        result = sbp.run(cmd, shell=False, check=True, capture_output=True)
        code = result.returncode
        stdout = result.stdout.decode().strip()
        stderr = result.stderr.decode().strip()
    except sbp.CalledProcessError as error:
        code = error.returncode
        stdout = error.stdout.decode().strip()
        stderr = error.stderr.decode().strip()

    return " ".join(cmd), code, stdout, stderr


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
    if shutil.which("git", mode=os.F_OK | os.X_OK) is None:
        return "no git", "unknown"

    # Give up if it's not a git clone
    _, code, stdout, _ = _run_git_command(
        path, ["rev-parse", "--is-inside-work-tree"]
    )
    if code != _SUCCESS:
        return "not git clone", "unknown"
    assert stdout == "true"

    # https://stackoverflow.com/questions/949314/
    #        how-to-retrieve-the-hash-for-the-current-commit-in-git
    _, code, git_sha, _ = _run_git_command(path, ['rev-parse', 'HEAD'])
    assert code == _SUCCESS

    # https://stackoverflow.com/questions/3882838/
    #          whats-an-easy-way-to-detect-modified-files-in-a-git-workspace
    _, code, _, _ = _run_git_command(path, ['diff-index', '--quiet', 'HEAD'])
    state = 'clean' if code == _SUCCESS else 'dirty'

    return git_sha, state
