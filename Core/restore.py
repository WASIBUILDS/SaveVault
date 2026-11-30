
import shutil
import uuid
from pathlib import Path

from Core.manager import get_backup_details
from Core.backup import create_backup


def restore_backup(backup_id):
    """Safely restore an exact copy of a selected backup."""

    backup = get_backup_details(backup_id)

    if backup is None:
        raise ValueError("Backup not found.")

    backup_path = Path(backup["backup_location"]).resolve()
    destination = Path(backup["original_directory"]).resolve()

    project_root = Path(__file__).resolve().parent.parent
    backup_root = (project_root / "backups").resolve()

    # Validate backup source.
    if not backup_path.is_relative_to(backup_root):
        raise ValueError("Invalid backup location.")

    if not backup_path.is_dir() or not any(backup_path.iterdir()):
        raise ValueError("Backup is missing or empty.")

    # Never allow restoration to overwrite SaveVault's own backups.
    if (
        destination == backup_root
        or destination.is_relative_to(backup_root)
        or backup_root.is_relative_to(destination)
    ):
        raise ValueError("Invalid restore destination.")

    destination.parent.mkdir(parents=True, exist_ok=True)

    # Prepare restored files in a temporary sibling folder.
    staging = destination.parent / f".restore_{uuid.uuid4().hex}"
    old_destination = destination.parent / f".old_{uuid.uuid4().hex}"

    shutil.copytree(backup_path, staging)

    try:
        # Preserve existing files before replacement.
        if destination.exists():
            if not destination.is_dir():
                raise NotADirectoryError("Restore destination is not a directory.")

            if any(destination.iterdir()):
                create_backup(
                    f"{backup['game_name']}_Before_Restore",
                    destination
                )

            # Move old folder aside.
            destination.rename(old_destination)

        # Install the restored folder.
        staging.rename(destination)

        # Remove old folder after successful restoration.
        if old_destination.exists():
            shutil.rmtree(old_destination)

    except Exception:
        # Roll back if restoration fails.
        if old_destination.exists() and not destination.exists():
            old_destination.rename(destination)

        raise

    finally:
        if staging.exists():
            shutil.rmtree(staging)

    return {
        "status": "success",
        "game_name": backup["game_name"],
        "restored_to": str(destination)
    }
