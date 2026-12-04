import os


def get_openmp_environment():
    """
    This is not meant to provide a complete view of the OpenMP  environment.
    Rather, it is a best effort at providing a basic summary that can help users
    quickly assess if an expensive run is well-configured (See
    :py:func:`log_openmp_environment`) as well as to aid in producing traceable
    and reproducible results (See
    :py:func:`AbstractArchiver.write_openmp_environment`).

    :return: Values assigned to ``OMP_*``, ``GOMP_*``, and ``KMP_*`` environment
        variables.  An environment variable is not included in the output if it
        is not set.
    """
    env_vars = {}
    for key, value in os.environ.items():
        for family in {"OMP_", "GOMP_", "KMP_"}:
            # Allow env vars with lowercase suffix to pass through
            if key.startswith(family) and key.lstrip(family) != "":
                env_vars[key] = value

    return env_vars
