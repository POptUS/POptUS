import os
import shutil

import subprocess as sbp

from pathlib import Path


def _collect_dependence_info(cmd, flags, exe, error):
    # Assume that we need to start with a \n and end with a bare line with no \n
    msg = ""
    try:
        result = sbp.run([cmd] + flags + [str(exe)],
                         shell=False, check=True, capture_output=True)
        assert result.returncode == 0
        assert result.stderr.decode().strip() == ""
        stdout = result.stdout.decode().strip()
        for line in stdout.split("\n"):
            if line.strip() != "":
                msg += f"\n\t{line.strip()}"
    except sbp.CalledProcessError as err:
        code = err.returncode
        stdout = err.stdout.decode().strip()
        stderr = err.stderr.decode().strip()
        msg = f"Unable to run command (Return code {code})\n"
        msg += f"\tsubprocess command: {' '.join(err.cmd)}"
        if stdout != "":
            msg += f"\n\tstdout"
            for line in stdout.split("\n"):
                msg += f"\n\t\t{line}"
        if stderr != "":
            msg += f"\n\tstderr"
            for line in stderr.split("\n"):
                msg += f"\n\t\t{line}"
        error(msg)
        raise RuntimeError(f"Unable to run {cmd} on {exe}") from err
    except Exception as err:
        msg = f"Unable to run {cmd} on {exe}"
        error(msg)
        raise RuntimeError(msg) from err

    return msg


def log_executable(exe, log, error):
    """
    Log the path and name of the given executable.  If ``ldd`` or ``otool`` are
    found, additionally log the external dependence resolution of the
    executable.

    :param exe: path and name of executable whose information should be logged
    :param log: function derived form |poptus| logger object that accpets as its
        only argument a message to log.  Calling code should have already set
        the desired log tag and log level into the function.
    :param error: function derived for |poptus| logger object that accepts as its
        only argument an error message to log.  Calling code should have already
        set the desired log tag into the function.
    """
    exe = Path(exe).resolve()

    msg = f"Executable information\n\t{exe}\n"
    if shutil.which("ldd", mode=os.F_OK | os.X_OK) is not None:
        msg += "\t" + "-" * 80
        msg += _collect_dependence_info("ldd", [], exe, error)
    elif shutil.which("otool", mode=os.F_OK | os.X_OK) is not None:
        msg += "\t" + "-" * 80
        msg += _collect_dependence_info("otool", ["-L"], exe, error)
    else:
        msg += "\tUnable to collect external dependence information with ldd or otool"
    log(msg)
