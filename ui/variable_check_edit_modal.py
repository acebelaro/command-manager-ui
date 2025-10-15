from record.action import DEFAULT_DELAY_MS
from record.variable_check_action import (
    CheckVariableActionElse,
    CheckVariableActionEnd,
    VariableCheck,
    VariableCheckAction,
)
from ui.action_edit_modal import ActionEditModal
from ui.qt.check_variable import Ui_VariableCheckEditModal
from ui.variable_check_combo import VariableCheckCombo


class VariableCheckEdit(ActionEditModal):
    def __init__(self):
        super().__init__(
            window_title="If variable",
        )

        self._ui = Ui_VariableCheckEditModal()
        self._ui.setupUi(self)

        self._variable_check_combo = VariableCheckCombo(combo=self._ui.comboCompare)

        self._ui.btnOK.clicked.connect(self._add)
        self._ui.btnCancel.clicked.connect(self._cancel)

        self.setWindowTitle(self._window_title)

    def clear(self) -> str:
        self._loaded_action = None
        self._ui.editVariable.setText("")
        self._variable_check_combo.current_check = VariableCheck.EQUAL
        self._ui.editValue.setText("")
        self._ui.editDelay.setText(f"{DEFAULT_DELAY_MS}")

    def load_action(self, action: VariableCheckAction) -> str:
        self.clear()
        self._loaded_action = action
        self._ui.editVariable.setText(self._loaded_action.variable_name)
        self._variable_check_combo.current_check = self._loaded_action.check
        self._ui.editValue.setText(self._loaded_action.variable_value)
        self._ui.editDelay.setText(f"{self._loaded_action.delay_ms}")

    def get_error(self):
        error = ""
        variable_name = self._ui.editVariable.text()
        variable_value = self._ui.editValue.text()
        if len(variable_name) == 0:
            error = "Variable name is empty"
        elif len(variable_value) == 0:
            error = "Variable value is empty"
        return error

    def get_action(self) -> VariableCheckAction:
        variable_name = self._ui.editVariable.text()
        variable_value = self._ui.editValue.text()
        delay_ms = ActionEditModal._get_ms_from_line_edit(
            line_edit=self._ui.editDelay
        )
        if self._loaded_action:
            self._loaded_action.variable_name = variable_name
            self._loaded_action.check = self._variable_check_combo.current_check
            self._loaded_action.variable_value = variable_value
            self._loaded_action.delay_ms = delay_ms
            variable_check_action = self._loaded_action
        else:
            variable_check_action = VariableCheckAction(
                id="",
                variable_name=variable_name,
                check=self._variable_check_combo.current_check,
                variable_value=variable_value,
                delay_ms=delay_ms,
            )

            check_image_else_action = CheckVariableActionElse(id="")
            variable_check_action.add_sub_action(sub_action=check_image_else_action)

            check_image_end_action = CheckVariableActionEnd(id="")
            variable_check_action.add_sub_action(sub_action=check_image_end_action)
        return variable_check_action
