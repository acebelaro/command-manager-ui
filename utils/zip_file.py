from typing import List
import zipfile
from pathlib import Path


def zip_files(zip_filename: Path, files_to_zip: List[Path]):
    with zipfile.ZipFile(zip_filename.as_posix(), "w") as zipf:
        for file in files_to_zip:
            if file.exists() and file.is_file():
                zipf.write(file, arcname=file.name)
                print(f"Adding file in zip '{file.as_posix()}'")
            else:
                print(f"Warning: {file} does not exist or is not a file.")


def unzip_file(zip_file_path: Path, dest_dir: Path):

    # Create destination directory if it doesn't exist
    dest_dir.mkdir(parents=True, exist_ok=True)

    # Unzip the file
    with zipfile.ZipFile(zip_file_path.as_posix(), "r") as zip_ref:
        zip_ref.extractall(dest_dir)
    print(f"Extracted {zip_file_path.name} to {dest_dir}")
