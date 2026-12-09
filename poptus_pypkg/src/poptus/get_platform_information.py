import platform
import socket


def get_platform_information():
    """
    :return: Information related to platform that might be useful for recording
        along with data created on this platform
    """
    hostname = "unknown"
    try:
        hostname = socket.gethostname()
    except Exception:
        pass

    return {
        "Machine": platform.machine(),
        "OS": platform.system(),
        "OSVersion": platform.release(),
        "Platform": platform.platform(),
        "PlatformVersion": platform.version(),
        "Hostname": hostname,
        "Processor": platform.processor()
    }
