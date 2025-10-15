import os
from pathlib import Path
from typing import Callable
from PyQt6.QtGui import QIntValidator
from PyQt6.QtWidgets import QFileDialog
from record.action import DEFAULT_DELAY_MS, ActionRunner
from record.action_file_reader_writer import ACTION_FILE_EXTENSION
from record.script_play_action import ScriptPlayAction
from ui.action_edit_modal import ActionEditModal
from ui.qt.script_play import Ui_ScriptPlayEditModal


class ScriptPlayEdit(ActionEditModal):
    def __init__(
        self,
        script_runner: Callable[[Path, ActionRunner], None],
    ):
        super().__init__(window_title="Play Another Script")

        self._script_runner = script_runner
        self._ui = Ui_ScriptPlayEditModal()
        self._ui.setupUi(self)

        self._ui.editDelay.setText(f"{DEFAULT_DELAY_MS}")
        self._ui.btnBrowseWorkingDirectory.clicked.connect(self._browse_script)
        self._ui.btnOK.clicked.connect(self._add)
        self._ui.btnCancel.clicked.connect(self._cancel)

        self._ui.editDelay.setValidator(QIntValidator())  # Only allow integers

        self.setWindowTitle(self._window_title)

    def clear(self) -> str:
        self._loaded_action = None
        self._ui.editScript.setText("")
        self._ui.editDelay.setText(f"{DEFAULT_DELAY_MS}")

    def load_action(self, action: ScriptPlayAction) -> str:
        self._loaded_action = action
        script = ""
        if action and action.script:
            script = action.script.as_posix()
        self._ui.editScript.setText(script)
        self._ui.editDelay.setText(f"{action.delay_ms}")

    def get_action(self):
        script = None
        script_value = self._ui.editScript.text()
        if script_value != "":
            script = Path(script_value)
            if not script.exists():
                script = None
        delay_ms = ActionEditModal._get_ms_from_line_edit(
            line_edit=self._ui.editDelay
        )
        if self._loaded_action:
            self._loaded_action.script = script
            self._loaded_action.delay_ms = delay_ms
            return self._loaded_action
        else:
            return ScriptPlayAction(
                id="",
                script=script,
                script_runner=self._script_runner,
                delay_ms=delay_ms,
            )

    def get_error(self):
        error = ""
        script = self._ui.editScript.text()
        if script == "" or Path(script).exists() == False:
            error = "Set valid script"
        return error

    def _browse_script(self):
        directory = os.getcwd()
        if self._loaded_action and self._loaded_action.script:
            directory = self._loaded_action.script.parent.as_posix()
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select action file",
            directory,
            f"Action Files (*{ACTION_FILE_EXTENSION})",
        )
        if file_path:
            self._ui.editScript.setText(file_path)
