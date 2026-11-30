
from Core.backup import create_backup
from pathlib import Path

# Create sample game save files
test_folder = Path("test_saves")
test_folder.mkdir(exist_ok=True)

(test_folder / "save1.dat").write_text("Test game save data")
(test_folder / "settings.ini").write_text("resolution=1920x1080")

# Create a backup
result = create_backup("TestGame", test_folder)

print("\nBACKUP SUCCESSFUL!")
print(result)
