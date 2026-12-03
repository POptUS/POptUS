from .get_mpi4py_environment import get_mpi4py_environment


def log_mpi4py_environment(comm, log):
    """
    This logs only a high-level summary.  Potentially voluminous information
    such as rank-specific information are not logged.
    """
    mpi_env = get_mpi4py_environment(comm)
    if mpi_env is None:
        log("Unable to collect MPI environment information")
        return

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

    log(f"MPI communicator size = {mpi_env['Size']}")
