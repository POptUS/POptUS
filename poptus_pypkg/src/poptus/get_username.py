import getpass


def get_username():
    """
    :return: Username of the account that calls this function
    """
    return getpass.getuser()
