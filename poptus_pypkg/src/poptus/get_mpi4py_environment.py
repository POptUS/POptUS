import os

try:
    import mpi4py
    is_mpi_available = True
except:
    is_mpi_available = False


def get_mpi4py_environment(comm):
    """
    """
    ENV_VARS_PREFIX = ("OMPI_", "PMI_", "PMIX_", "MPICH_", "I_MPI_")

    if not is_mpi_available:
        return None

    rank = comm.Get_rank()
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
        "Rank": rank,
        "Size": comm.Get_size()
    }

    if rank == 0:
        return local_env
    return None
