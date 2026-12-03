from .get_openmp_environment import get_openmp_environment


def log_openmp_environment(log):
    """
    """
    omp_env = get_openmp_environment()
    if omp_env is None:
        log("No OpenMP-related environment variables found")
        return

    msg = "OpenMP-related environment variables"
    for key, value in omp_env.items():
        msg += f"\n\t{key} = {value}"
    log(msg)
