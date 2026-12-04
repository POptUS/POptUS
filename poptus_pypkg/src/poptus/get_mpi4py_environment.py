import os

try:
    import mpi4py
    is_mpi_available = True
except:
    is_mpi_available = False


def get_mpi4py_environment(comm):
    """
    This is not meant to provide a complete view of the mpi4py/MPI environment.
    Rather, it is a best effort at providing a basic summary that can help users
    quickly assess if an expensive run is well-configured (See
    :py:func:`log_mpi4py_environment`) as well as to aid in producing traceable
    and reproducible results (See
    :py:func:`AbstractArchiver.write_mpi4py_environment`).

    :param comm: MPI communicator to use to gather comm-specific information
        (|eg| comm size)
    :return:  ``None`` if ``mpi4py`` is not installed.  ``dict`` of information
        related to ``mpi4py`` and its MPI backend as collected from the MPI
        process's local environment.  We currently include in the result all env
        vars that match OMPI_*, PMI_*, PMIX_*, MPICH_*, and I_MPI_*.  If a
        compatible env var has not been set, then it is not included.
    """
    ENV_VARS_PREFIX = ("OMPI_", "PMI_", "PMIX_", "MPICH_", "I_MPI_")

    if not is_mpi_available:
        return None

    rc = mpi4py.rc
    lib_ver = [e for e in mpi4py.MPI.Get_library_version().split("\n") if e != ""]

    env_vars = {}
    for key, value in os.environ.items():
        for family in ENV_VARS_PREFIX:
            # Allow env vars with lowercase suffix to pass through
            if key.startswith(family) and key.lstrip(family) != "":
                env_vars[key] = value

    local_env= {
        "mpi4py_version": mpi4py.__version__,
        "mpi4py_rc": {
            name: getattr(rc, name) for name in dir(rc)
            if not name.startswith("_")
        },
        "MPIStandardVersion": mpi4py.MPI.Get_version(),
        "MPIVendor": mpi4py.MPI.get_vendor(),
        "MPILibraryVersion": lib_ver,
        "EnvironmentVariables": env_vars,
        "Processor": mpi4py.MPI.Get_processor_name(),
        "Rank": comm.Get_rank(),
        "Size": comm.Get_size()
    }

    return local_env
