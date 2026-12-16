import unittest
try:
    import mpi4py
    has_mpi4py = True
except ModuleNotFoundError:
    has_mpi4py = False

from unittest import mock

import poptus


# TODO: The test of the archiver functionality calls a script through mpi4py
# that archives the results of this function.  Since it also loads and reviews
# those contents, it implicitly performs a meaningful end-to-end test of
# get_mpi4py_environment().  Therefore, we keep this test simple.
class TestGetMpi4pyEnvironment(unittest.TestCase):

    def testNoMpi4pyInstallation(self):
        # Code run in an env with no mpi4py would be unable to create a
        # valid MPI communicator.  Therefore, we should expect this test
        # to pass regardless of what we pass.
        for not_a_comm in [None, "not_a_comm", 1, {}]:
            if has_mpi4py:
                self.assertFalse(isinstance(not_a_comm, mpi4py.MPI.Comm))
                with mock.patch.object(poptus._get_mpi4py_environment,
                                       "is_mpi_available", False):
                    self.assertTrue(poptus.get_mpi4py_environment(not_a_comm) is None)
            else:
                self.assertTrue(poptus.get_mpi4py_environment(not_a_comm) is None)

    @unittest.skipIf(not has_mpi4py, "mpi4py not installed")
    def testBadComm(self):
        for bad in [None, "not_a_comm", 1, {}]:
            with self.assertRaises(TypeError):
                poptus.get_mpi4py_environment(bad)

        env = poptus.get_mpi4py_environment(mpi4py.MPI.COMM_WORLD)
        self.assertTrue(isinstance(env, dict))
        self.assertTrue(env)
