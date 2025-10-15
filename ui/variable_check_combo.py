from PyQt6.QtCore import QObject
from PyQt6.QtWidgets import QComboBox
from record.variable_check_action import (
    VariableCheck,
)


class VariableCheckCombo(QObject):
    def __init__(self, combo: QComboBox):
        self._combo = combo

    @property
    def current_check(self) -> VariableCheck:
        return VariableCheck(self._combo.currentText().strip())

    @current_check.setter
    def current_check(self, value: VariableCheck):
        count = self._combo.count()
        for i in range(count):
            check_text = self._combo.itemText(i)
            if check_text.strip() == value.value:
                self._combo.setCurrentText(check_text)
                break
