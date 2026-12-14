
import shutil
from pathlib import Path

from Core.metadata import (
    get_all_backups,
    get_game_backups,
    save_backups
)


PROJECT_ROOT = Path(__file__).resolve().parent.parent
SNAPSHOT_ROOT = (PROJECT_ROOT / "Data" / "BackupHistory").resolve()


def list_backups():
    """Return all registered backup records."""
    return get_all_backups()


def list_game_backups(game_name):
    """Return backup records belonging to a specific game."""
    return get_game_backups(game_name)


def get_backup_details(backup_id):
    """Find and return one backup record using its unique ID."""
    backups = get_all_backups()

    for backup in backups:
        if backup.get("backup_id") == backup_id:
            return backup

    return None


def delete_backup(backup_id):
    """
    Delete a backup's private snapshot and remove its metadata record.

    The live game-save destination is never deleted.
    """

    backups = get_all_backups()

    target = next(
        (
            backup for backup in backups
            if backup.get("backup_id") == backup_id
        ),
        None
    )

    if target is None:
        raise ValueError("Backup not found.")

    snapshot_text = target.get("snapshot_location")

    if not snapshot_text:
        raise ValueError(
            "This record has no private snapshot location. "
            "It may belong to the older backup system."
        )

    snapshot = Path(snapshot_text).expanduser().resolve()

    # Only allow deletion inside SaveVault's private backup history.
    if not snapshot.is_relative_to(SNAPSHOT_ROOT):
        raise ValueError("Invalid backup snapshot location.")

    if snapshot == SNAPSHOT_ROOT:
        raise ValueError("Cannot delete the backup history folder.")

    if not snapshot.exists():
        raise FileNotFoundError("Backup snapshot is already missing.")

    if not snapshot.is_dir():
        raise NotADirectoryError("Backup snapshot is not a folder.")

    # Delete only the private snapshot.
    shutil.rmtree(snapshot)

    # Remove the record from metadata.
    updated_backups = [
        backup for backup in backups
        if backup.get("backup_id") != backup_id
    ]

    save_backups(updated_backups)

    return True


def format_backup_size(folder_text):
    """Calculate and format the size of a backup folder."""

    folder = Path(folder_text)

    if not folder.exists() or not folder.is_dir():
        return "Unavailable"

    total_size = sum(
        file.stat().st_size
        for file in folder.rglob("*")
        if file.is_file()
    )

    if total_size < 1024:
        return f"{total_size} B"

    if total_size < 1024 ** 2:
        return f"{total_size / 1024:.2f} KB"

    if total_size < 1024 ** 3:
        return f"{total_size / (1024 ** 2):.2f} MB"

    return f"{total_size / (1024 ** 3):.2f} GB"
