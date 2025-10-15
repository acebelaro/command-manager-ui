import os
from pathlib import Path
from typing import Callable, NamedTuple

from PyQt6.QtWidgets import QMainWindow, QFileDialog

from ui.message_window import MessageWindow


class LoadFileResult(NamedTuple):
    is_success: bool
    is_dirty: bool


class SaveLoadControl:

    def __init__(
        self,
        window: QMainWindow,
        title: str,
        name: str,
        filter: str,
        clear: Callable[[Path], bool],
        load_file: Callable[[Path], LoadFileResult],
        save_file: Callable[[Path], bool],
        before_save_check: Callable[[], bool],
        before_load_check: Callable[[], bool],
    ):
        self._window = window
        self._title = title
        self._name = name
        self._filter = filter
        self._clear = clear
        self._load_file = load_file
        self._save_file = save_file
        self._before_save_check = before_save_check
        self._before_load_check = before_load_check
        self._current_file: Path = None

        self._is_dirty = False

    @property
    def current_file(self) -> Path:
        return self._current_file

    @property
    def is_dirty(self) -> bool:
        return self._is_dirty

    def new(self):
        if self._before_load_check():
            if self._current_file and self._is_dirty:
                # confirm for discarding current data
                if MessageWindow.confirm(f"Discard current {self._name}?") == False:
                    return
        self._current_file = None
        self._set_as_clean()
        self._clear()

    def save(self):
        if self._current_file:
            self._save_file(self._current_file)
            self._set_as_clean()
        else:
            self.save_as()

    def save_as(self):
        if self._before_save_check():
            initial_directory = self._get_initial_directory()
            file_path, _ = QFileDialog.getSaveFileName(
                self._window,
                "Save action file",
                initial_directory,
                self._filter,
            )
            if file_path:
                file_path = Path(file_path)
                if self._save_file(file_path):
                    self._current_file = file_path
                    self._set_as_clean()

    def load(self):
        if self._before_load_check():
            if self._current_file and self._is_dirty:
                # confirm for discarding current data
                if MessageWindow.confirm(f"Discard current {self._name}?") == False:
                    return
            initial_directory = self._get_initial_directory()
            file_path, _ = QFileDialog.getOpenFileName(
                self._window,
                f"Save {self._name}",
                initial_directory,
                self._filter,
            )
            if file_path:
                file_path = Path(file_path)
                load_result = self._load_file(file_path)
                if load_result.is_success:
                    self._current_file = file_path
                    if load_result.is_dirty:
                        self.set_as_dirty()
                    else:
                        self._set_as_clean()

    def set_as_dirty(self):
        if self._current_file:
            self._is_dirty = True
            self._window.setWindowTitle(
                f"{self._title} - {self._current_file.as_posix()}*"
            )

    def _get_initial_directory(self) -> str:
        initial_directory = os.getcwd()
        if self._current_file:
            initial_directory = self._current_file.parent.as_posix()
        return initial_directory

    def _set_as_clean(self):
        self._is_dirty = False
        if self._current_file:
            self._window.setWindowTitle(
                f"{self._title} - {self._current_file.as_posix()}"
            )
        else:
            self._window.setWindowTitle(self._title)
