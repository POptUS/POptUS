import json
import os
import platform
import sys

import numpy as np
import subprocess as sbp

from .get_git_clone_information import get_git_clone_information


def get_python_environment():
    """
    :return: Information related to the current Python environment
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

    # ----- STORE PACKAGE INFORMATION FOR IMMEDIATE WRITING WITH HDF5
    columns = ["version", "editable", "commit", "state"]
    data = [np.array(sorted(packages_all.keys()), dtype="S")]
    dtype = [("package", data[0].dtype)]
    for i, name in enumerate(columns):
        data.append(
            np.array([packages_all[key.decode()][i] for key in data[0]], dtype="S")
        )
        dtype.append((name, data[i+1].dtype))
    env["Packages"] = np.rec.fromarrays(data, dtype)

    # TODO: Get NumPy config

    return env
