
from Core.manager import (
    list_backups,
    list_game_backups,
    get_backup_details
)

print("\nALL BACKUPS:")
print(list_backups())

print("\nTESTGAME BACKUPS:")
print(list_game_backups("TestGame"))

print("\nBACKUP DETAILS:")
print(get_backup_details("f5e0b5a64c"))
