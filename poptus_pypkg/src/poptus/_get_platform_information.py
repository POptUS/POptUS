import platform
import socket


def get_platform_information():
    """
    :return: Information related to the platform that might be useful for recording
        along with data created on this platform.  If determining the hostname
        raises an error or the hostname cannot otherwise be determined, then
        the hostname field is set to 'unknown'.  For the determination of all
        other fields, all errors are propagated and the fields are otherwise
        set to 'unknown' if they cannot be determined.
    """
    UNKNOWN_RESULT = "unknown"
    # For all but platform.platform, the docs explicitly state that "" can be
    # returned if the desired value cannot be determined.  They do not give any
    # indication that a failure should occur.  Therefore, we prefer to
    # explicitly alert users rather than potentially hide them.
    GETTERS = [
        ("Machine", platform.machine),
        ("OS", platform.system),
        ("OSVersion", platform.release),
        ("Platform", platform.platform),
        ("PlatformVersion", platform.version)
    ]

    # Since the determination of the hostname is tricky and could reasonably
    # fail for some users, we accept failures but communicate clearly the
    # issue.
    hostname = UNKNOWN_RESULT
    try:
        hostname = socket.gethostname()
    except Exception:
        pass

    info = {"Hostname": UNKNOWN_RESULT if hostname == "" else hostname}
    for key, getter in GETTERS:
        assert key not in info
        value = getter()
        info[key] = UNKNOWN_RESULT if value == "" else value
    return info
