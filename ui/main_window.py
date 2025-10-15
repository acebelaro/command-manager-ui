from pathlib import Path
from typing import Dict, List
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import QWidget, QMainWindow, QDialog

from record.action import DEFAULT_DELAY_MS, Action, ActionRunner, ActionType
from record.action_file_reader_writer import (
    ACTION_FILE_EXTENSION,
    ActionFileData,
    ActionFileReaderWriter,
)
from record.action_record_runner import ActionRecordRunner
from record.mouse_click_action import MouseClickAction
from record.stop_script_action import StopScriptAction
from record.variable_manager import VariableManager
from ui.action_edit_modal import ActionEditModal
from ui.action_record_table import ActionRecordTable
from ui.check_image_edit_modal import CheckImageEditModal
from ui.delay_edit_modal import DelayEdit
from ui.message_window import MessageWindow
from ui.loop_edit_modal import LoopEdit
from ui.mouse_move_edit_modal import MouseMoveEdit
from ui.qt.main_window import Ui_MainWindow
from ui.key_press_edit_modal import KeyPressEditModal
from ui.mouse_click_edit_modal import MouseClickEdit
from ui.resources import Resources
from ui.save_load_control import LoadFileResult, SaveLoadControl
from ui.script_play_edit_modal import ScriptPlayEdit
from ui.variable_check_edit_modal import VariableCheckEdit
from ui.variable_set_edit_modal import VariableSetEdit

