import numpy as np

from ._constants import ARCHIVE_METHOD_GROUP
from ._get_python_environment import get_python_environment


def write_python_environment(archiver, log_and_abort):
    KEYS = {"Python", "PythonFlags", "EnvironmentVariables", "Packages", "NumPy"}
    PY_KEYS = {"sys.executable", "sys.prefix", "sys.base_prefix",
               "PythonVersion", "PythonCompiler", "PythonBuildDate"}
    NUMPY_KEYS = {
        "Compilers", "Machine Information", "Build Dependencies",
        "Python Information", "SIMD Extensions"
    }
    COMPILER_SPEC = ["name", "linker", "version", "commands"]
    MACHINE_SPEC = ["cpu", "family", "endian", "system"]
    SIMD_SPEC = ["baseline", "found", "not found"]

    group = ARCHIVE_METHOD_GROUP.joinpath("SoftwareEnvironment")
    numpy_group = group.joinpath("NumPy")
    archiver.create_group(group)
    archiver.create_group(numpy_group)

    env_py = get_python_environment(log_and_abort)
    assert set(env_py) == KEYS

    assert set(env_py["Python"]) == PY_KEYS
    for key in PY_KEYS:
        archiver.write_attribute(group.joinpath(key), env_py["Python"][key])

    flags = env_py["PythonFlags"]
    assert flags
    flags_arr = np.array(sorted(flags.keys()), dtype="S")
    values_arr = np.array([flags[key.decode()] for key in flags_arr], dtype="S")
    dtype = [("flag", flags_arr.dtype), ("value", values_arr.dtype)]
    flags_arr = np.rec.fromarrays((flags_arr, values_arr), dtype)
    archiver.write_table(group.joinpath("PythonFlags"), flags_arr)

    packages = env_py["Packages"]
    packages_arr = np.array(sorted(packages.keys()), dtype="S")

    arrays = [packages_arr]
    dtype = [("package", packages_arr.dtype)]
    for i, name in enumerate(["version", "location", "sha", "state"]):
        arr = np.array([packages[key.decode()][i] for key in packages_arr],
                       dtype="S")
        arrays.append(arr)
        dtype.append((name, arr.dtype))
    packages_arr = np.rec.fromarrays(arrays, dtype)
    archiver.write_table(group.joinpath("Packages"), packages_arr)

    numpy_env = env_py["NumPy"]
    assert set(numpy_env) == NUMPY_KEYS

    compilers = numpy_env["Compilers"]
    assert compilers
    for language, spec in compilers.items():
        assert isinstance(language, str)
        assert set(spec) == set(COMPILER_SPEC)
        for key, value in spec.items():
            assert isinstance(value, str)
    language_arr = np.array(sorted(compilers.keys()), dtype="S")

    arrays = [language_arr]
    dtype = [("language", language_arr.dtype)]
    for name in COMPILER_SPEC:
        arr = np.array([compilers[key.decode()][name] for key in language_arr],
                       dtype="S")
        arrays.append(arr)
        dtype.append((name, arr.dtype))
    compilers_arr = np.rec.fromarrays(arrays, dtype)
    archiver.write_table(numpy_group.joinpath("Compilers"), compilers_arr)

    mach_info = numpy_env["Machine Information"]
    assert mach_info
    for mach, spec in mach_info.items():
        assert isinstance(mach, str)
        assert set(spec) == set(MACHINE_SPEC)
        for key, value in spec.items():
            assert isinstance(value, str)
    mach_arr = np.array(sorted(mach_info.keys()), dtype="S")

    arrays = [mach_arr]
    dtype = [("machine", mach_arr.dtype)]
    for name in MACHINE_SPEC:
        arr = np.array([mach_info[key.decode()][name] for key in mach_arr],
                       dtype="S")
        arrays.append(arr)
        dtype.append((name, arr.dtype))
    mach_arr = np.rec.fromarrays(arrays, dtype)
    archiver.write_table(numpy_group.joinpath("MachineInformation"), mach_arr)

    build_deps = numpy_env["Build Dependencies"]
    assert build_deps
    deps = list(build_deps.keys())
    columns = set(build_deps[deps[0]])
    for dep, spec in build_deps.items():
        assert isinstance(dep, str)
        assert isinstance(spec, dict)
        assert set(spec) == columns
        for key, value in spec.items():
            assert isinstance(value, (str, bool))
    columns = sorted(columns)
    deps_arr = np.array(sorted(build_deps.keys()), dtype="S")

    arrays = [deps_arr]
    dtype = [("dependency", deps_arr.dtype)]
    for name in columns:
        arr = np.array([build_deps[key.decode()][name] for key in deps_arr],
                       dtype="S")
        arrays.append(arr)
        dtype.append((name, arr.dtype))
    deps_arr = np.rec.fromarrays(arrays, dtype)
    archiver.write_table(numpy_group.joinpath("BuildDependencies"), deps_arr)

    lut = {"path": "PythonPath", "version": "PythonVersion"}
    py_info = numpy_env["Python Information"]
    assert set(py_info) == set(lut)
    for key, name in lut.items():
        value = py_info[key]
        assert isinstance(value, str)
        assert value != ""
        archiver.write_attribute(numpy_group.joinpath(name), value)

    simd = numpy_env["SIMD Extensions"]
    assert isinstance(simd, dict)
    assert set(simd) == set(SIMD_SPEC)
    for key, spec in simd.items():
        assert isinstance(spec, list)
        spec_arr = np.array(sorted(spec), dtype="S")
        archiver.write_table(
            numpy_group.joinpath(f"SIMD_{key}"),
            spec_arr
        )
