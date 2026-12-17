from .get_openmp_environment import get_openmp_environment


def log_openmp_environment(log):
    """
    Log information related to OpenMP.  This is not meant to provide a complete
    view of the OpenMP environment.  Rather, it is a best effort to provide a
    basic summary that can help users quickly assess if an expensive run is
    well-configured as well as to aid in producing traceable and reproducible
    results.

    This currently logs all environment variables that match ``OMP_*``,
    ``KMP_*``, and ``GOMP_*``.  If a compatible environment variable has not
    been set, then it is not logged.

    .. note::
        Do not use this functionality if the environment variables could
        contain sensitive information.

    :param log: function derived from |poptus| logger object that accepts as its
        only argument a message to log.  Calling code should have already set
        the desired log tag and log level into the function.
    """
    omp_env = get_openmp_environment()
    if not omp_env:
        log("No OpenMP-related environment variables found")
        return

    msg = ["OpenMP-related environment variables"]
    for key in sorted(omp_env):
        value = omp_env[key]
        msg.append(f"\t{key} = {value}")

    # Do not explicitly add a trailing newline to message
    log("\n".join(msg))
