from PyQt6.QtGui import QIntValidator
from record.action import DEFAULT_DELAY_MS
from record.mouse_click_action import MouseButton, MouseClick, MouseClickAction
from ui.action_edit_modal import ActionEditModal
from ui.qt.mouse_click import Ui_MouseClickEditModal

BUTTON_OPTIONS = [
    MouseButton.LEFT.value,
    MouseButton.RIGHT.value,
]


CLICK_OPTIONS = [
    MouseClick.CLICK.value,
    MouseClick.CLICK_DOWN.value,
    MouseClick.CLICK_UP.value,
]


class MouseClickEdit(ActionEditModal):
    def __init__(self):
        super().__init__(
            window_title="Mouse Click",
        )

        self._ui = Ui_MouseClickEditModal()
        self._ui.setupUi(self)

        self._ui.editDelay.setText(f"{DEFAULT_DELAY_MS}")
        self._ui.btnOK.clicked.connect(self._add)
        self._ui.btnCancel.clicked.connect(self._cancel)

        self._ui.selectButton.addItems(BUTTON_OPTIONS)
        self._ui.selectClick.addItems(CLICK_OPTIONS)
        self._ui.editDelay.setValidator(QIntValidator())

        self.setWindowTitle(self._window_title)

    def clear(self) -> str:
        self._loaded_action = None
        self._ui.selectButton.setCurrentText(BUTTON_OPTIONS[0])
        self._ui.selectClick.setCurrentText(CLICK_OPTIONS[0])
        self._ui.editDelay.setText(f"{DEFAULT_DELAY_MS}")

    def load_action(self, action: MouseClickAction) -> str:
        self._loaded_action = action
        self._ui.selectButton.setCurrentText(action.button.value)
        self._ui.selectClick.setCurrentText(action.click.value)
        self._ui.editDelay.setText(f"{action.delay_ms}")

    def get_error(self) -> str:
        return ""

    def get_action(self) -> MouseClickAction:
        button = MouseButton(self._ui.selectButton.currentText())
        click = MouseClick(self._ui.selectClick.currentText())
        delay_ms = self._ui.editDelay.text()
        if len(delay_ms) == 0:
            delay_ms = "0"
        delay_ms = int(delay_ms)

        if self._loaded_action:
            self._loaded_action.button = button
            self._loaded_action.click = click
            self._loaded_action.delay_ms = delay_ms
            return self._loaded_action
        else:
            mouse_click_action = MouseClickAction(
                id="",
                button=button,
                click=click,
                delay_ms=delay_ms,
            )
            return mouse_click_action
