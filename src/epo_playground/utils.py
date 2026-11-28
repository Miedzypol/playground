import configparser
import time

from .ascii import logo
from .paths import (
    CONFIG_FILE,
    PROVIDERS_FILE,
    SAVE_FILE,
    SESSIONS_FILE,
    copy_example_file,
    initialize_user_files,
)

initialize_user_files()

config = configparser.ConfigParser()
config.read(CONFIG_FILE)


message = (
    f"\nPlayground v{config.get('General', 'version')}, Author: Iocaste (Project Aurly)"
    f"\nCurrent time: {time.strftime('%H:%M:%S')}\nHave fun!\n\n"
)

def printlogo(printmesg=False, custommesg=None):
    if printmesg:
        if custommesg is not None:
            return print(logo + message + custommesg)
        return print(logo + message)
    return print(logo)

def doesJSONExist(repair=False, exitIfRepairDeclined=False):
    files = {
        "providers.json": PROVIDERS_FILE,
        "save.json": SAVE_FILE,
        "sessions.json": SESSIONS_FILE,
    }
    missing = [name for name, path in files.items() if not path.exists()]
    empty = [
        name for name, path in files.items()
        if path.exists() and path.stat().st_size == 0
    ]
    if not missing and not empty:
        return False
    if not repair:
        return True

    shallRepair = input(f"""Some configuration files are missing or empty.
        Missing files: {len(missing)} // Empty files: {len(empty)}

        Do you want to repair these files? [Y/n]""")
    if shallRepair.strip().lower() in ("y", ""):
        for name in missing + empty:
            copy_example_file(name, files[name])
            print(f"Restored {name}.")
        return False
    if exitIfRepairDeclined:
        raise SystemExit("Configuration repair declined.")
    return True