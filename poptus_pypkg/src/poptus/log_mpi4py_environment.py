def log_mpi4py_environment(comm, log, log_and_abort):
    """
    Log information related to ``mpi4py`` and its MPI backend as collected from
    the MPI process's local environment.  This does not provide a complete view
    of the ``mpi4py``/MPI environment.  Rather, it is a best-effort attempt to
    provide a basic summary that helps users quickly assess whether an
    expensive run is well-configured as well as to aid in producing traceable
    and reproducible results.

    This includes logging all environment variables that start with ``OMPI_``,
    ``PMI_``, ``MPICH_``, and ``I_MPI_`` (case-sensitive).  While an
    environment variable is not included in the output if it is not set,
    environment variables set to the empty string are included.

    .. note::
        If the environment could contain sensitive information, then either
        users should not use this functionality or they should take the
        necessary steps to prevent improper logging of that information (|eg|
        pass in logging functions that do nothing or log to controlled
        destinations).

    :param comm: MPI communicator to use to gather communicator-specific
        information (|eg| communicator size)
    :param log: Function derived from |poptus| logger object that accepts as its
        only argument a message to log.  Calling code should have already set
        the desired log tag and log level into the function.
    :param log_and_abort: Function derived from |poptus| logger object that
        accepts as its only arguments the class of the Python exception to
        raise and an error message to log.  Calling code should have already
        set the desired log tag into the function.
    """
    # Since this function could feasibly be imported when the package is
    # imported and get_mpi4py_environment imports mpi4py, which might be
    # installed in a user's environment despite the fact that they might never
    # use it with poptus, we import inside the function rather than at module
    # level to avoid inadvertently importing mpi4py and initializing MPI when
    # this package is imported.
    from ._get_mpi4py_environment import get_mpi4py_environment

    mpi_env = get_mpi4py_environment(comm, log_and_abort)
    if mpi_env is None:
        log_and_abort(RuntimeError,
                      "Unable to collect mpi4py environment information")

    msg = ["mpi4py/MPI environment summary",
           f"\tMPI communicator size = {mpi_env['Size']}",
           f"\tUsing mpi4py v{mpi_env['mpi4py_version']}"]

    env_rc = mpi_env["mpi4py_rc"]
    if env_rc:
        msg.append("\tmpi4py rc contents")
        for key in sorted(env_rc):
            msg.append(f"\t\t{key} = {env_rc[key]}")
    else:
        msg.append("\tmpi4py rc empty")

    msg.append(f"\tmpi4py using {mpi_env['MPIStandardVersion']} MPI standard")

    impl, impl_ver = mpi_env["MPIVendor"]
    msg.append("\tmpi4py vendor information")
    msg.append(f"\t\t{impl} {impl_ver}")

    lib_ver = mpi_env["MPILibraryVersion"]
    if lib_ver:
        # Print in exact order in case there is an ordered relationship between
        # lines.
        msg.append("\tMPI implementation library information")
        for each in lib_ver:
            msg.append(f"\t\t{each}")
    else:
        msg.append("\tNo MPI implementation library information found")

    env_vars = mpi_env["EnvironmentVariables"]
    if env_vars:
        msg.append("\tMPI-related environment variables")
        for key in sorted(env_vars):
            msg.append(f"\t\t{key} = {env_vars[key]}")
    else:
        msg.append("\tNo MPI-related environment variables found")

    # Message should not terminate with a newline character
    log("\n".join(msg))
