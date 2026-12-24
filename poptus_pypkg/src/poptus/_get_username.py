import getpass


def get_username():
    """
    :return: Username of the account as determined by the settings of relevant
        environment variables or, if those are not set, the password database.
        If the username cannot be determined, then "unknown" is returned.
    """
    username = "unknown"
    try:
        username = getpass.getuser()
    except Exception:
        pass

    if username == "":
        raise RuntimeError("Username is empty")

    return username
