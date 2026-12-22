import json
import os
import platform
import sys

import numpy as np

from ._run_command import _run_command
from .get_git_clone_information import get_git_clone_information


def get_python_environment():
    """
    This is not meant to provide a complete view of the Python environment.
    Rather, it is a best-effort attempt to aid in producing traceable and
    reproducible results.

    .. todo::
        * Once the Archiver class is introduced and uses this to archive
          results, this function should likely be moved to the private
          interface and accept an error logging function for passing to
          _run_command.  We could then catch errors raised by _run_command, log
          a meaningful error message, and propagate the error.

    :return: Information related to the current Python environment.  If the
        Python-specific environment variables ``PYTHONHOME`` and ``PYTHONPATH``
        are set, they are included in the results.  If not, they are omitted.
    """
    # ----- HARDCODED VALUES
    PY_ENV_VARS = {"PYTHONHOME", "PYTHONPATH"}
    TIMEOUT_SEC = 30.0

    # ----- CREATE STRUCTURE & SET PYTHON INFO
    _, build_date = platform.python_build()
    # Rather than try to capture just interpreter flags for all possible
    # versions and builds of Python that this might see, we will return all
    # attributes and their values.
    flags = sys.flags

    env = {
        "Python": {
            "sys.executable": sys.executable,
            "sys.prefix": sys.prefix,
            "sys.base_prefix": sys.base_prefix,
            "PythonVersion": platform.python_version(),
            "PythonCompiler": platform.python_compiler(),
            "PythonBuildDate": build_date
        },
        "PythonFlags": {
            name: getattr(flags, name) for name in dir(flags)
            if not name.startswith("_") and not callable(getattr(flags, name))
        },
        "EnvironmentVariables": {
            key: os.environ[key] for key in PY_ENV_VARS if key in os.environ
        },
        "Packages": None,
        "NumPy": np.show_config(mode='dicts')
    }

    # ----- GET LIST OF INSTALLED PACKAGES & SANITY CHECK
    _, stdout = _run_command([sys.executable, "-m", "pip", "list", "--format=json"],
                             True, TIMEOUT_SEC, print)

    packages_all = {}
    for entry in json.loads("\n".join(stdout)):
        assert {"name", "version"}.issubset(entry)
        name = entry["name"].strip()
        version = entry["version"].strip()
        sha = "n/a"
        state = "n/a"
        assert (name != "") and (version != "")

        # Only present for editable installs (pip >= 21.3)
        location = entry.get("editable_project_location")
        if location:
            sha, state = get_git_clone_information(location)
        else:
            location = "n/a"
        assert (sha != "") and (state != "")

        assert name not in packages_all
        packages_all[name] = (version, location, sha, state)
    env["Packages"] = packages_all

    return env
