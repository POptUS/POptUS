import collections
import os
import shutil

from pathlib import Path

from ._run_command import _run_command


def log_executable(exe, log, log_and_abort):
    """
    Log the absolute path and name of the given executable.  If ``otool`` is
    found, additionally log the external dependency information for the
    executable.  Otherwise, if ``objdump`` is found, additionally log direct
    external dependencies as well as RPATH and RUNPATH.  If RPATH or RUNPATH
    are not logged, then either they were not reported or are empty.

    .. note::
        The given executable is **not** executed by this function.

    :param exe: Absolute path to an executable whose information should be
        logged.  Symbolic links to an executable are not accepted.
    :param log: Function derived from |poptus| logger object that accepts as its
        only argument a message to log.  Calling code should have already set
        the desired log tag and log level into the function.
    :param log_and_abort: Function derived from |poptus| logger object that
        accepts as its only arguments the class of the Python exception to
        raise and an error message to log.  Calling code should have already
        set the desired log tag into the function.
    """
    TIMEOUT_SEC = 15.0
    SEPARATOR_WIDTH = 80
    OBJDUMP_TAGS = {"NEEDED", "RPATH", "RUNPATH"}

    if not isinstance(exe, (str, Path)):
        msg = f"Given exe not a string or Path ({exe})"
        log_and_abort(TypeError, msg)
    exe = Path(exe)
    if not exe.is_absolute():
        msg = f"Given exe is not an absolute path ({exe})"
        log_and_abort(ValueError, msg)
    elif exe.is_symlink():
        msg = f"Given exe is a symbolic link ({exe})"
        log_and_abort(ValueError, msg)

    if shutil.which(str(exe), mode=os.F_OK | os.X_OK) is None:
        msg = (
            f"Given exe not a file, does not exist, or is not an executable ({exe})"
        )
        log_and_abort(FileNotFoundError, msg)

    # If the set of tools used here changes, please check that this function's
    # unit test is updated accordingly.
    otool_path = shutil.which("otool", mode=os.F_OK | os.X_OK)
    objdump_path = shutil.which("objdump", mode=os.F_OK | os.X_OK)

    msg = ["Executable information", f"\t{exe}"]
    if otool_path is not None:
        msg.append("\t" + "-" * SEPARATOR_WIDTH)
        _, stdout = _run_command(
            [str(otool_path), "-L", str(exe)], True, TIMEOUT_SEC, log_and_abort
        )
        msg += stdout
    elif objdump_path is not None:
        msg.append("\t" + "-" * SEPARATOR_WIDTH)
        _, stdout = _run_command(
            [str(objdump_path), "-p", str(exe)], True, TIMEOUT_SEC, log_and_abort
        )

        parsed = collections.defaultdict(list)
        for line in stdout:
            fields = line.split(None, 1)
            if (len(fields) == 2) and (fields[0] in OBJDUMP_TAGS):
                parsed[fields[0]].append(fields[1].strip())

        if "NEEDED" in parsed:
            msg.append("\tRequired direct external dependencies")
            for lib_name in sorted(parsed["NEEDED"]):
                msg.append(f"\t\t{lib_name}")
        else:
            msg.append("\tNo direct external dependencies found with objdump")

        for key in sorted(OBJDUMP_TAGS.difference({"NEEDED"})):
            if key in parsed:
                value = parsed[key]
                if len(value) != 1:
                    msg = f"Unexpected formatting of {key} content by objdump"
                    log_and_abort(RuntimeError, msg)
                msg.append(f"\t{key} settings")
                for each in value[0].split(":"):
                    msg.append(f"\t\t{each}")
            else:
                msg.append(f"\tNo {key} information found with objdump")
    else:
        msg.append(
            "\tUnable to collect external dependency information with otool or objdump"
        )

    # Message should not terminate in a newline character
    log("\n".join(msg))
