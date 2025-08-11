from os import getenv


def is_debug_mode() -> bool:
    return getenv("APP_DEBUG", "0") == "1"
