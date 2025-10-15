from typing import Callable
from PyQt6.QtGui import QIntValidator, QCursor
from PyQt6.QtWidgets import QPushButton, QLineEdit
from PyQt6.QtCore import Qt, QTimer, QPoint
from control.hw import MouseControl
from record.action import DEFAULT_DELAY_MS
from record.mouse_move_action import (
    CoordinateType,
    MouseLocation,
    MouseMoveAction,
    VariablePoint,
)
from ui.action_edit_modal import ActionEditModal
from ui.qt.mouse_move import Ui_MouseMoveEditModal

DEFAULT_DURATION = 1000


class SetMousePoint:

    def __init__(
        self,
        btn_set: QPushButton,
        edit_x: QLineEdit,
        edit_y: QLineEdit,
        on_set_started: Callable[[], None],
        on_set_completed: Callable[[], None],
    ):
        self._btn_set = btn_set
        self._edit_x = edit_x
        self._edit_y = edit_y
        self._on_set_started = on_set_started
        self._on_set_completed = on_set_completed

        self._is_setting = False
        self._timer = QTimer(btn_set)
        self._timer.timeout.connect(self._update_mouse_position)

        btn_set.clicked.connect(self._set)

    @property
    def x_pos(self) -> int:
        try:
            pos_text = self._edit_x.text()
            return int(pos_text)
        except:
            return -1

    @property
    def y_pos(self) -> int:
        try:
            pos_text = self._edit_y.text()
            return int(pos_text)
        except:
            return -1

    @property
    def mouse_pos(self) -> MouseLocation:
        x = self.x_pos
        y = self.y_pos
        if x != -1 and y != -1:
            return MouseLocation(x=x, y=y)
        else:
            return None

    def complete(self):
        if self._is_setting:
            self._timer.stop()
            self._btn_set.setText("SET")
            self._is_setting = False
            self._on_set_completed()

    def _set(self):
        if not self._is_setting:
            self._btn_set.setText("STOP")
            self._is_setting = True
            self._on_set_started()
            self._timer.start(50)  # update every 50 millisecon
        else:
            self._btn_set.setText("SET")
            self._is_setting = False
            self._on_set_completed()

    def _update_mouse_position(self):
        pos: QPoint = QCursor.pos()
        self._edit_x.setText(f"{pos.x()}")
        self._edit_y.setText(f"{pos.y()}")


