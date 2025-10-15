from PyQt6.QtGui import QIntValidator
from record.action import DEFAULT_DELAY_MS
from record.loop_action import LoopAction, LoopEndAction, LoopType, LoopWhile
from record.variable_manager import VariableCheck
from ui.action_edit_modal import ActionEditModal
from ui.qt.loop import Ui_LoopEditModal
from ui.variable_check_combo import VariableCheckCombo

DEFAULT_LOOP_TIMEOUT_MS = 1000


class LoopEdit(ActionEditModal):
    def __init__(
        self,
    ):
        super().__init__(window_title="Loop")

        self._ui = Ui_LoopEditModal()
        self._ui.setupUi(self)

        self._variable_check_combo = VariableCheckCombo(
            combo=self._ui.comboWhileCompare
        )

        self._ui.editDelay.setText(f"{DEFAULT_DELAY_MS}")
        self._ui.btnOK.clicked.connect(self._add)
        self._ui.btnCancel.clicked.connect(self._cancel)

        self._ui.editDelay.setValidator(QIntValidator())  # Only allow integers
        self._ui.editTimeOut.setValidator(
            QIntValidator(100, 10000)
        )  # Only allow integers

        self._ui.radioLoopCount.clicked.connect(self._loop_count_selected)
        self._ui.radioLoopTime.clicked.connect(self._time_out_selected)
        self._ui.radioWhile.clicked.connect(self._while_selected)
        self._ui.radioInfinite.clicked.connect(self._infinite_selected)

        self.setWindowTitle(self._window_title)

    @property
    def _loop_type(self) -> LoopType:
        if self._ui.radioInfinite.isChecked():
            return LoopType.INFINITE
        elif self._ui.radioLoopCount.isChecked():
            return LoopType.COUNT
        if self._ui.radioWhile.isChecked():
            return LoopType.WHILE
        else:
            return LoopType.TIME

    @_loop_type.setter
    def _loop_type(self, value: LoopType):
        if value == LoopType.COUNT:
            self._ui.radioLoopTime.setChecked(False)
            self._ui.radioWhile.setChecked(False)
            self._ui.radioInfinite.setChecked(False)
            self._ui.radioLoopCount.setChecked(True)
            self._ui.grpLoopCount.setEnabled(True)
            self._ui.grpTimeOut.setEnabled(False)
            self._ui.grpWhile.setEnabled(False)
            self._ui.grpInfinite.setEnabled(False)
        elif value == LoopType.TIME:
            self._ui.radioLoopCount.setChecked(False)
            self._ui.radioWhile.setChecked(False)
            self._ui.radioInfinite.setChecked(False)
            self._ui.radioLoopTime.setChecked(True)
            self._ui.grpLoopCount.setEnabled(False)
            self._ui.grpTimeOut.setEnabled(True)
            self._ui.grpWhile.setEnabled(False)
            self._ui.grpInfinite.setEnabled(False)
        elif value == LoopType.WHILE:
            self._ui.radioInfinite.setChecked(False)
            self._ui.radioLoopCount.setChecked(False)
            self._ui.radioLoopTime.setChecked(False)
            self._ui.radioWhile.setChecked(True)
            self._ui.grpLoopCount.setEnabled(False)
            self._ui.grpTimeOut.setEnabled(False)
            self._ui.grpWhile.setEnabled(True)
            self._ui.grpInfinite.setEnabled(False)
        elif value == LoopType.INFINITE:
            self._ui.radioLoopCount.setChecked(False)
            self._ui.radioWhile.setChecked(False)
            self._ui.radioLoopTime.setChecked(False)
            self._ui.radioInfinite.setChecked(True)
            self._ui.grpLoopCount.setEnabled(False)
            self._ui.grpTimeOut.setEnabled(False)
            self._ui.grpWhile.setEnabled(False)
            self._ui.grpInfinite.setEnabled(True)

    def clear(self) -> str:
        self._loaded_action = None
        self._loop_type = LoopType.COUNT
        self._ui.spinLoop.setValue(1)
        self._ui.editDelay.setText(f"{DEFAULT_DELAY_MS}")
        self._ui.editTimeOut.setText(f"{DEFAULT_LOOP_TIMEOUT_MS}")
        self._ui.editWhileVariable.setText("")
        self._variable_check_combo.current_check = VariableCheck.EQUAL
        self._ui.editWhileValue.setText("")

    def load_action(self, action: LoopAction) -> str:
        self.clear()
        self._loaded_action = action
        self._loop_type = action.loop_type
        self._ui.spinLoop.setValue(self._loaded_action.loop_count)
        self._ui.editDelay.setText(f"{action.delay_ms}")
        self._ui.editTimeOut.setText(f"{action.time_out_ms}")
        if action.while_var:
            self._ui.editWhileVariable.setText(action.while_var.variable_name)
            self._variable_check_combo.current_check = action.while_var.check
            self._ui.editWhileValue.setText(action.while_var.variable_value)

    def get_action(self) -> LoopAction:
        loop_count = self._ui.spinLoop.value()

        time_out_ms_text = self._ui.editTimeOut.text()
        if time_out_ms_text == "":
            time_out_ms_text = "0"

        time_out_ms = int(time_out_ms_text)

        while_var = LoopWhile(
            variable_name=self._ui.editWhileVariable.text(),
            check=self._variable_check_combo.current_check,
            variable_value=self._ui.editWhileValue.text(),
        )

        delay_ms = ActionEditModal._get_ms_from_line_edit(
            line_edit=self._ui.editDelay
        )

        if self._loaded_action:
            self._loaded_action.loop_type = self._loop_type
            self._loaded_action.loop_count = loop_count
            self._loaded_action.time_out_ms = time_out_ms
            self._loaded_action.while_var = while_var
            self._loaded_action.delay_ms = delay_ms
            return self._loaded_action
        else:
            loop_action = LoopAction(
                id="",
                loop_type=self._loop_type,
                loop_count=loop_count,
                time_out_ms=time_out_ms,
                while_var=while_var,
                delay_ms=delay_ms,
            )
            loop_end = LoopEndAction(
                id="",
                delay_ms=delay_ms,
            )
            loop_action.add_sub_action(sub_action=loop_end)

            return loop_action

    def get_error(self):
        error = ""
        loop_count = self._ui.spinLoop.value()
        if self._loop_type == LoopType.COUNT:
            if loop_count <= 0:
                error = "Loop count should be more than 1"
        elif self._loop_type == LoopType.WHILE:
            if self._ui.editWhileVariable.text() == "":
                error = "Variable not set"
            elif self._ui.editWhileValue.text() == "":
                error = "Value not set"
        return error

    def _loop_count_selected(self):
        self._loop_type = LoopType.COUNT

    def _time_out_selected(self):
        self._loop_type = LoopType.TIME

    def _while_selected(self):
        self._loop_type = LoopType.WHILE

    def _infinite_selected(self):
        self._loop_type = LoopType.INFINITE
