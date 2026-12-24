Advanced Programmatic Interface
===============================

Internal Helpers
----------------
Developers of the ``poptus`` package should prefer to use this helper over using
``subprocess.run`` directly.

.. autofunction:: poptus._run_command._run_command

Logging
-------
.. autoclass:: poptus.AbstractLogger
    :members: level, is_lead_logger, log, warn, error
.. autoclass:: poptus.StandardLogger
    :members: level, log, warn, error
.. autoclass:: poptus.FileLogger
    :members: level, filename, log, warn, error
.. autoclass:: poptus.MpiLeadLogger
    :members: level, is_lead_logger, log, warn, error
.. autoclass:: poptus.MpiWorkerLogger
    :members: level, is_lead_logger, log, warn, error

Archiving
---------
.. autoclass:: poptus.AbstractArchiver
    :members:

Provenance Helper Functions
---------------------------
The following private functions support the public ``log_*`` helper functions
documented in :numref:`public_api_section`.

.. autofunction:: poptus._get_username.get_username
.. autofunction:: poptus._get_platform_information.get_platform_information
.. autofunction:: poptus._get_git_clone_information.get_git_clone_information
.. autofunction:: poptus._get_python_environment.get_python_environment
.. autofunction:: poptus._get_openmp_environment.get_openmp_environment
.. autofunction:: poptus._get_mpi4py_environment.get_mpi4py_environment
