"""
Automatic unit tests of log_mpi4py_environment()
"""

import copy
import os
import unittest

from unittest import mock

import poptus

try:
    import mpi4py.MPI as MPI
    MPI4PY_AVAILABLE = True
except ImportError:
    MPI4PY_AVAILABLE = False


# The underlying functionality is already tested elsewhere.  Therefore, we need
# only confirm correct logging here.
#
# IMPORTANT: All tests that run the actual function but want to control
# environment variables must mock os.environ to avoid altering the user's actual
# environment
class TestLogMpi4pyEnvironment(unittest.TestCase):

    def _abort(self, my_exception, msg):
        # For the purposes of this test case, there is no need for the message
        # to also be logged.
        raise my_exception(msg)

    def setUp(self):
        # dictionary keys should not be in alphabetical order.
        self.__env = {
            "Size": 4,
            "Rank": 3,
            "mpi4py_version": "3.1.4",
            "mpi4py_rc": {"threads": True, "initialize": True},
            "MPIStandardVersion": "3.1",
            "MPIVendor": ("Open MPI", (4, 1, 2)),
            "Processor": "my_name",
            "MPILibraryVersion": ["Open MPI v4.1.2", "Built on Linux"],
            "EnvironmentVariables": {
                "OMPI_COMM_WORLD_SIZE": "4", "OMPI_UNIVERSE_SIZE": "8",
                "PMI_SIZE": "4", "PMI_RANK": "2",
                "MPICH_DISABLE_SHM": "1", "MPICH_DISABLE_SOCK": "0",
                "I_MPI_PIN": "on", "I_MPI_PIN_DOMAIN": "auto:compact"}
        }

        self.__comm = mock.Mock(name="comm")
        self.__log = mock.Mock(name="log")

    def _run(self, **overrides):
        TARGET = "poptus._get_mpi4py_environment.get_mpi4py_environment"

        env = copy.deepcopy(self.__env)
        env.update(overrides)

        with mock.patch(TARGET, return_value=env) as mocked_get:
            poptus.log_mpi4py_environment(self.__comm,
                                          self.__log,
                                          self._abort)
        mocked_get.assert_called_once_with(self.__comm, self._abort)

    def test_no_mpi4py_installation(self):
        ERR_MSG = "Unable to collect mpi4py environment information"

        # Code run in an env with no mpi4py would be unable to create a
        # valid MPI communicator.  Therefore, we should expect this test
        # to pass regardless of what we pass.
        for not_a_comm in [None, "not_a_comm", 1, {}]:
            with self.assertRaisesRegex(RuntimeError, ERR_MSG):
                if MPI4PY_AVAILABLE:
                    with mock.patch.object(poptus._get_mpi4py_environment,
                                           "MPI4PY_AVAILABLE", False):
                        poptus.log_mpi4py_environment(not_a_comm,
                                                      self.__log,
                                                      self._abort)
                else:
                    poptus.log_mpi4py_environment(not_a_comm,
                                                  self.__log,
                                                  self._abort)
            self.__log.assert_not_called()
            self.__log.reset_mock()

    def test_full_environment(self):
        EXPECTED = (
            "MPI communicator size = 4\n"
            "Using mpi4py v3.1.4\n"
            "mpi4py rc contents\n"
            "\tinitialize = True\n"
            "\tthreads = True\n"
            "mpi4py using 3.1 MPI standard\n"
            "mpi4py vendor information\n"
            "\tOpen MPI (4, 1, 2)\n"
            "MPI implementation library information\n"
            "\tOpen MPI v4.1.2\n"
            "\tBuilt on Linux\n"
            "MPI-related environment variables\n"
            "\tI_MPI_PIN = on\n"
            "\tI_MPI_PIN_DOMAIN = auto:compact\n"
            "\tMPICH_DISABLE_SHM = 1\n"
            "\tMPICH_DISABLE_SOCK = 0\n"
            "\tOMPI_COMM_WORLD_SIZE = 4\n"
            "\tOMPI_UNIVERSE_SIZE = 8\n"
            "\tPMI_RANK = 2\n"
            "\tPMI_SIZE = 4"
        )
        self._run()
        self.__log.assert_called_once_with(EXPECTED)

    def test_empty_rc(self):
        EXPECTED = (
            "MPI communicator size = 4\n"
            "Using mpi4py v3.1.4\n"
            "mpi4py rc empty\n"
            "mpi4py using 3.1 MPI standard\n"
            "mpi4py vendor information\n"
            "\tOpen MPI (4, 1, 2)\n"
            "MPI implementation library information\n"
            "\tOpen MPI v4.1.2\n"
            "\tBuilt on Linux\n"
            "MPI-related environment variables\n"
            "\tI_MPI_PIN = on\n"
            "\tI_MPI_PIN_DOMAIN = auto:compact\n"
            "\tMPICH_DISABLE_SHM = 1\n"
            "\tMPICH_DISABLE_SOCK = 0\n"
            "\tOMPI_COMM_WORLD_SIZE = 4\n"
            "\tOMPI_UNIVERSE_SIZE = 8\n"
            "\tPMI_RANK = 2\n"
            "\tPMI_SIZE = 4"
        )
        self._run(mpi4py_rc={})
        self.__log.assert_called_once_with(EXPECTED)

    def test_empty_library_version(self):
        EXPECTED = (
            "MPI communicator size = 4\n"
            "Using mpi4py v3.1.4\n"
            "mpi4py rc contents\n"
            "\tinitialize = True\n"
            "\tthreads = True\n"
            "mpi4py using 3.1 MPI standard\n"
            "mpi4py vendor information\n"
            "\tOpen MPI (4, 1, 2)\n"
            "No MPI implementation library information found\n"
            "MPI-related environment variables\n"
            "\tI_MPI_PIN = on\n"
            "\tI_MPI_PIN_DOMAIN = auto:compact\n"
            "\tMPICH_DISABLE_SHM = 1\n"
            "\tMPICH_DISABLE_SOCK = 0\n"
            "\tOMPI_COMM_WORLD_SIZE = 4\n"
            "\tOMPI_UNIVERSE_SIZE = 8\n"
            "\tPMI_RANK = 2\n"
            "\tPMI_SIZE = 4"
        )
        self._run(MPILibraryVersion=[])
        self.__log.assert_called_once_with(EXPECTED)

    def test_no_environment_variables(self):
        EXPECTED = (
            "MPI communicator size = 4\n"
            "Using mpi4py v3.1.4\n"
            "mpi4py rc contents\n"
            "\tinitialize = True\n"
            "\tthreads = True\n"
            "mpi4py using 3.1 MPI standard\n"
            "mpi4py vendor information\n"
            "\tOpen MPI (4, 1, 2)\n"
            "MPI implementation library information\n"
            "\tOpen MPI v4.1.2\n"
            "\tBuilt on Linux\n"
            "No MPI-related environment variables found"
        )
        self._run(EnvironmentVariables={})
        self.__log.assert_called_once_with(EXPECTED)

    def test_all_optional_sections_empty(self):
        EXPECTED = (
            "MPI communicator size = 4\n"
            "Using mpi4py v3.1.4\n"
            "mpi4py rc empty\n"
            "mpi4py using 3.1 MPI standard\n"
            "mpi4py vendor information\n"
            "\tOpen MPI (4, 1, 2)\n"
            "No MPI implementation library information found\n"
            "No MPI-related environment variables found"
        )
        self._run(mpi4py_rc={},
                  MPILibraryVersion=[],
                  EnvironmentVariables={})
        self.__log.assert_called_once_with(EXPECTED)

    @unittest.skipIf(not MPI4PY_AVAILABLE, "mpi4py not installed")
    def test_logging(self):
        BASE = {"PATH": "/usr/bin", "HOME": "/home/user"}

        comm = MPI.COMM_WORLD

        messages = []
        mpi_env = copy.deepcopy(self.__env["EnvironmentVariables"])
        env = {**mpi_env, **BASE}
        with mock.patch.dict(os.environ, env, clear=True):
            poptus.log_mpi4py_environment(comm,
                                          messages.append,
                                          self._abort)
        self.assertEqual(len(messages), 1)
        msg = messages[0]
        self.assertIsInstance(msg, str)
        self.assertFalse(msg.endswith("\n"))

        self.assertIn(f"MPI communicator size = {comm.Get_size()}", msg)
        self.assertIn("Using mpi4py v", msg)
        self.assertTrue(("mpi4py rc contents" in msg) ^ ("mpi4py rc empty" in msg))
        self.assertTrue("mpi4py using" in msg and "MPI standard" in msg)
        self.assertIn("mpi4py vendor information", msg)
        self.assertTrue(
            ("MPI implementation library information" in msg)
            ^ ("No MPI implementation library information found" in msg)
        )
        self.assertIn("MPI-related environment variables", msg)
        for key, value in mpi_env.items():
            self.assertIn(f"\t{key} = {value}", msg)
        for key, value in BASE.items():
            self.assertNotIn(f"\t{key} = {value}", msg)
