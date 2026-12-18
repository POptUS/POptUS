import os
import shutil

from pathlib import Path

from ._run_command_safe import _run_command_safe


def log_executable(exe, log, error):
    """
    Log the absolute path and name of the given executable.  If ``otool`` is
    found, additionally log the external dependency resolution of the
    executable.

    .. note::
        The given executable is **not** executed by this function.

    .. todo::
        Determine how to securely obtain external dependency information on
        Linux.  Apparently ldd might execute the executable to obtain its
        information.  This package how no knowledge of how it will be used or in
        what situations, so cannot determine if that risk is acceptable.

    :param exe: Absolute path and name of executable whose information should be
        logged.  Symbolic links are not accepted.
    :param log: function derived from |poptus| logger object that accepts as its
        only argument a message to log.  Calling code should have already set
        the desired log tag and log level into the function.
    :param error: function derived from |poptus| logger object that accepts as its
        only argument an error message to log.  Calling code should have already
        set the desired log tag into the function.
    """
    TIMEOUT_SEC = 5
    SEPARATOR_WIDTH = 80

    if not isinstance(exe, (str, Path)):
        msg = f"Given exe not a string or Path ({exe})"
        error(msg)
        raise TypeError(msg)
    exe = Path(exe)
    if not exe.is_absolute():
        msg = f"Given exe is not an absolute path ({exe})"
        error(msg)
        raise ValueError(msg)
    elif exe.is_symlink():
        msg = f"Given exe is a symbolic link ({exe})"
        error(msg)
        raise ValueError(msg)

    if shutil.which(str(exe), mode=os.F_OK | os.X_OK) is None:
        msg = (
            f"Given exe not a file, does not exist, or cannot be executed ({exe})"
        )
        error(msg)
        raise FileNotFoundError(msg)

    # If the set of tools used here changes, please check that its unit test is updated
    # accordingly.
    otool_path = shutil.which("otool", mode=os.F_OK | os.X_OK)

    # Messages should not terminate in a newline character
    msg = [f"Executable information\n\t{exe}"]
    if otool_path is not None:
        msg.append("\t" + "-" * SEPARATOR_WIDTH)
        msg += _run_command_safe([str(otool_path), "-L", str(exe)], TIMEOUT_SEC, error)
    else:
        msg.append(
            "\tUnable to collect external dependency information with otool"
        )
    log("\n".join(msg))
