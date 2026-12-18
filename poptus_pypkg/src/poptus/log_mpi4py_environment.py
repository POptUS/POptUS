from ._get_mpi4py_environment import get_mpi4py_environment


def log_mpi4py_environment(comm, log):
    """
    Log information related to ``mpi4py`` and its MPI backend as collected from
    the MPI process's local environment.  This is not meant to provide a
    complete view of the ``mpi4py``/MPI environment.  Rather, it is a best
    effort to provide a basic summary that can help users quickly assess if an
    expensive run is well-configured as well as to aid in producing traceable
    and reproducible results.

    This currently logs all environment variables that match ``OMPI_*``,
    ``PMI_*``, ``MPICH_*``, and ``I_MPI_*``.  If a compatible environment
    variable has not been set, then it is not logged.

    .. note::
        Do not use this functionality if it could contain sensitive
        information.

    :param comm: MPI communicator to use to gather comm-specific information
        (|eg| comm size)
    :param log: function derived from |poptus| logger object that accepts as its
        only argument a message to log.  Calling code should have already set
        the desired log tag and log level into the function.
    """
    mpi_env = get_mpi4py_environment(comm)
    if mpi_env is None:
        log("Unable to collect MPI environment information")
        return

    msg = [f"MPI communicator size = {mpi_env['Size']}"]
    msg.append(f"Using mpi4py v{mpi_env['mpi4py_version']}")

    env_rc = mpi_env["mpi4py_rc"]
    if env_rc:
        msg.append("mpi4py rc contents")
        for key in sorted(env_rc):
            value = env_rc[key]
            msg.append(f"\t{key} = {value}")
    else:
        msg.append("mpi4py rc empty")

    msg.append(f"mpi4py using {mpi_env['MPIStandardVersion']} MPI standard")

    impl, impl_ver = mpi_env["MPIVendor"]
    msg.append(f"mpi4py vendor information\n\t{impl} {impl_ver}")

    lib_ver = mpi_env["MPILibraryVersion"]
    if lib_ver:
        msg.append("MPI implementation library information")
        for each in lib_ver:
            msg.append(f"\t{each}")
    else:
        msg.append("No MPI implementation library information found")

    env_vars = mpi_env["EnvironmentVariables"]
    if env_vars:
        msg.append("MPI-related environment variables")
        for key in sorted(env_vars):
            value = env_vars[key]
            msg.append(f"\t{key} = {value}")
    else:
        msg.append("No MPI-related environment variables found")

    # Do not explicitly add a trailing newline to message
    log("\n".join(msg))
