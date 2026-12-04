from .get_openmp_environment import get_openmp_environment


def log_openmp_environment(log):
    """
    Log information related to OpenMP.  This is not meant to provide a complete
    view of the OpenMP environment.  Rather, it is a best effort at providing a
    basic summary that can help users quickly assess if an expensive run is
    well-configured as well as to aid in producing traceable and reproducible
    results.

    This currently logs all env vars that match OMP_*, KMP_*, and GOMP_*.  If a
    compatible env var has not been set, then it is not logged.

    This same information can be logged with
    :py:func:`AbstractArchiver.write_openmp_environment`.

    :param log: function derived form |poptus| logger object that accepts as its
        only argument a message to log.  Calling code should have already set
        the desired log tag and log level into the function.
    """
    omp_env = get_openmp_environment()
    if omp_env is None:
        log("No OpenMP-related environment variables found")
        return

    msg = "OpenMP-related environment variables"
    for key, value in omp_env.items():
        msg += f"\n\t{key} = {value}"
    log(msg)
