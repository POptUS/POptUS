import subprocess as sbp


def _run_command_safe(command, timeout_sec, error):
    """
    Execute the given command with ``subprocess.run`` in a way that is
    (hopefully) safe for general use in ``poptus`` and in methods included in
    the |poptus| universe.

    :param command: ``list`` that specifies the command to be run.
    :param timeout_sec: If the command execution runs for longer than this
        number of seconds, an error is raised.
    :param error: function derived from |poptus| logger object that accepts as its
        only argument an error message to log.  Calling code should have already
        set the desired log tag into the function.
    :returns: Iterable containing the non-empty lines written to ``stdout`` by the
        command.
    """
    # Error messages should not terminate in a newline character
    msg = []
    try:
        result = sbp.run(command,
                         shell=False, check=True, capture_output=True,
                         timeout=timeout_sec)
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
        raise RuntimeError("Unable to run command with subprocess") from err
    except sbp.TimeoutExpired as err:
        stdout = err.stdout.decode().strip()
        stderr = err.stderr.decode().strip()
        msg = [f"Command timed out ({err.timeout} seconds)"]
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
        raise RuntimeError("Unable to run command with subprocess") from err
    except Exception as err:
        msg = "Unable to run command with subprocess"
        error(msg)
        raise RuntimeError(msg) from err

    stdout = result.stdout.decode().strip()
    for line in stdout.split("\n"):
        if line.strip() != "":
            msg.append(f"\t{line.strip()}")

    return msg
