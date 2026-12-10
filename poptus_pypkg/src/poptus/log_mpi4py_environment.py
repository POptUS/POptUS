from ._get_mpi4py_environment import get_mpi4py_environment


def log_mpi4py_environment(comm, log):
    """
    Log information related to ``mpi4py`` and its MPI backend as collected from
    the MPI process's local environment.  This is not meant to provide a
    complete view of the mpi4py/MPI environment.  Rather, it is a best effort at
    providing a basic summary that can help users quickly assess if an expensive
    run is well-configured as well as to aid in producing traceable and
    reproducible results.

    This currently logs all env vars that match OMPI_*, PMI_*, PMIX_*, MPICH_*,
    and I_MPI_*.  If a compatible env var has not been set, then it is not
    logged.

    This same information can be logged with
    :py:func:`AbstractArchiver.write_mpi4py_environment`.

    :param comm: MPI communicator to use to gather comm-specific information
        (|eg| comm size)
    :param log: function derived form |poptus| logger object that accepts as its
        only argument a message to log.  Calling code should have already set
        the desired log tag and log level into the function.
    """
    mpi_env = get_mpi4py_environment(comm)
    if mpi_env is None:
        log("Unable to collect MPI environment information")
        return

    log(f"MPI communicator size = {mpi_env['Size']}")
    log(f"Using mpi4py v{mpi_env['mpi4py_version']}")

    env_rc = mpi_env["mpi4py_rc"]
    if env_rc:
        msg = "MPI rc contents"
        for key, value in env_rc.items():
            msg += f"\n\t{key} = {value}"
        log(msg)
    else:
        log("MPI rc empty")

    log(f"mpi4py implementing {mpi_env['MPIStandardVersion']} MPI standard")

    impl, impl_ver = mpi_env["MPIVendor"]
    log(f"mpi4py vendor information\n\t{impl} {impl_ver}")

    lib_ver = mpi_env["MPILibraryVersion"]
    if lib_ver:
        msg = "MPI implementation library information"
        for each in lib_ver:
            msg += f"\n\t{each}"
        log(msg)
    else:
        log("No MPI implementation library information found")

    env_vars = mpi_env["EnvironmentVariables"]
    if env_vars:
        msg = "MPI-related environment variables"
        for key, value in env_vars.items():
            msg += f"\n\t{key} = {value}"
        log(msg)
    else:
        log("No MPI-related environment variables found")
