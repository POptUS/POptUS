import json
import os
import platform
import sys

import numpy as np
import subprocess as sbp

from .get_git_clone_information import get_git_clone_information


def get_python_environment():
    """
    This is not meant to provide a complete view of the Python environment.
    Rather, it is a best effort to aid in producing traceable and reproducible
    results.

    :return: Information related to the current Python environment.  If the
        Python-specific env vars PYTHONHOME and PYTHONPATH are set, they are
        included in the results.  If not, they are omitted.
    """
    # ----- HARDCODED VALUES
    PY_ENV_VARS = {"PYTHONHOME", "PYTHONPATH"}

    # ----- CREATE STRUCTURE & SET PYTHON INFO
    flags = sys.flags
    _, build_date = platform.python_build()

    env = {
        "Python": {
            "sys.executable": sys.executable,
            "sys.prefix": sys.prefix,
            "sys.base_prefix": sys.base_prefix,
            "PythonVersion": platform.python_version(),
            "PythonCompiler": platform.python_compiler(),
            "PythonBuild": build_date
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
    try:
        result = sbp.run([sys.executable, "-m", "pip", "list", "--format=json"],
                         shell=False, check=True, capture_output=True)
        assert result.returncode == 0
        entries = json.loads(result.stdout.decode())
    except (OSError, sbp.CalledProcessError, json.JSONDecodeError) as error:
        raise RuntimeError(
            "Unable to obtain list of packages with 'pip list'") from error

    packages_all = {}
    for entry in entries:
        assert {"name", "version"}.issubset(entry)
        name = entry["name"].strip()
        version = entry["version"].strip()
        sha = "n/a"
        state = "n/a"

        # Only present for editable installs (pip >= 21.3)
        location = entry.get("editable_project_location")
        if location:
            sha, state = get_git_clone_information(location)
        else:
            location = "n/a"

        assert name not in packages_all
        packages_all[name] = (version, location, sha, state)
    env["Packages"] = packages_all

    return env
