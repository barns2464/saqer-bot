"""
Saqer Bot Backup System
Developed by Abu Waad - Haitham Saleh Sarhan
"""

import os
import shutil
from datetime import datetime

from settings import BACKUP_FOLDER

# ==========================================
# Files To Backup
# ==========================================

BACKUP_FILES = [
    "users.json",
    "groups.json",
    "admins.json",
    "banned.json",
    "logs.json",
    "settings.json"
]

# ==========================================
# Create Backup Folder
# ==========================================

def create_backup_folder():

    if not os.path.exists(BACKUP_FOLDER):
        os.makedirs(BACKUP_FOLDER)

# ==========================================
# Create Backup
# ==========================================

def create_backup():

    create_backup_folder()

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S"
    )

    backup_dir = os.path.join(
        BACKUP_FOLDER,
        timestamp
    )

    os.makedirs(
        backup_dir,
        exist_ok=True
    )

    copied = 0

    for file_name in BACKUP_FILES:

        if os.path.exists(file_name):

            shutil.copy2(
                file_name,
                os.path.join(
                    backup_dir,
                    file_name
                )
            )

            copied += 1

    return {
        "success": True,
        "backup_dir": backup_dir,
        "files": copied
    }

# ==========================================
# List Backups
# ==========================================

def list_backups():

    create_backup_folder()

    return sorted(
        os.listdir(BACKUP_FOLDER),
        reverse=True
    )

# ==========================================
# Delete Backup
# ==========================================

def delete_backup(folder_name):

    backup_path = os.path.join(
        BACKUP_FOLDER,
        folder_name
    )

    if not os.path.exists(backup_path):
        return False

    shutil.rmtree(backup_path)

    return True

# ==========================================
# Restore Backup
# ==========================================

def restore_backup(folder_name):

    backup_path = os.path.join(
        BACKUP_FOLDER,
        folder_name
    )

    if not os.path.exists(backup_path):
        return False

    for file_name in BACKUP_FILES:

        source_file = os.path.join(
            backup_path,
            file_name
        )

        if os.path.exists(source_file):

            shutil.copy2(
                source_file,
                file_name
            )

    return True

