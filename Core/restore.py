
import shutil
import uuid
from pathlib import Path
from datetime import datetime

from Core.manager import get_backup_details
from Core.metadata import add_backup


PROJECT_ROOT = Path(__file__).resolve().parent.parent
SNAPSHOT_ROOT = (PROJECT_ROOT / "Data" / "BackupHistory").resolve()


def _paths_overlap(path_a, path_b):
    """Check whether two paths overlap."""
    return (
        path_a == path_b
        or path_a.is_relative_to(path_b)
        or path_b.is_relative_to(path_a)
    )


def restore_backup(backup_id, destination_directory=None):
    """
    Restore a selected timestamped snapshot.

    The current destination is preserved as a separate safety snapshot.
    The selected snapshot is then installed as the live destination.
    """

    # 1. Find the selected backup.
    backup = get_backup_details(backup_id)

    if backup is None:
        raise ValueError("Backup not found.")

    # 2. Validate the selected snapshot.
    snapshot_text = backup.get("snapshot_location")

    if not snapshot_text:
        raise ValueError(
            "This backup has no private snapshot. "
            "It may belong to the older backup system."
        )

    snapshot = Path(snapshot_text).expanduser().resolve()

    if not snapshot.is_relative_to(SNAPSHOT_ROOT):
        raise ValueError("Invalid backup snapshot location.")

    if not snapshot.is_dir() or not any(snapshot.iterdir()):
        raise FileNotFoundError("Backup snapshot is missing or empty.")

    # 3. Determine restore destination.
    destination_text = (
        destination_directory
        or backup.get("live_destination")
        or backup.get("original_directory")
    )

    if not destination_text:
        raise ValueError("No restore destination is recorded.")

    destination = Path(destination_text).expanduser().resolve()

    # Never restore into SaveVault's private history.
    if _paths_overlap(destination, SNAPSHOT_ROOT):
        raise ValueError("Invalid restore destination.")

    if _paths_overlap(destination, snapshot):
        raise ValueError(
            "Restore destination cannot overlap the selected snapshot."
        )

    if destination.exists() and not destination.is_dir():
        raise NotADirectoryError(
            "Restore destination exists but is not a folder."
        )

    # 4. Generate a safety snapshot identity.
    restore_id = uuid.uuid4().hex[:10]
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

    game_name = backup.get("game_name", "Unknown Game")

    safety_snapshot = (
        SNAPSHOT_ROOT
        / f"{game_name}_BeforeRestore"
        / f"{timestamp}_{restore_id}"
    )

    stage = destination.parent / (
        f".{destination.name}_sv_restore_{restore_id}"
    )

    old = destination.parent / (
        f".{destination.name}_sv_old_{restore_id}"
    )

    destination.parent.mkdir(parents=True, exist_ok=True)

    old_moved = False
    new_installed = False
    safety_created = False

    try:
        # 5. Preserve the current destination before replacement.
        if destination.exists() and any(destination.iterdir()):
            safety_snapshot.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            shutil.copytree(destination, safety_snapshot)
            safety_created = True

        # 6. Prepare restored files in a temporary folder.
        shutil.copytree(snapshot, stage)

        # 7. Move current destination aside.
        if destination.exists():
            destination.rename(old)
            old_moved = True

        # 8. Install the selected backup.
        stage.rename(destination)
        new_installed = True

        # 9. Register the safety snapshot.
        safety_record = None

        if safety_created:
            safety_record = {
                "backup_id": restore_id,
                "game_name": f"{game_name}_Before_Restore",
                "original_directory": str(destination),
                "backup_location": str(destination),
                "live_destination": str(destination),
                "snapshot_location": str(safety_snapshot.resolve()),
                "timestamp": timestamp
            }

            add_backup(safety_record)

        # 10. Remove the temporary old destination.
        if old.exists():
            shutil.rmtree(old)

        return {
            "status": "success",
            "game_name": game_name,
            "restored_to": str(destination),
            "safety_snapshot": (
                str(safety_snapshot)
                if safety_created else None
            )
        }

    except Exception:
        # Roll back if anything goes wrong.
        if new_installed and destination.exists():
            shutil.rmtree(destination, ignore_errors=True)

        if old_moved and old.exists():
            old.rename(destination)

        if stage.exists():
            shutil.rmtree(stage, ignore_errors=True)

        if safety_created and safety_snapshot.exists():
            shutil.rmtree(safety_snapshot, ignore_errors=True)

        raise
        