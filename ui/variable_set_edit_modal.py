from record.action import DEFAULT_DELAY_MS
from record.variable_set_action import VariableSetAction
from ui.action_edit_modal import ActionEditModal
from ui.qt.variable_set import Ui_VariableSetEditModal


class VariableSetEdit(ActionEditModal):
    def __init__(self):
        super().__init__(
            window_title="Variable Set",
        )

        self._ui = Ui_VariableSetEditModal()
        self._ui.setupUi(self)

        self._ui.btnOK.clicked.connect(self._add)
        self._ui.btnCancel.clicked.connect(self._cancel)

        self.setWindowTitle(self._window_title)

    def clear(self) -> str:
        self._loaded_action = None
        self._ui.editVariable.setText("")
        self._ui.editValue.setText("")
        self._ui.editDelay.setText(f"{DEFAULT_DELAY_MS}")

    def load_action(self, action: VariableSetAction) -> str:
        self._loaded_action = action
        self._ui.editVariable.setText(self._loaded_action.variable_name)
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

    def get_action(self) -> VariableSetAction:
        variable_name = self._ui.editVariable.text()
        variable_value = self._ui.editValue.text()
        delay_ms = ActionEditModal._get_ms_from_line_edit(
            line_edit=self._ui.editDelay
        )
        if self._loaded_action:
            self._loaded_action.variable_name = variable_name
            self._loaded_action.variable_value = variable_value
            self._loaded_action.delay_ms = delay_ms
            variable_set_action = self._loaded_action
        else:
            variable_set_action = VariableSetAction(
                id="",
                variable_name=variable_name,
                variable_value=variable_value,
                delay_ms=delay_ms,
            )
        return variable_set_action
