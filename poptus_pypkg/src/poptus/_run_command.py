import subprocess as sbp

from ._variable_checks import is_finite_real


def _create_error_message(cmd, stdout, stderr, message):
    stdout = stdout.decode().strip() if stdout is not None else ""
    stderr = stderr.decode().strip() if stderr is not None else ""

    msg = [message]
    msg.append(f"\tsubprocess command: {cmd}")
    if stdout != "":
        msg.append("\tstdout")
        for line in stdout.splitlines():
            msg.append(f"\t\t{line}")
    if stderr != "":
        msg.append("\tstderr")
        for line in stderr.splitlines():
            msg.append(f"\t\t{line}")

    return "\n".join(msg)


def _run_command(command, check, timeout_sec, log_and_abort):
    """
    Execute the given command with ``subprocess.run`` in a way that is
    minimally safe for general use in ``poptus`` and in methods included in the
    |poptus| universe.

    .. note::
        Calling code is responsible for confirming that the command is valid and
        safe for execution by this function.  For example, calling code should
        determine if arguments and error messages could contain sensitive
        information and take the necessary steps to prevent improper logging of
        that information (|eg| pass in an error logging function that does
        nothing or logs to a controlled destination).

    :param command: ``list`` that specifies the command to be run.
    :param check: Passed to ``subprocess.run`` as its ``check`` argument.
    :param timeout_sec: A positive, finite real timeout value in seconds passed to
        ``subprocess.run`` as its ``timeout`` argument.
    :param log_and_abort: Function derived from |poptus| logger object that
        accepts as its only arguments the class of the Python exception to
        raise and an error message to log.  Calling code should have already
        set the desired log tag into the function.
    :returns: ``list`` containing the non-empty, stripped lines written to
        ``stdout`` by the command.
    """
    # Since this function is internal, prefer sanity checks that can be turned
    # off over error handling.
    assert is_finite_real(timeout_sec) and timeout_sec > 0.0

    try:
        result = sbp.run(command,
                         shell=False, check=check, capture_output=True,
                         timeout=timeout_sec)
        stdout = [] if result.stdout is None else result.stdout.decode().splitlines()
    except sbp.CalledProcessError as err:
        msg = _create_error_message(
            err.cmd, err.stdout, err.stderr,
            f"Unable to run subprocess command (Return code {err.returncode})"
        )
        log_and_abort(RuntimeError, msg)
    except sbp.TimeoutExpired as err:
        msg = _create_error_message(
            err.cmd, err.stdout, err.stderr,
            f"Subprocess command timed out ({err.timeout} seconds)"
        )
        log_and_abort(RuntimeError, msg)
    except Exception as err:
        msg = f"Unable to run subprocess command\n{err}"
        log_and_abort(RuntimeError, msg)

    return result.returncode, [line.strip() for line in stdout if line.strip() != ""]
