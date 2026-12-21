import platform
import socket


def get_platform_information():
    """
    :return: Information related to the platform that might be useful for recording
        along with data created on this platform.  If a value could not be
        accessed or an empty string was returned, the value is set to
        'unknown'.
    """
    UNKNOWN_RESULT = "unknown"
    GETTERS = [
        ("Machine", platform.machine),
        ("OS", platform.system),
        ("OSVersion", platform.release),
        ("Platform", platform.platform),
        ("PlatformVersion", platform.version)
    ]

    hostname = UNKNOWN_RESULT
    try:
        hostname = socket.gethostname()
    except Exception:
        pass

    info = {"Hostname": hostname if hostname != "" else UNKNOWN_RESULT}
    for key, fcn in GETTERS:
        assert key not in info
        value = fcn()
        info[key] = UNKNOWN_RESULT if value == "" else value
    return info
