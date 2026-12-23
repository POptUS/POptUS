from .get_openmp_environment import get_openmp_environment


def log_openmp_environment(log):
    """
    Log all environment variables that start with ``OMP_``, ``KMP_``, and
    ``GOMP_`` (case sensitive).  While an environment variable is not included
    in the output if it is not set, environment variables set to the empty
    string are included.

    This does not provide a complete view of the OpenMP environment.  Rather, it
    is a best-effort attempt to provide a basic summary to help users quickly
    assess if an expensive run is well-configured as well as to aid in producing
    traceable and reproducible results.

    .. note::
        If the environment variables could contain sensitive information, then
        either users should not use this functionality or they should take the
        necessary steps to prevent improper logging of that information (|eg|
        pass in a logging function that does nothing or logs to a controlled
        destination).

    :param log: Function derived from |poptus| logger object that accepts as its
        only argument a message to log.  Calling code should have already set
        the desired log tag and log level into the function.
    """
    omp_env = get_openmp_environment()
    if not omp_env:
        log("No OpenMP-related environment variables found")
        return

    msg = ["OpenMP-related environment variables"]
    for key in sorted(omp_env):
        msg.append(f"\t{key} = {omp_env[key]}")

    # Message should not terminate with a newline character
    log("\n".join(msg))
