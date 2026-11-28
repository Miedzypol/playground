from importlib.resources import files
from pathlib import Path

from platformdirs import user_data_path

PACKAGE_DIR = Path(__file__).resolve().parent
USER_DATA_DIR = Path(user_data_path("epo-playground", "Project Aurly"))
CONFIG_FILE = USER_DATA_DIR / "config.ini"
MODELS_DIR = USER_DATA_DIR / "models"
PROVIDERS_FILE = USER_DATA_DIR / "providers.json"
SAVE_FILE = USER_DATA_DIR / "save.json"
SESSIONS_FILE = USER_DATA_DIR / "sessions.json"

_USER_FILES = (
    ("providers.json", PROVIDERS_FILE),
    ("save.json", SAVE_FILE),
    ("sessions.json", SESSIONS_FILE),
)


def copy_example_file(filename: str, destination: Path) -> None:
    copy_package_file(f"data/{filename}.example", destination)


def copy_package_file(resource_path: str, destination: Path) -> None:
    resource = files("epo_playground")
    for part in resource_path.split("/"):
        resource = resource.joinpath(part)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(resource.read_bytes())


def initialize_user_files() -> None:
    USER_DATA_DIR.mkdir(parents=True, exist_ok=True)
    for filename, destination in _USER_FILES:
        if not destination.exists():
            copy_example_file(filename, destination)
    if not CONFIG_FILE.exists():
        copy_package_file("config.ini", CONFIG_FILE)
