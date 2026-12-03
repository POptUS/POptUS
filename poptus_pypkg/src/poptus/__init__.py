"""
POptUS --- a Python package that collects infrastructure and common code that
could be used by other Python packages within the POptUS universe.
"""

from importlib.metadata import version

__version__ = version("poptus")

# Constant module data attributes
from ._constants import (
    STATUS_VALID, STATUS_MARGINAL,
    STATUS_INVALID, STATUS_CANCELED, STATUS_FAILED,
    STATUS_CODE_NAMES,
    LOG_LEVEL_NONE, LOG_LEVEL_DEFAULT,
    LOG_LEVEL_MIN_DEBUG, LOG_LEVEL_MAX,
    LOG_LEVELS,
    ARCHIVE_READONLY, ARCHIVE_CREATE, ARCHIVE_RESTART,
    ARCHIVE_ROOT_GROUP,
    ARCHIVE_MODEL_GROUP,
    ARCHIVE_METHOD_GROUP, ARCHIVE_RESULTS_GROUP,
    ARCHIVE_METHOD_NAME_ATTR, ARCHIVE_METHOD_VERSION_ATTR,
    ARCHIVE_USERNAME_ATTR,
    ARCHIVE_START_TIME_ATTR, ARCHIVE_END_TIME_ATTR
)

from ._variable_checks import (
    is_integer,
    is_finite_real, is_extended_real,
    is_finite_real_numpy_vector, is_extended_real_numpy_vector,
    is_finite_real_numpy_array, is_extended_real_numpy_array
)

from .LogicError import LogicError

from .AbstractLogger import AbstractLogger
from .StandardLogger import StandardLogger
from .FileLogger import FileLogger
from .MpiLeadLogger import MpiLeadLogger
from .MpiWorkerLogger import MpiWorkerLogger
from .create_logger import create_logger
from .create_log_functions import create_log_functions

from .AbstractArchiver import AbstractArchiver
from .Hdf5Archiver import Hdf5Archiver
from .create_archiver import create_archiver

from .now_utc import now_utc
from .get_platform_information import get_platform_information
from .get_username import get_username
from .get_git_clone_information import get_git_clone_information
from .get_python_environment import get_python_environment
from .get_openmp_environment import get_openmp_environment
from .get_mpi4py_environment import get_mpi4py_environment
from .log_executable import log_executable
from .log_openmp_environment import log_openmp_environment
from .log_mpi4py_environment import log_mpi4py_environment

# ----- Python unittest-based test framework
# Used for automatic test discovery
from .load_tests import load_tests

# Allow users to run full test suite as poptus.test()
from .test import test
