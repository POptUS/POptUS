import unittest
try:
    import mpi4py.MPI as MPI
    MPI4PY_AVAILABLE = True
except ImportError:
    MPI4PY_AVAILABLE = False

from unittest import mock

import poptus
from poptus._get_mpi4py_environment import get_mpi4py_environment


# TODO: The test of the archiver functionality calls a script through mpi4py
# that archives the results of this function.  Since it also loads and reviews
# those contents, it implicitly performs a meaningful end-to-end test of
# get_mpi4py_environment().  Therefore, we keep this test simple.
class TestGetMpi4pyEnvironment(unittest.TestCase):

    def _abort(self, my_exception, msg):
        # For the purposes of this test case, there is no need for the message
        # to also be logged.
        raise my_exception(msg)

    def test_no_mpi4py_installation(self):
        # Code run in an env with no mpi4py would be unable to create a
        # valid MPI communicator.  Therefore, we should expect this test
        # to pass regardless of what we pass.
        for not_a_comm in [None, "not_a_comm", 1, {}]:
            if MPI4PY_AVAILABLE:
                with mock.patch.object(poptus._get_mpi4py_environment,
                                       "MPI4PY_AVAILABLE", False):
                    self.assertIsNone(get_mpi4py_environment(not_a_comm, self._abort))
            else:
                self.assertIsNone(get_mpi4py_environment(not_a_comm, self._abort))

    @unittest.skipIf(not MPI4PY_AVAILABLE, "mpi4py not installed")
    def test_mpi4py_installed(self):
        for bad in [None, "not_a_comm", 1, {}]:
            with self.assertRaises(TypeError):
                get_mpi4py_environment(bad, self._abort)

        with self.assertRaisesRegex(ValueError, "mpi_comm is a null communicator"):
            get_mpi4py_environment(MPI.COMM_NULL, self._abort)

        env = get_mpi4py_environment(MPI.COMM_WORLD, self._abort)
        self.assertIsInstance(env, dict)
        self.assertTrue(env)
