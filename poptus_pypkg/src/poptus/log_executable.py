import os
import shutil

from pathlib import Path

from ._run_command_safe import _run_command_safe


def log_executable(exe, log, error):
    """
    Log the absolute path and name of the given executable.  If ``otool`` is
    found, additionally log the external dependency resolution of the
    executable.  Otherwise, if ``objdump`` is found, additionally log direct
    external depedencies as well as RPATH.

    .. note::
        The given executable is **not** executed by this function.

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
            f"Given exe not a file, does not exist, or is not an executable ({exe})"
        )
        error(msg)
        raise FileNotFoundError(msg)

    # If the set of tools used here changes, please check that this function's
    # unit test is updated accordingly.
    otool_path = shutil.which("otool", mode=os.F_OK | os.X_OK)
    objdump_path = shutil.which("objdump", mode=os.F_OK | os.X_OK)

    msg = ["Executable information", f"\t{exe}"]
    if otool_path is not None:
        msg.append("\t" + "-" * SEPARATOR_WIDTH)
        msg += _run_command_safe([str(otool_path), "-L", str(exe)],
                                 TIMEOUT_SEC, error)
    elif objdump_path is not None:
        msg.append("\t" + "-" * SEPARATOR_WIDTH)
        stdout = _run_command_safe([str(objdump_path), "-p", str(exe)],
                                   TIMEOUT_SEC, error)

        needed = [e.strip() for e in stdout if e.strip().startswith("NEEDED")]
        if needed:
            msg.append("\tRequired direct external dependencies")
            for each in needed:
                _, lib_name = each.split()
                msg.append(f"\t\t{lib_name.strip()}")
        else:
            msg.append("\tNo direct external dependencies found with objdump")

        rpath = [e.strip() for e in stdout if e.strip().startswith("RPATH")]
        if len(rpath) == 1:
            rpath = rpath[0].replace("RPATH", "").strip()
            msg.append("\tRPATH settings")
            for each in rpath.split(":"):
                msg.append(f"\t\t{each}")
        elif len(rpath) != 0:
            msg = "Unexpected formatting of RPATH content by objdump"
            error(msg)
            raise RuntimeError(msg)
        else:
            msg.append("\tNo RPATH information found with objdump")
    else:
        msg.append(
            "\tUnable to collect external dependency information with otool or objdump"
        )

    # Message should not terminate in a newline character
    log("\n".join(msg))
