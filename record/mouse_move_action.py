import copy
from enum import Enum
from typing import Any, Dict, NamedTuple
from common.point import Point
from control.hw import MouseControl
from record.action import (
    DEFAULT_DELAY_MS,
    Action,
    ActionReadData,
    ActionRunner,
    ActionSaver,
    ActionType,
)


class MouseLocation(NamedTuple):
    x: int
    y: int


class CoordinateType(Enum):
    CONSTANT = "constant"
    VARIABLE = "variable"


class VariablePoint(NamedTuple):
    x: str
    y: str


class MouseMoveAction(Action):

    def __init__(
        self,
        id: str,
        coordinate_type: CoordinateType,
        duration_ms: int,
        point: Point,
        variable_point: VariablePoint,
        delay_ms=DEFAULT_DELAY_MS,
    ):
        super().__init__(
            id=id,
            type=ActionType.MOUSE_MOVE,
            delay_ms=delay_ms,
        )
        self._coordinate_type = coordinate_type
        self._duration_ms = duration_ms
        self._point = point
        self._variable_point = variable_point

    @property
    def coordinate_type(self) -> CoordinateType:
        return self._coordinate_type

    @coordinate_type.setter
    def coordinate_type(self, value: CoordinateType):
        self._coordinate_type = value

    @property
    def duration_ms(self) -> int:
        return self._duration_ms

    @duration_ms.setter
    def duration_ms(self, value: int):
        self._duration_ms = value

    @property
    def point(self) -> Point:
        return self._point

    @point.setter
    def point(self, value: Point):
        self._point = value

    @property
    def variable_point(self) -> VariablePoint:
        return self._variable_point

    @variable_point.setter
    def variable_point(self, value: VariablePoint):
        self._variable_point = value

    def create_description_text(self) -> str:
        if self._coordinate_type == CoordinateType.CONSTANT:
            return f"Mouse Move: ({self._point.x}, {self._point.y}) for {self._duration_ms}ms"
        else:
            return f"Mouse Move: ({self._variable_point.x}, {self._variable_point.y}) for {self._duration_ms}ms"

    def execute_action(self, runner: ActionRunner):
        if runner and runner.is_running() == False:
            return
        self._print_execute_info()
        x = 0
        y = 0
        if self._coordinate_type == CoordinateType.CONSTANT:
            x = self._point.x
            y = self._point.y
        else:
            x = runner.variable_manager.evaluate_value(
                variable_value=self._variable_point.x
            )
            y = runner.variable_manager.evaluate_value(
                variable_value=self._variable_point.y
            )
        duration=(self._duration_ms / 1000)
        print(f"Duration = {duration}")
        MouseControl.move(x=x, y=y, duration=duration)
        self._exec_delay(runner=runner)

    def _create_field_data(self, saver: ActionSaver) -> Dict[str, Any]:
        point_x = 0
        point_y = 0
        var_x = ""
        var_y = ""
        if self._point:
            point_x = self._point.x
            point_y = self._point.y
        if self._variable_point:
            var_x = self._variable_point.x
            var_y = self._variable_point.y
        return {
            "coordinate_type": self._coordinate_type.value,
            "duration": self._duration_ms,
            "x": point_x,
            "y": point_y,
            "var_x": var_x,
            "var_y": var_y,
        }

    @staticmethod
    def create_action_from_data(
        id: str, data: Dict[str, Any], read_data: ActionReadData
    ):
        action_data = data["action"]
        duration_ms = 1000
        point = Point(
            x=action_data["x"],
            y=action_data["y"],
        )
        coordinate_type = CoordinateType.CONSTANT
        if "coordinate_type" in action_data:
            coordinate_type = CoordinateType(action_data["coordinate_type"])
        var_x = ""
        var_y = ""
        if "var_x" in action_data:
            var_x = action_data["var_x"]
        if "var_y" in action_data:
            var_y = action_data["var_y"]
        if "duration" in action_data:
            duration_ms = action_data["duration"]
        delay_ms = data["delay"]
        return MouseMoveAction(
            id=id,
            coordinate_type=coordinate_type,
            duration_ms=duration_ms,
            point=point,
            variable_point=VariablePoint(
                x=var_x,
                y=var_y,
            ),
            delay_ms=delay_ms,
        )

    def __deepcopy__(self, memo):
        mouse_move_action = MouseMoveAction(
            id="",
            coordinate_type=self._coordinate_type,
            duration_ms=self._duration_ms,
            point=copy.deepcopy(self._point),
            variable_point=copy.deepcopy(self._variable_point),
            delay_ms=self._delay_ms,
        )
        mouse_move_action.enabled = self._enabled
        return mouse_move_action
