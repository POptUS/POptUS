import subprocess as sbp

from ._variable_checks import is_finite_real


def _create_error_message(cmd, stdout, stderr, message):
    stdout = stdout.decode().strip() if stdout is not None else ""
    stderr = stderr.decode().strip() if stderr is not None else ""

    msg = [message]
    msg.append(f"\tsubprocess command: {cmd}")
    if stdout != "":
        msg.append("\tstdout")
        for line in stdout.split("\n"):
            msg.append(f"\t\t{line}")
    if stderr != "":
        msg.append("\tstderr")
        for line in stderr.split("\n"):
            msg.append(f"\t\t{line}")

    return "\n".join(msg)


def _run_command(command, check, timeout_sec, error):
    """
    Execute the given command with ``subprocess.run`` in a way that is
    minimally safe for general use in ``poptus`` and in methods included in the
    |poptus| universe.

    Calling code is responsible for confirming that command is valid and safe
    for execution by this function.

    .. note:
        Calling code should determine if arguments and error messages could
        contain sensitive information and take the necessary steps to prevent
        improper logging of that information (e.g., pass in an error logging
        function that does nothing or logs to a controlled destination).

    :param command: ``list`` that specifies the command to be run.
    :param check: ``subprocess.run`` will raise an error if the command's exit
        code was nonzero and this is ``True``
    :param timeout_sec: If the command execution runs longer than this number of
        seconds, an error is raised.  The argument must be a positive number.
    :param error: function derived from |poptus| logger object that accepts as its
        only argument an error message to log.  Calling code should have already
        set the desired log tag into the function.
    :returns: ``list`` containing the non-empty, stripped lines written to
        ``stdout`` by the command.
    """
    # Since this function is internal, prefer sanity checks that can be turned
    # off over error handling.
    assert isinstance(command, list)
    assert command
    assert is_finite_real(timeout_sec) and timeout_sec > 0.0
    assert callable(error)

    try:
        result = sbp.run(command,
                         shell=False, check=check, capture_output=True,
                         timeout=timeout_sec)
        stdout = [] if result.stdout is None else result.stdout.decode().split("\n")
    except sbp.CalledProcessError as err:
        error(
            _create_error_message(
                err.cmd, err.stdout, err.stderr,
                f"Unable to run command (Return code {err.returncode})"
            )
        )
        raise RuntimeError("Unable to run command with subprocess") from err
    except sbp.TimeoutExpired as err:
        error(
            _create_error_message(
                err.cmd, err.stdout, err.stderr,
                f"Command timed out ({err.timeout} seconds)"
            )
        )
        raise RuntimeError("Unable to run command with subprocess") from err
    except Exception as err:
        msg = "Unable to run command with subprocess"
        error(msg)
        raise RuntimeError(msg) from err

    return result.returncode, [line.strip() for line in stdout if line.strip() != ""]
