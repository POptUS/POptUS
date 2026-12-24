.. _public_api_section:

Programmatic Interface
======================
.. automodule:: poptus

Infrastructure
--------------
.. autofunction:: poptus.test

General
-------
.. autofunction:: poptus.now_utc

Logging
-------
.. autofunction:: poptus.create_logger
.. autofunction:: poptus.create_log_functions

Archiving
---------
Since the |poptus| archiving facility is used only by developers, its interface
is presented directly in the facility's :ref:`description <archiver_section>`.

Variable Check Helpers
----------------------
Since the variable check helpers are used only by developers, their interfaces
are presented in :numref:`var_check_section`, which also motivates and describes
their use.

Provenance and sanity check helpers
-----------------------------------

.. autofunction:: poptus.get_username
.. autofunction:: poptus.log_executable
.. autofunction:: poptus.log_openmp_environment
.. autofunction:: poptus.log_mpi4py_environment
