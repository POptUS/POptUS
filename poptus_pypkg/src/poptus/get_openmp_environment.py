import os


def get_openmp_environment():
    """
    :return: Values assigned to ``OMP_*``, ``GOMP_*``, and ``KMP_*`` environment
        variables.  An environment variable is not included in the output if it
        is not set.  An environment variable that is set but without a value is
        included in the output with its value set to the empty string.
    """
    env_vars = {}
    for key, value in os.environ.items():
        for family in {"OMP_", "GOMP_", "KMP_"}:
            # Allow env vars with lowercase suffix to pass through
            if key.startswith(family) and key.lstrip(family) != "":
                env_vars[key] = value

    return env_vars
