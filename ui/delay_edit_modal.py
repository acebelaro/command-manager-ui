from PyQt6.QtGui import QIntValidator
from record.action import DEFAULT_DELAY_MS, Action
from ui.action_edit_modal import ActionEditModal
from ui.qt.delay_edit import Ui_DelayEditModal


class DelayEdit(ActionEditModal):
    def __init__(self, window_title: str):
        super().__init__(window_title=window_title)

        self._ui = Ui_DelayEditModal()
        self._ui.setupUi(self)

        self._ui.editDelay.setText(f"{DEFAULT_DELAY_MS}")
        self._ui.btnOK.clicked.connect(self._add)
        self._ui.btnCancel.clicked.connect(self._cancel)

        self._ui.editDelay.setValidator(QIntValidator())  # Only allow integers

        self.setWindowTitle(self._window_title)

    def load_action(self, action: Action) -> str:
        self._loaded_action = action
        self._ui.editDelay.setText(f"{action.delay_ms}")

    def clear(self) -> str:
        self._loaded_action = None
        self._ui.editDelay.setText(f"{DEFAULT_DELAY_MS}")

    def get_error(self):
        error = ""
        return error

    def get_action(self) -> Action:

        delay_ms = ActionEditModal._get_ms_from_line_edit(
            line_edit=self._ui.editDelay
        )
        if self._loaded_action:
            print(delay_ms, type(delay_ms))
            self._loaded_action.delay_ms = delay_ms
            return self._loaded_action
        return None
