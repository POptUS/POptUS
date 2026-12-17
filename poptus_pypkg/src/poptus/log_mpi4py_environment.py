from ._get_mpi4py_environment import get_mpi4py_environment


def log_mpi4py_environment(comm, log):
    """
    Log information related to ``mpi4py`` and its MPI backend as collected from
    the MPI process's local environment.  This is not meant to provide a
    complete view of the ``mpi4py``/MPI environment.  Rather, it is a best
    effort at providing a basic summary that can help users quickly assess if an
    expensive run is well-configured as well as to aid in producing traceable
    and reproducible results.

    This currently logs all env vars that match ``OMPI_*``, ``PMI_*``,
    ``MPICH_*``, and ``I_MPI_*``.  If a compatible env var has not been set,
    then it is not logged.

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

    msg = f"MPI communicator size = {mpi_env['Size']}\n"
    msg += f"Using mpi4py v{mpi_env['mpi4py_version']}\n"

    env_rc = mpi_env["mpi4py_rc"]
    if env_rc:
        tmp = "MPI rc contents"
        for key in sorted(env_rc):
            value = env_rc[key]
            tmp += f"\n\t{key} = {value}"
        msg += f"{tmp}\n"
    else:
        msg += "MPI rc empty\n"

    msg += f"mpi4py implementing {mpi_env['MPIStandardVersion']} MPI standard\n"

    impl, impl_ver = mpi_env["MPIVendor"]
    msg += f"mpi4py vendor information\n\t{impl} {impl_ver}\n"

    lib_ver = mpi_env["MPILibraryVersion"]
    if lib_ver:
        tmp = "MPI implementation library information"
        for each in lib_ver:
            tmp += f"\n\t{each}"
        msg += f"{tmp}\n"
    else:
        msg += "No MPI implementation library information found\n"

    # Do not add carriage return at end of message
    env_vars = mpi_env["EnvironmentVariables"]
    if env_vars:
        tmp = "MPI-related environment variables"
        for key in sorted(env_vars):
            value = env_vars[key]
            tmp += f"\n\t{key} = {value}"
        msg += tmp
    else:
        msg += "No MPI-related environment variables found"

    log(msg)
