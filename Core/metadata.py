
import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
METADATA_FILE = PROJECT_ROOT / "Data" / "backups.json"


def load_backups():
    """Load all saved backup records."""

    if not METADATA_FILE.exists():
        return []

    with open(METADATA_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def save_backups(backups):
    """Save backup records safely."""

    METADATA_FILE.parent.mkdir(parents=True, exist_ok=True)

    temp_file = METADATA_FILE.with_suffix(".tmp")

    with open(temp_file, "w", encoding="utf-8") as file:
        json.dump(backups, file, indent=4)

    temp_file.replace(METADATA_FILE)


def add_backup(record):
    """Register a newly created backup."""

    backups = load_backups()

    if any(item["backup_id"] == record["backup_id"] for item in backups):
        raise ValueError("This backup is already registered.")

    backups.append(record)
    save_backups(backups)

    return record


def get_all_backups():
    """Return all registered backups."""

    return load_backups()


def get_game_backups(game_name):
    """Return backups belonging to a specific game."""

    backups = load_backups()

    return [
        backup for backup in backups
        if backup["game_name"].lower() == game_name.lower()
    ]
