
from Core.restore import restore_backup

BACKUP_ID = "f5e0b5a64c"

try:
    result = restore_backup(BACKUP_ID)

    print("\nRESTORE SUCCESSFUL!")
    print(result)

except Exception as error:
    print("\nRESTORE FAILED!")
    print(error)
