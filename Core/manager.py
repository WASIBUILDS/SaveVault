
from pathlib import Path
import shutil

from Core.metadata import get_all_backups, get_game_backups, save_backups


def list_backups():
    """Return all registered backups."""
    return get_all_backups()


def list_game_backups(game_name):
    """Return backups for a specific game."""
    return get_game_backups(game_name)


def get_backup_details(backup_id):
    """Find one backup using its ID."""
    backups = get_all_backups()

    for backup in backups:
        if backup["backup_id"] == backup_id:
            return backup

    return None


def delete_backup(backup_id):
    """Delete a backup and remove its metadata record."""
    backups = get_all_backups()

    target = next(
        (backup for backup in backups
         if backup["backup_id"] == backup_id),
        None
    )

    if target is None:
        raise ValueError("Backup not found.")

    backup_path = Path(target["backup_location"]).resolve()
    project_root = Path(__file__).resolve().parent.parent
    backup_root = (project_root / "backups").resolve()

    # Prevent deletion outside SaveVault's backups directory.
    if not backup_path.is_relative_to(backup_root):
        raise ValueError("Invalid backup location.")

    if not backup_path.exists():
        raise FileNotFoundError("Backup files are already missing.")

    shutil.rmtree(backup_path)

    updated_backups = [
        backup for backup in backups
        if backup["backup_id"] != backup_id
    ]

    save_backups(updated_backups)

    return True