WINDOW_TITLE = "Ran Auto"


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self._ui = Ui_MainWindow()
        self._ui.setupUi(self)

        self._key_press_edit_modal = KeyPressEditModal()
        self._mouse_click_edit = MouseClickEdit()
        self._mouse_move_edit = MouseMoveEdit()
        self._check_image_edit = CheckImageEditModal()
        self._check_image_else_edit = DelayEdit(window_title="Check Image Else")
        self._check_image_end_edit = DelayEdit(window_title="Check Image End")
        self._script_play_edit = ScriptPlayEdit(script_runner=self._script_runner)
        self._loop_edit = LoopEdit()
        self._loop_end_edit = DelayEdit(window_title="Loop End")
        self._variable_set_edit = VariableSetEdit()
        self._check_variable_edit = VariableCheckEdit()
        self._check_variable_else_edit = DelayEdit(window_title="Variable Check Else")
        self._check_variable_end_edit = DelayEdit(window_title="Variable Check End")

        icon_file = Resources.get_resource(file=Path("icon.ico"))
        if icon_file:
            self.setWindowIcon(QIcon(icon_file.as_posix()))

        self._save_load_control = SaveLoadControl(
            window=self,
            title=WINDOW_TITLE,
            name="action file",
            filter="" f"Action Files (*{ACTION_FILE_EXTENSION})",
            clear=self._clear_actions,
            load_file=self._load_action_file,
            save_file=self._save_action_file,
            before_save_check=self._are_there_actions,
            before_load_check=self._before_load_check,
        )

        action_modal_map: Dict[ActionType, ActionEditModal] = {}
        action_modal_map[ActionType.KEY_PRESS] = self._key_press_edit_modal
        action_modal_map[ActionType.MOUSE_CLICK] = self._mouse_click_edit
        action_modal_map[ActionType.MOUSE_MOVE] = self._mouse_move_edit
        action_modal_map[ActionType.CHECK_IMAGE] = self._check_image_edit
        action_modal_map[ActionType.CHECK_IMAGE_ELSE] = self._check_image_else_edit
        action_modal_map[ActionType.CHECK_IMAGE_END] = self._check_image_end_edit
        action_modal_map[ActionType.SCRIPT_PLAY] = self._script_play_edit
        action_modal_map[ActionType.LOOP] = self._loop_edit
        action_modal_map[ActionType.LOOP_END] = self._loop_end_edit
        action_modal_map[ActionType.VARIABLE_SET] = self._variable_set_edit
        action_modal_map[ActionType.CHECK_VARIABLE] = self._check_variable_edit
        action_modal_map[ActionType.CHECK_VARIABLE_ELSE] = (
            self._check_variable_else_edit
        )
        action_modal_map[ActionType.CHECK_VARIABLE_END] = self._check_variable_end_edit

        self._action_record_table = ActionRecordTable(
            table=self._ui.scrollAreaWidgetContents,
            action_modal_map=action_modal_map,
            updated=self._save_load_control.set_as_dirty,
        )
        self._action_record_runner = ActionRecordRunner(
            variable_manager=VariableManager()
        )

        self.setWindowTitle(WINDOW_TITLE)
        flags = (
            Qt.WindowType.Window
            | Qt.WindowType.CustomizeWindowHint
            | Qt.WindowType.WindowTitleHint
            | Qt.WindowType.WindowCloseButtonHint
        )
        self.setWindowFlags(flags)

        self._ui.actionNew.triggered.connect(self._save_load_control.new)
        self._ui.actionSave.triggered.connect(self._save_load_control.save)
        self._ui.actionSaveAs.triggered.connect(self._save_load_control.save_as)
        self._ui.actionLoad.triggered.connect(self._save_load_control.load)
        self._ui.actionExit.triggered.connect(self._exit)
        self._ui.actionClear.triggered.connect(self._clear_actions)

        self._ui.btnRun.clicked.connect(self._run)
        self._ui.btnAddActionKeyPress.clicked.connect(self._add_action_key_press)
        self._ui.btnAddActionMouseClick.clicked.connect(self._add_action_mouse_click)
        self._ui.btnAddActionMouseMove.clicked.connect(self._add_action_mouse_move)
        self._ui.btnAddActionCheckImage.clicked.connect(self._add_action_check_image)
        self._ui.btnAddScriptPlayAction.clicked.connect(self._add_script_play)
        self._ui.btnAddActionLoop.clicked.connect(self._add_action_loop)
        self._ui.btnAddStopScriptAction.clicked.connect(self._add_stop_script)
        self._ui.btnAddSetVariableAction.clicked.connect(self._add_set_variable)
        self._ui.btnAddCheckVariableAction.clicked.connect(self._add_check_variable)

        self._action_record_runner.show_error.connect(self._show_error)

        self._controls: List[QWidget] = []
        self._controls.append(self._ui.checkLoopAll)
        self._controls.append(self._ui.scrollAreaActionList)
        self._controls.append(self._ui.btnAddActionKeyPress)
        self._controls.append(self._ui.btnAddActionMouseClick)
        self._controls.append(self._ui.btnAddActionMouseMove)
        self._controls.append(self._ui.btnAddActionLoop)
        self._controls.append(self._ui.btnAddActionCheckImage)
        self._controls.append(self._ui.btnAddScriptPlayAction)
        self._controls.append(self._ui.btnAddStopScriptAction)
        self._controls.append(self._ui.btnAddSetVariableAction)
        self._controls.append(self._ui.btnAddCheckVariableAction)

        self._script_action_cache: Dict[str, List[Action]] = {}

    def closeEvent(self, event):

        if self._save_load_control.current_file and self._save_load_control.is_dirty:
            if MessageWindow.confirm(f"Discard changes?") == False:
                event.ignore()
                return
        elif (
            self._save_load_control.current_file is None
            and len(self._action_record_table.actions) > 0
        ):
            if MessageWindow.confirm(f"Discard actions?") == False:
                event.ignore()
                return

        if self._action_record_runner.is_running():
            self._action_record_runner.stop()

    def _are_there_actions(self) -> bool:
        return len(self._action_record_table.actions) > 0

    def _before_load_check(self) -> bool:
        return self._action_record_runner.is_running() == False

    def _load_action_file(self, action_file: Path) -> LoadFileResult:
        is_success = False
        is_dirty = False
        action_file_data = self._read_action_file(action_file=action_file)
        if action_file_data:
            self._action_record_table.clear()
            self._action_record_table.set_actions(actions=action_file_data.actions)
            print(f"Loaded actions {len(action_file_data.actions)}")
            is_success = True
            if len(action_file_data.errors) > 0:
                is_dirty = True
        return LoadFileResult(
            is_success=is_success,
            is_dirty=is_dirty,
        )

    def _save_action_file(self, action_file: Path) -> bool:
        actions = self._action_record_table.actions
        action_file_data = ActionFileData(
            actions=actions,
        )
        ActionFileReaderWriter.write_action_file(
            action_file_data=action_file_data,
            action_file=action_file,
        )
        return True

    def _script_runner(self, script: Path, runner: ActionRunner):
        actions = []
        script_cache = script.as_posix()
        if script_cache in self._script_action_cache:
            actions = self._script_action_cache[script_cache]
        else:
            action_file_data = self._read_action_file(action_file=script)
            if action_file_data:
                actions = action_file_data.actions
                self._script_action_cache[script_cache] = actions
            else:
                runner.stop_run()
        ActionRecordRunner.execute_actions(actions=actions, runner=runner)

    def _read_action_file(self, action_file: Path) -> ActionFileData:
        action_file_data = None
        try:
            action_file_data = ActionFileReaderWriter.read_action_file(
                action_file=action_file,
                script_runner=self._script_runner,
            )
            action_file_data
        except:
            MessageWindow.show_error(
                f"Error in reading action file '{action_file.as_posix()}'"
            )
        return action_file_data

    def _exit(self):
        self.close()

    def _run(self):
        if not self._action_record_runner.is_running():
            actions = self._action_record_table.actions
            if len(actions) > 0:
                loop = self._ui.checkLoopAll.isChecked()
                self._script_action_cache = {}
                if self._action_record_runner.execute_actions_in_thread(
                    actions=actions,
                    loop=loop,
                    run_completed_callback=self._on_run_completed,
                ):
                    self._set_controls_enabled(enabled=False)
                    self._ui.btnRun.setText("STOP")
        else:
            self._action_record_runner.stop()
            self._on_run_completed()

    def _show_error(self, error: str):
        MessageWindow.show_error(error)

    def _on_run_completed(self):
        self._ui.btnRun.setText("RUN")
        self._set_controls_enabled(enabled=True)
        self._script_action_cache = {}

    def _add_action_key_press(self):
        self._key_press_edit_modal.clear()
        result = self._key_press_edit_modal.exec()

        if result == QDialog.DialogCode.Accepted:
            action = self._key_press_edit_modal.get_action()
            self._action_record_table.add_action(action=action)

    def _add_action_mouse_click(self):
        action = MouseClickAction(id="", delay_ms=DEFAULT_DELAY_MS)
        self._action_record_table.add_action(action=action)

    def _add_action_mouse_move(self):
        self._mouse_move_edit.clear()
        result = self._mouse_move_edit.exec()

        if result == QDialog.DialogCode.Accepted:
            action = self._mouse_move_edit.get_action()
            self._action_record_table.add_action(action=action)

    def _add_action_check_image(self):
        self._check_image_edit.clear()
        result = self._check_image_edit.exec()

        if result == QDialog.DialogCode.Accepted:
            action = self._check_image_edit.get_action()
            if action:
                self._action_record_table.add_action(action=action)

    def _add_script_play(self):
        self._script_play_edit.clear()
        result = self._script_play_edit.exec()

        if result == QDialog.DialogCode.Accepted:
            action = self._script_play_edit.get_action()
            if action:
                self._action_record_table.add_action(action=action)

    def _add_action_loop(self):
        self._loop_edit.clear()
        result = self._loop_edit.exec()

        if result == QDialog.DialogCode.Accepted:
            action = self._loop_edit.get_action()
            if action:
                self._action_record_table.add_action(action=action)

    def _add_stop_script(self):
        action = StopScriptAction(
            id="",
            delay_ms=DEFAULT_DELAY_MS,
        )
        self._action_record_table.add_action(action=action)

    def _add_set_variable(self):
        self._variable_set_edit.clear()
        result = self._variable_set_edit.exec()

        if result == QDialog.DialogCode.Accepted:
            action = self._variable_set_edit.get_action()
            if action:
                self._action_record_table.add_action(action=action)

    def _add_check_variable(self):
        self._check_variable_edit.clear()
        result = self._check_variable_edit.exec()

        if result == QDialog.DialogCode.Accepted:
            action = self._check_variable_edit.get_action()
            if action:
                self._action_record_table.add_action(action=action)

    def _set_controls_enabled(self, enabled: bool):
        for button in self._controls:
            button.setEnabled(enabled)

    def _clear_actions(self):
        if self._save_load_control.current_file and self._save_load_control.is_dirty:
            # confirm for discarding current data
            if MessageWindow.confirm(f"Discard current actions?") == False:
                return
        self._action_record_table.clear()
