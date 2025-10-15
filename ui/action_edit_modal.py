from abc import abstractmethod
from pathlib import Path
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QDialog,
    QMessageBox,
    QLineEdit,
)
from PyQt6.QtGui import QIcon

from record.action import Action
from ui.resources import Resources


class ActionEditModal(QDialog):

    def __init__(
        self,
        window_title: str,
    ):
        super().__init__()
        self._window_title = window_title
        self.setModal(True)
        self.setWindowFlag(Qt.WindowType.MSWindowsFixedSizeDialogHint)
        self._loaded_action = None

        icon_file = Resources.get_resource(file=Path("icon.ico"))
        if icon_file:
            self.setWindowIcon(QIcon(icon_file.as_posix()))

    @abstractmethod
    def clear(self) -> str:
        raise NotImplementedError()

    @abstractmethod
    def load_action(self, action: Action) -> str:
        raise NotImplementedError()

    @abstractmethod
    def get_error(self) -> str:
        raise NotImplementedError()

    @abstractmethod
    def get_action(self) -> Action:
        raise NotImplementedError()

    @staticmethod
    def _get_ms_from_line_edit(line_edit: QLineEdit) -> int:
        delay_ms_text = line_edit.text()
        if delay_ms_text == "" or delay_ms_text.isnumeric() == False:
            return 0
        else:
            return int(delay_ms_text)

    def _add(self):
        error = self.get_error()
        if len(error) == 0:
            self.accept()
        else:
            QMessageBox.critical(
                self,
                "",
                error,
                QMessageBox.StandardButton.Ok,
            )

    def _cancel(self):
        self.reject()
