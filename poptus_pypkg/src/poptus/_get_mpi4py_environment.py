try:
    # We need tests to be able to manually set MPI4PY_AVAILABLE=False when
    # mpi4py is indeed installed in the testing environment.  Therefore, we
    # import at the module level despite the difficulties discussed in the
    # function's note.
    import mpi4py.MPI
    MPI4PY_AVAILABLE = True
except ImportError:
    MPI4PY_AVAILABLE = False
import os


def get_mpi4py_environment(mpi_comm, log_and_abort):
    """
    This does not provide a complete view of the ``mpi4py``/MPI environment.
    Rather, it is a best-effort attempt to provide a basic summary to help users
    quickly assess whether an expensive run is well-configured (see
    :py:func:`poptus.log_mpi4py_environment`) as well as to aid in producing
    traceable and reproducible results.

    .. note::
        This function should always be in the package's private interface and
        should never be imported by the package when the package is imported.
        Similarly, ``poptus`` code that imports this function should avoid
        importing it at the module level to prevent the potentially unnecessary
        loading of mpi4py and initialization of MPI when this package is
        imported.  This accounts for users that have mpi4py installed in their
        environment but do not intend on using it with this package.

    :param mpi_comm: MPI communicator to use to gather communicator-specific
        information (|eg| communicator size)
    :param log_and_abort: Function derived from |poptus| logger object that
        accepts as its only arguments the class of the Python exception to
        raise and an error message to log.  Calling code should have already
        set the desired log tag into the function.
    :return:  ``None`` if ``mpi4py`` cannot be imported.  Otherwise, a ``dict``
        of information related to ``mpi4py`` and its MPI backend as collected
        from the MPI process's local environment.  This includes collecting all
        environment variables that start with ``OMPI_``, ``PMI_``, ``MPICH_``,
        and ``I_MPI_`` (case-sensitive).  While an environment variable is not
        included in the output if it is not set, environment variables set to
        the empty string are included.
    """
    PREFIXES = ("OMPI_", "PMI_", "MPICH_", "I_MPI_")

    if not MPI4PY_AVAILABLE:
        return None
    if not isinstance(mpi_comm, mpi4py.MPI.Comm):
        log_and_abort(TypeError, "mpi_comm is not a valid mpi4py communicator")
    elif mpi_comm == mpi4py.MPI.COMM_NULL:
        log_and_abort(ValueError, "mpi_comm is a null communicator")

    rc = mpi4py.rc
    lib_ver = [e for e in mpi4py.MPI.Get_library_version().splitlines() if e != ""]

    # Include non-standard variables such as OMPI_ and OMPI_n_ProCs so that
    # users might identify poorly set environment variables.
    env_vars = {key: value for key, value in os.environ.items()
                if key.startswith(PREFIXES)}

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
