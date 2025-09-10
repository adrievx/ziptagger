import os
import sys
import zipfile
import py7zr
import rarfile
import datetime
from pathlib import Path

def get_latest_datetime_from_zip(path):
    with zipfile.ZipFile(path, 'r') as zf:
        latest = max((datetime.datetime(*info.date_time) for info in zf.infolist()), default=None)
        return latest

def get_latest_datetime_from_7z(path):
    with py7zr.SevenZipFile(path, mode='r') as archive:
        file_list = archive.list()
        latest = max(
            (item.creationtime for item in file_list if item.creationtime and not item.is_directory),
            default=None
        )
        return latest

def get_latest_datetime_from_rar(path):
    with rarfile.RarFile(path) as rf:
        latest = max((info.date_time for info in rf.infolist() if info.date_time), default=None)
        return datetime.datetime(*latest) if latest else None

def set_file_modification_time(path, new_datetime):
    if new_datetime:
        mod_time = new_datetime.timestamp()
        os.utime(path, (mod_time, mod_time))
        print(f"Set '{path}' modified time to {new_datetime}")
    else:
        print(f"Could not determine latest time for '{path}'.")

def process_archive(path):
    ext = Path(path).suffix.lower()
    if ext == '.zip':
        latest = get_latest_datetime_from_zip(path)
    elif ext == '.7z':
        latest = get_latest_datetime_from_7z(path)
    elif ext == '.rar':
        latest = get_latest_datetime_from_rar(path)
    else:
        print(f"Unsupported file format: {ext}")
        return
    set_file_modification_time(path, latest)

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python ziptagger.py <archive_path>")
    else:
        archive_path = sys.argv[1]
        if not os.path.isfile(archive_path):
            print(f"File not found: {archive_path}")
        else:
            process_archive(archive_path)
