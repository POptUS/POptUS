import numpy as np

from ._get_mpi4py_environment import get_mpi4py_environment


def write_mpi4py_environment(archiver, group, comm, log_and_abort):
    KEYS = {"mpi4py_version", "mpi4py_rc", "MPIStandardVersion",
            "MPIVendor", "MPILibraryVersion",
            "EnvironmentVariables", "Processor", "Rank", "Size"}

    mpi_group = group.joinpath("MPI")
    mpi4py_group = mpi_group.joinpath("mpi4py")
    vendor_group = mpi_group.joinpath("Vendor")
    archiver.create_group(mpi_group)
    archiver.create_group(mpi4py_group)
    archiver.create_group(vendor_group)

    mpi_env = get_mpi4py_environment(comm, log_and_abort)
    assert set(mpi_env) == KEYS

    # -- General MPI
    archiver.write_attribute(
        mpi_group.joinpath("CommSize"), mpi_env["Size"]
    )

    env_vars = mpi_env["EnvironmentVariables"]
    for key, value in env_vars.items():
        archiver.write_attribute(mpi_group.joinpath(key), value)

    # -- mpi4py specific
    archiver.write_attribute(
        mpi4py_group.joinpath("Version"), mpi_env["mpi4py_version"]
    )
    archiver.write_attribute(
        mpi4py_group.joinpath("Standard"), mpi_env["MPIStandardVersion"]
    )

    rc = mpi_env["mpi4py_rc"]
    assert rc
    flags_arr = np.array(sorted(rc.keys()), dtype="S")
    values_arr = np.array([rc[key.decode()] for key in flags_arr], dtype="S")
    dtype = [("flag", flags_arr.dtype), ("value", values_arr.dtype)]
    flags_arr = np.rec.fromarrays((flags_arr, values_arr), dtype)
    archiver.write_table(mpi4py_group.joinpath("rc"), flags_arr)

    # -- mpi4py backend
    impl, impl_ver = mpi_env["MPIVendor"]
    archiver.write_attribute(vendor_group.joinpath("Implementation"), impl)
    archiver.write_attribute(vendor_group.joinpath("Version"), impl_ver)

    lib_ver_arr = np.array(mpi_env["MPILibraryVersion"], dtype="S")
    archiver.write_table(vendor_group.joinpath("LibraryInformation"), lib_ver_arr)
