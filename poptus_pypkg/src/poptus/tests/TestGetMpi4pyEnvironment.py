import os
import unittest

from unittest import mock

import poptus


# TODO: The test of the archiver functionality calls a script through mpi4py
# that archives the results of this function.  Since it also loads and reviews
# those contents, it implicitly performs a meaningful end-to-end test of this
# function.  Therefore, we keep this test simple.
class TestGetMpi4pyEnvironment(unittest.TestCase):

    def testNoMpi4pyInstallation(self):
        try:
            import mpi4py
            has_mpi4py = True
        except:
            has_mpi4py = False 

        # Code run in an env with no mpi4py would be unable to create a
        # valid MPI communicator.  Therefore, we should expect this test
        # to pass regardless of what we pass.
        for not_a_comm in [None, "not_a_comm", 1, {}]:
            if has_mpi4py:
                 with mock.patch.object(poptus._get_mpi4py_environment, "is_mpi_available", False):
                    self.assertTrue(poptus.get_mpi4py_environment(not_a_comm) is None)
            else:
                 self.assertTrue(poptus.get_mpi4py_environment(not_a_comm) is None)
