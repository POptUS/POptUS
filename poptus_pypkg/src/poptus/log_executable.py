import os
import shutil

import subprocess as sbp

from pathlib import Path


def _collect_dependency_info(cmd, flags, exe, error):
    TIMEOUT_SEC = 30

    # Messages should not terminate in a newline character
    msg = []
    try:
        result = sbp.run([cmd] + flags + [str(exe)],
                         shell=False, check=True, capture_output=True,
                         timeout=TIMEOUT_SEC)
    except sbp.CalledProcessError as err:
        code = err.returncode
        stdout = err.stdout.decode().strip()
        stderr = err.stderr.decode().strip()
        msg = [f"Unable to run command (Return code {code})"]
        msg.append(f"\tsubprocess command: {' '.join(err.cmd)}")
        if stdout != "":
            msg.append("\tstdout")
            for line in stdout.split("\n"):
                msg.append(f"\t\t{line}")
        if stderr != "":
            msg.append("\tstderr")
            for line in stderr.split("\n"):
                msg.append(f"\t\t{line}")
        error("\n".join(msg))
        raise RuntimeError(f"Unable to run {cmd} on {exe}") from err
    except Exception as err:
        msg = f"Unable to run {cmd} on {exe}"
        error(msg)
        raise RuntimeError(msg) from err

    stdout = result.stdout.decode().strip()
    for line in stdout.split("\n"):
        if line.strip() != "":
            msg.append(f"\t{line.strip()}")

    return msg


def log_executable(exe, log, error):
    """
    Log the path and name of the given executable.  If ``ldd`` or ``otool`` are
    found, additionally log the external dependency resolution of the
    executable.

    :param exe: path and name of executable whose information should be logged
    :param log: function derived from |poptus| logger object that accepts as its
        only argument a message to log.  Calling code should have already set
        the desired log tag and log level into the function.
    :param error: function derived from |poptus| logger object that accepts as its
        only argument an error message to log.  Calling code should have already
        set the desired log tag into the function.
    """
    SEPARATOR_WIDTH = 80

    exe = Path(exe)
    if not exe.is_file():
        msg = f"The executable {exe} is not a file or does not exist"
        error(msg)
        raise ValueError(msg)

    # Messages should not terminate in a newline character
    msg = [f"Executable information\n\t{exe}"]
    if shutil.which("ldd", mode=os.F_OK | os.X_OK) is not None:
        msg.append("\t" + "-" * SEPARATOR_WIDTH)
        msg += _collect_dependency_info("ldd", [], exe, error)
    elif shutil.which("otool", mode=os.F_OK | os.X_OK) is not None:
        msg.append("\t" + "-" * SEPARATOR_WIDTH)
        msg += _collect_dependency_info("otool", ["-L"], exe, error)
    else:
        msg.append(
            "\tUnable to collect external dependency information with ldd or otool"
        )
    log("\n".join(msg))