class MouseMoveEdit(ActionEditModal):
    def __init__(self):
        super().__init__(
            window_title="Mouse Move",
        )

        self._ui = Ui_MouseMoveEditModal()
        self._ui.setupUi(self)

        self._ui.editDelay.setText(f"{DEFAULT_DELAY_MS}")
        self._ui.editDuration.setText(f"{DEFAULT_DURATION}")
        self._ui.btnGoToXY.clicked.connect(self._go_to_x_y)
        self._ui.btnOK.clicked.connect(self._add)
        self._ui.btnCancel.clicked.connect(self._cancel)

        self._ui.editX.setReadOnly(True)
        self._ui.editY.setReadOnly(True)
        self._ui.labelPressCtrl.setStyleSheet("color: red;")
        self._ui.labelPressCtrl.setVisible(False)
        self._ui.editX.setValidator(QIntValidator())
        self._ui.editY.setValidator(QIntValidator())
        self._ui.editDelay.setValidator(QIntValidator())
        self._ui.editDuration.setValidator(QIntValidator())

        self._set_mouse_point = SetMousePoint(
            btn_set=self._ui.btnSet,
            edit_x=self._ui.editX,
            edit_y=self._ui.editY,
            on_set_started=self._set_mouse_pos_started,
            on_set_completed=self._set_mouse_pos_completed,
        )

        self._ui.radioConstantXy.clicked.connect(self._constant_selected)
        self._ui.radioVariableXy.clicked.connect(self._varaible_selected)

        self.setWindowTitle(self._window_title)

        self._coordinate_type = CoordinateType.CONSTANT

    @property
    def _coordinate_type(self) -> CoordinateType:
        if self._ui.radioConstantXy.isChecked():
            return CoordinateType.CONSTANT
        else:
            return CoordinateType.VARIABLE

    @_coordinate_type.setter
    def _coordinate_type(self, value: CoordinateType) -> None:
        if value == CoordinateType.CONSTANT:
            self._ui.radioVariableXy.setChecked(False)
            self._ui.radioConstantXy.setChecked(True)
            self._ui.grpConstant.setEnabled(True)
            self._ui.grpVariable.setEnabled(False)
        else:
            self._ui.radioConstantXy.setChecked(False)
            self._ui.radioVariableXy.setChecked(True)
            self._ui.grpConstant.setEnabled(False)
            self._ui.grpVariable.setEnabled(True)

    def exec(self):
        self._set_mouse_pos_completed()
        self._set_mouse_point.complete()
        return super().exec()

    def clear(self) -> str:
        self._loaded_action = None
        self._coordinate_type = CoordinateType.CONSTANT
        self._ui.editX.setText("")
        self._ui.editY.setText("")
        self._ui.editVarX.setText("")
        self._ui.editVarY.setText("")
        self._ui.editDuration.setText(f"{DEFAULT_DURATION}")
        self._ui.editDelay.setText(f"{DEFAULT_DELAY_MS}")

    def load_action(self, action: MouseMoveAction) -> str:
        self._loaded_action = action
        self._coordinate_type = action.coordinate_type
        if action.point:
            self._ui.editX.setText(f"{action.point.x}")
            self._ui.editY.setText(f"{action.point.y}")
        else:
            self._ui.editX.setText("")
            self._ui.editY.setText("")
        if action.variable_point:
            self._ui.editVarX.setText(action.variable_point.x)
            self._ui.editVarY.setText(action.variable_point.y)
        else:
            self._ui.editVarX.setText("")
            self._ui.editVarY.setText("")
        self._ui.editDuration.setText(f"{action.duration_ms}")
        self._ui.editDelay.setText(f"{action.delay_ms}")

    def get_error(self):
        error = ""
        if self._coordinate_type == CoordinateType.CONSTANT:
            if self._set_mouse_point.mouse_pos is None:
                error = "Set from position"
        else:
            if self._ui.editVarX.text() == "":
                error = "Variable X not set"
            elif self._ui.editVarY.text() == "":
                error = "Variable Y not set"
        return error

    def get_action(self) -> MouseMoveAction:
        mouse_move_action = None
        delay_ms = ActionEditModal._get_ms_from_line_edit(line_edit=self._ui.editDelay)
        duration_ms = ActionEditModal._get_ms_from_line_edit(
            line_edit=self._ui.editDuration
        )
        var_x = self._ui.editVarX.text()
        var_y = self._ui.editVarY.text()
        variable_point = VariablePoint(x=var_x, y=var_y)
        if self._loaded_action:
            mouse_move_action = self._loaded_action
            mouse_move_action.coordinate_type = self._coordinate_type
            mouse_move_action.duration_ms = duration_ms
            mouse_move_action.point = self._set_mouse_point.mouse_pos
            mouse_move_action.variable_point = variable_point
            mouse_move_action.delay_ms = delay_ms
        else:
            mouse_move_action = MouseMoveAction(
                id="",
                coordinate_type=self._coordinate_type,
                duration_ms=duration_ms,
                point=self._set_mouse_point.mouse_pos,
                variable_point=variable_point,
                delay_ms=delay_ms,
            )
        return mouse_move_action

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Control:
            self._set_mouse_point.complete()

    def _constant_selected(self):
        self._coordinate_type = CoordinateType.CONSTANT

    def _varaible_selected(self):
        self._coordinate_type = CoordinateType.VARIABLE

    def _set_mouse_pos_started(self):
        self._set_common_control_enabled(False)
        self._ui.btnSet.setEnabled(False)
        self._ui.editX.setEnabled(False)
        self._ui.editY.setEnabled(False)
        self._ui.labelPressCtrl.setVisible(True)
        self._ui.btnGoToXY.setEnabled(False)
        self._ui.radioVariableXy.setEnabled(False)
        self._ui.radioConstantXy.setEnabled(False)

    def _set_mouse_pos_completed(self):
        self._set_common_control_enabled(True)
        self._ui.btnSet.setEnabled(True)
        self._ui.editX.setEnabled(True)
        self._ui.editY.setEnabled(True)
        self._ui.labelPressCtrl.setVisible(False)
        self._ui.btnGoToXY.setEnabled(True)
        self._ui.radioVariableXy.setEnabled(True)
        self._ui.radioConstantXy.setEnabled(True)

    def _set_common_control_enabled(self, enabled: bool):
        self._ui.btnOK.setEnabled(enabled)
        self._ui.btnCancel.setEnabled(enabled)
        self._ui.editDelay.setEnabled(enabled)

    def _go_to_x_y(self):
        if (
            self._coordinate_type == CoordinateType.CONSTANT
            and self._set_mouse_point.mouse_pos
        ):
            MouseControl.move(
                x=self._set_mouse_point.mouse_pos.x,
                y=self._set_mouse_point.mouse_pos.y,
            )
