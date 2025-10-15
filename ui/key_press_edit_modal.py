from PyQt6.QtGui import QIntValidator

from control.hw import KEY_LIST
from record.action import DEFAULT_DELAY_MS
from record.key_press_action import KeyPressAction
from ui.action_edit_modal import ActionEditModal
from ui.qt.add_key_press import Ui_KeyPressEditModal


class KeyPressEditModal(ActionEditModal):
    def __init__(self):
        super().__init__(
            window_title="Key Press",
        )

        self._ui = Ui_KeyPressEditModal()
        self._ui.setupUi(self)

        self._ui.editDelay.setText(f"{DEFAULT_DELAY_MS}")
        self._ui.btnOK.clicked.connect(self._add)
        self._ui.btnCancel.clicked.connect(self._cancel)

        self._ui.editDelay.setValidator(QIntValidator())  # Only allow integers
        self._ui.selectKey.clear()

        for key in KEY_LIST:
            self._ui.selectKey.addItem(key)

        self.setWindowTitle(self._window_title)

    def clear(self) -> str:
        self._loaded_action = None
        self._ui.selectKey.setCurrentText(KEY_LIST[0])
        self._ui.editDelay.setText(f"{DEFAULT_DELAY_MS}")

    def load_action(self, action: KeyPressAction) -> str:
        self._loaded_action = action
        self._ui.selectKey.setCurrentText(action.key)
        self._ui.editDelay.setText(f"{action.delay_ms}")

    def get_error(self):
        error = ""
        key = self._ui.selectKey.currentText()
        if len(key) == 0:
            error = "Key is empty"
        return error

    def get_action(self) -> KeyPressAction:
        key = self._ui.selectKey.currentText()
        delay_text = self._ui.editDelay.text()
        if len(delay_text) == 0:
            delay_text = "0"
        delay_ms = int(delay_text)
        if self._loaded_action:
            self._loaded_action.key = key
            self._loaded_action.delay_ms = delay_ms
            key_press_action = self._loaded_action
        else:
            key_press_action = KeyPressAction(
                id="",
                key=key,
                delay_ms=delay_ms,
            )
        return key_press_action
