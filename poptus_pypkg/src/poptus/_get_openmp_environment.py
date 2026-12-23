import os


def get_openmp_environment():
    """
    This is not meant to provide a complete view of the OpenMP environment.
    Rather, it is a best effort to provide a basic summary that can help users
    quickly assess whether an expensive run is well configured (See
    :py:func:`poptus.log_openmp_environment`) as well as to aid in producing
    traceable and reproducible results.

    :return: ``dict`` whose keys are all environment variables that start with
        ``OMP_``, ``GOMP_``, or ``KMP_`` (case sensitive).  Each value is the
        value assigned to the associated environment variable.  While an
        environment variable is not included in the output if it is not set,
        environment variables set to the empty string are included.
    """
    FAMILIES = ("OMP_", "GOMP_", "KMP_")

    # Include non-standard variables such as OMP_ and OMP_num_thReads so that
    # users might identify poorly set environment variables.
    return {key: value for key, value in os.environ.items() if key.startswith(FAMILIES)}
