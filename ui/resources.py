import os
from pathlib import Path
import sys


def resource_path(relative_path):
    """Get absolute path to resource, works for dev and PyInstaller"""
    if hasattr(sys, "_MEIPASS"):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.abspath("."), relative_path)


class Resources:

    _resource_path: Path = None

    @staticmethod
    def get_resource(file: Path) -> Path:
        res = None
        if Resources._resource_path == None:
            if hasattr(sys, "_MEIPASS"):
                Resources._resource_path = Path(sys._MEIPASS)
            else:
                Resources._resource_path = Path(os.getcwd())
        if Resources._resource_path:
            res = Resources._resource_path.joinpath(file.as_posix())
        return res
