
import re
import shutil
import uuid
from pathlib import Path
from datetime import datetime

from Core.metadata import add_backup


PROJECT_ROOT = Path(__file__).resolve().parent.parent
SNAPSHOT_ROOT = PROJECT_ROOT / "Data" / "BackupHistory"


def _paths_overlap(path_a, path_b):
    """Check whether either path contains the other."""
    return (
        path_a == path_b
        or path_a.is_relative_to(path_b)
        or path_b.is_relative_to(path_a)
    )


def create_backup(game_name, source_directory, destination_directory):
    """
    Create a timestamped private snapshot and replace the live
    destination with the source folder's contents.
    """

    # Validate backup name.
    game_name = game_name.strip()

    if not game_name:
        raise ValueError("Enter a name for this backup.")

    safe_name = re.sub(
        r'[<>:"/\\|?*]',
        "_",
        game_name
    ).strip(" .")

    if not safe_name:
        raise ValueError("The backup name is not valid.")

    # Resolve paths.
    source = Path(source_directory).expanduser().resolve()
    destination = Path(destination_directory).expanduser().resolve()
    snapshot_root = SNAPSHOT_ROOT.resolve()

    # Validate source.
    if not source.exists() or not source.is_dir():
        raise FileNotFoundError(
            "The source folder does not exist or is not a folder."
        )

    if not any(source.iterdir()):
        raise ValueError("The source folder is empty.")

    # Prevent source and destination overlap.
    if _paths_overlap(source, destination):
        raise ValueError(
            "Source and destination must be separate folders."
        )

    # Prevent backup operations from interfering with SV's own data.
    if (
        _paths_overlap(source, snapshot_root)
        or _paths_overlap(destination, snapshot_root)
    ):
        raise ValueError(
            "Source and destination cannot overlap SaveVault's backup history."
        )

    # Generate backup identity.
    backup_id = uuid.uuid4().hex[:10]
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

    # Private timestamped snapshot.
    snapshot = (
        SNAPSHOT_ROOT
        / safe_name
        / f"{timestamp}_{backup_id}"
    )

    # Temporary folders beside the live destination.
    stage = destination.parent / (
        f".{destination.name}_sv_stage_{backup_id}"
    )

    old = destination.parent / (
        f".{destination.name}_sv_old_{backup_id}"
    )

    destination.parent.mkdir(parents=True, exist_ok=True)
    snapshot.parent.mkdir(parents=True, exist_ok=True)

    old_moved = False
    new_installed = False

    try:
        # 1. Preserve an independent snapshot.
        shutil.copytree(source, snapshot)

        # 2. Prepare the new live destination.
        shutil.copytree(snapshot, stage)

        # 3. Move the existing destination aside.
        if destination.exists():
            if not destination.is_dir():
                raise NotADirectoryError(
                    "Destination exists but is not a folder."
                )

            destination.rename(old)
            old_moved = True

        # 4. Install the new files.
        stage.rename(destination)
        new_installed = True

        # 5. Register the backup.
        record = {
            "backup_id": backup_id,
            "game_name": game_name,
            "original_directory": str(source),
            "backup_location": str(destination),
            "live_destination": str(destination),
            "snapshot_location": str(snapshot.resolve()),
            "timestamp": timestamp
        }

        add_backup(record)

        # 6. Remove temporary copy of the previous live destination.
        if old.exists():
            shutil.rmtree(old, ignore_errors=True)

        return record

    except Exception:
        # Roll back the live destination if anything fails.
        if new_installed and destination.exists():
            shutil.rmtree(destination, ignore_errors=True)

        if old_moved and old.exists():
            old.rename(destination)

        # Remove incomplete temporary files.
        if stage.exists():
            shutil.rmtree(stage, ignore_errors=True)

        # Remove the incomplete snapshot.
        if snapshot.exists():
            shutil.rmtree(snapshot, ignore_errors=True)

        raise


# Compatibility name for the existing app.py function call.
create_real_backup = create_backup
