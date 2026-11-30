
import shutil
import uuid
from pathlib import Path
from datetime import datetime

from Core.metadata import add_backup


PROJECT_ROOT = Path(__file__).resolve().parent.parent
BACKUP_ROOT = PROJECT_ROOT / "backups"


def create_backup(game_name, save_directory):
    source = Path(save_directory).expanduser()

    if not source.exists() or not source.is_dir():
        raise FileNotFoundError("The selected save directory does not exist.")

    if not any(source.iterdir()):
        raise ValueError("The selected save directory is empty.")

    backup_id = uuid.uuid4().hex[:10]
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

    destination = BACKUP_ROOT / game_name / f"{timestamp}_{backup_id}"

    destination.parent.mkdir(parents=True, exist_ok=True)

    shutil.copytree(source, destination)

    record = {
        "backup_id": backup_id,
        "game_name": game_name,
        "original_directory": str(source.resolve()),
        "backup_location": str(destination.resolve()),
        "timestamp": timestamp
    }

    try:
        add_backup(record)
    except Exception:
        shutil.rmtree(destination)
        raise

    return record
