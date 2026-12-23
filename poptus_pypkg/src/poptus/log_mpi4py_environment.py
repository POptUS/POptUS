from ._get_mpi4py_environment import get_mpi4py_environment


def log_mpi4py_environment(comm, log):
    """
    Log information related to ``mpi4py`` and its MPI backend as collected from
    the MPI process's local environment.  This does not provide a complete view
    of the ``mpi4py``/MPI environment.  Rather, it is a best-effort attempt to
    provide a basic summary that helps users quickly assess if an expensive run
    is well-configured as well as to aid in producing traceable and reproducible
    results.

    This includes logging all environment variables that start with ``OMPI_``,
    ``PMI_``, ``MPICH_``, and ``I_MPI_`` (case-sensitive).  While an environment
    variable is not included in the output if it is not set, environment
    variables set to the empty string are included.

    .. note::
        If the environment could contain sensitive information, then either
        users should not use this functionality or they should take the
        necessary steps to prevent improper logging of that information (|eg|
        pass in a logging function that does nothing or logs to a controlled
        destination).

    :param comm: MPI communicator to use to gather comm-specific information
        (|eg| comm size)
    :param log: Function derived from |poptus| logger object that accepts as its
        only argument a message to log.  Calling code should have already set
        the desired log tag and log level into the function.
    """
    mpi_env = get_mpi4py_environment(comm)
    if mpi_env is None:
        log("Unable to collect mpi4py environment information")
        return

    msg = [f"MPI communicator size = {mpi_env['Size']}"]
    msg.append(f"Using mpi4py v{mpi_env['mpi4py_version']}")

    env_rc = mpi_env["mpi4py_rc"]
    if env_rc:
        msg.append("mpi4py rc contents")
        for key in sorted(env_rc):
            msg.append(f"\t{key} = {env_rc[key]}")
    else:
        msg.append("mpi4py rc empty")

    msg.append(f"mpi4py using {mpi_env['MPIStandardVersion']} MPI standard")

    impl, impl_ver = mpi_env["MPIVendor"]
    msg.append("mpi4py vendor information")
    msg.append(f"\t{impl} {impl_ver}")

    lib_ver = mpi_env["MPILibraryVersion"]
    if lib_ver:
        msg.append("MPI implementation library information")
        for each in sorted(lib_ver):
            msg.append(f"\t{each}")
    else:
        msg.append("No MPI implementation library information found")

    env_vars = mpi_env["EnvironmentVariables"]
    if env_vars:
        msg.append("MPI-related environment variables")
        for key in sorted(env_vars):
            msg.append(f"\t{key} = {env_vars[key]}")
    else:
        msg.append("No MPI-related environment variables found")

    # Message should not terminate with a newline character
    log("\n".join(msg))
