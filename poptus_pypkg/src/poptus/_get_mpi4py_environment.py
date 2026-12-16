import os

try:
    import mpi4py.MPI
    is_mpi_available = True
except ModuleNotFoundError:
    is_mpi_available = False


# We need tests to be able to manually set is_mpi_available=False when mpi4py is
# indeed installed in the testing environment.  Since that variable is in the
# module's scope rather than the function's scope, we need the module's (i.e.,
# file's) name to differ from the function's name.  Hence, we break standard
# filenaming conventions by having the file's name start with a leading
# underscore despite the fact that the function is in the public interface.
def get_mpi4py_environment(mpi_comm):
    """
    This is not meant to provide a complete view of the ``mpi4py``/MPI
    environment.  Rather, it is a best effort at providing a basic summary that
    can help users quickly assess if an expensive run is well-configured (See
    :py:func:`log_mpi4py_environment`) as well as to aid in producing traceable
    and reproducible results.

    .. todo::
        * Doesn't seem like users should have to pass an error log function to
          this, but it does make sense for this function to raise errors.  Once
          there are both log_* and archiver.write_* functions, should this be
          pulled into the private interface and the error check turned into an
          assert?  Ditto for other get_* functions?

    :param mpi_comm: MPI communicator to use to gather comm-specific information
        (|eg| comm size)
    :return:  ``None`` if ``mpi4py`` is not installed.  Otherwise, a ``dict`` of
        information related to ``mpi4py`` and its MPI backend as collected from
        the MPI process's local environment.  We currently include in the result
        all env vars that match ``OMPI_*``, ``PMI_*``, ``PMIX_*``, ``MPICH_*``,
        and ``I_MPI_*``.  If a compatible env var has not been set, then it is
        not included.
    """
    ENV_VARS_PREFIX = ("OMPI_", "PMI_", "PMIX_", "MPICH_", "I_MPI_")

    if not is_mpi_available:
        return None
    if not isinstance(mpi_comm, mpi4py.MPI.Comm):
        raise TypeError("mpi_comm is not a valid mpi4py communicator")

    rc = mpi4py.rc
    lib_ver = [e for e in mpi4py.MPI.Get_library_version().split("\n") if e != ""]

    env_vars = {}
    for key, value in os.environ.items():
        for family in ENV_VARS_PREFIX:
            # Allow env vars with lowercase suffix to pass through
            if key.startswith(family) and key.replace(family, "", count=1) != "":
                env_vars[key] = value

    local_env = {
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
        "Rank": mpi_comm.Get_rank(),
        "Size": mpi_comm.Get_size()
    }

    return local_env
