import copy
from enum import Enum
import time
from typing import Any, Dict, NamedTuple
from record.action import (
    DEFAULT_DELAY_MS,
    Action,
    ActionReadData,
    ActionRunner,
    ActionSaver,
    ActionType,
)
from record.variable_manager import VariableCheck


class LoopType(Enum):
    COUNT = "count"
    TIME = "time"
    WHILE = "variable"
    INFINITE = "infinite"


class LoopEndAction(Action):

    def __init__(
        self,
        id: str,
        delay_ms=DEFAULT_DELAY_MS,
    ):
        super().__init__(
            id=id,
            type=ActionType.LOOP_END,
            accepts_child=False,
            delay_ms=delay_ms,
        )

    def create_description_text(self) -> str:
        return "End Loop"

    def execute_action(self, runner: ActionRunner):
        if runner and runner.is_running() == False:
            return
        self._print_execute_info()
        self._exec_delay(runner=runner)

    def _create_field_data(self, saver: ActionSaver) -> Dict[str, Any]:
        return {}

    @staticmethod
    def create_action_from_data(
        id: str, data: Dict[str, Any], read_data: ActionReadData
    ):
        delay_ms = data["delay"]
        return LoopEndAction(
            id=id,
            delay_ms=delay_ms,
        )

    def __deepcopy__(self, memo):
        loop_end_action = LoopEndAction(
            id="",
            delay_ms=self._delay_ms,
        )
        loop_end_action.enabled = self._enabled

        return loop_end_action


class LoopWhile(NamedTuple):
    variable_name: str
    check: VariableCheck
    variable_value: str


class LoopAction(Action):

    def __init__(
        self,
        id: str,
        loop_type: LoopType,
        time_out_ms,
        loop_count: int,
        while_var: LoopWhile,
        delay_ms=DEFAULT_DELAY_MS,
    ):
        super().__init__(
            id=id,
            type=ActionType.LOOP,
            accepts_child=True,
            delay_ms=delay_ms,
        )
        self._loop_type = loop_type
        self._while_var = while_var
        self._loop_count = loop_count
        self._time_out_ms = time_out_ms

    @property
    def loop_type(self) -> LoopType:
        return self._loop_type

    @loop_type.setter
    def loop_type(self, value: LoopType):
        self._loop_type = value

    @property
    def loop_count(self) -> int:
        return self._loop_count

    @loop_count.setter
    def loop_count(self, value: int):
        self._loop_count = value

    @property
    def time_out_ms(self) -> int:
        return self._time_out_ms

    @time_out_ms.setter
    def time_out_ms(self, value: int):
        self._time_out_ms = value

    @property
    def while_var(self) -> LoopWhile:
        return self._while_var

    @while_var.setter
    def while_var(self, value: LoopWhile):
        self._while_var = value

    def create_description_text(self) -> str:
        text = ""
        if self._loop_type == LoopType.COUNT:
            text = f"'{self._loop_count}'"
        elif self._loop_type == LoopType.TIME:
            text = f"{self._time_out_ms} ms"
        elif self._loop_type == LoopType.WHILE:
            text = f"While {self._while_var.variable_name} {self._while_var.check.value} {self._while_var.variable_value}"
        elif self._loop_type == LoopType.INFINITE:
            text = f"INFINITE"
        return f"Loop {text}"

    def execute_action(self, runner: ActionRunner):
        if runner and runner.is_running() == False:
            return
        self._print_execute_info()

        start = time.time()
        time_out_s = self._time_out_ms / 1000

        if self._loop_type == LoopType.COUNT:
            c = 0
            while c < self._loop_count:
                if runner and runner.is_running() == False:
                    break
                for child in self.children:
                    if child.enabled:
                        child.execute_action(runner=runner)
                c = c + 1
        elif self._loop_type == LoopType.TIME:
            end = False
            while not end:
                if runner and runner.is_running() == False:
                    break
                for child in self.children:
                    if (time.time() - start) >= time_out_s:
                        end = True
                        break
                    if child.enabled:
                        child.execute_action(runner=runner)
        elif self._loop_type == LoopType.WHILE:
            end = False
            result = runner.variable_manager.check_variable_value(
                variable_name=self._while_var.variable_name,
                check=self._while_var.check,
                variable_value=self._while_var.variable_value,
            )
            while not end and result:
                if runner and runner.is_running() == False:
                    break
                for child in self.children:
                    result = runner.variable_manager.check_variable_value(
                        variable_name=self._while_var.variable_name,
                        check=self._while_var.check,
                        variable_value=self._while_var.variable_value,
                    )
                    if result:
                        if child.enabled:
                            child.execute_action(runner=runner)
                    else:
                        end = True
                        break
        elif self._loop_type == LoopType.INFINITE:
            while True:
                if runner and runner.is_running() == False:
                    break
                for child in self.children:
                    if child.enabled:
                        child.execute_action(runner=runner)
        self._exec_delay(runner=runner)

    def _create_field_data(self, saver: ActionSaver) -> Dict[str, Any]:
        while_variable_name = ""
        while_check = ""
        while_variable_value = ""
        if self._while_var:
            while_variable_name = self._while_var.variable_name
            while_check = self._while_var.check.value
            while_variable_value = self._while_var.variable_value
        return {
            "loop_type": self._loop_type.value,
            "count": self._loop_count,
            "time_out_ms": self._time_out_ms,
            "while_variable_name": while_variable_name,
            "while_check": while_check,
            "while_variable_value": while_variable_value,
        }

    @staticmethod
    def create_action_from_data(
        id: str, data: Dict[str, Any], read_data: ActionReadData
    ):
        action_data = data["action"]
        delay_ms = data["delay"]
        loop_type = LoopType.COUNT
        time_out_ms = DEFAULT_DELAY_MS
        while_var = None
        if "loop_type" in action_data:
            loop_type = LoopType(action_data["loop_type"])
        if "time_out_ms" in action_data:
            time_out_ms = action_data["time_out_ms"]
        if (
            "while_variable_name" in action_data
            and "while_check" in action_data
            and "while_variable_value" in action_data
        ):
            var_check = action_data["while_check"]
            if var_check == "":
                var_check = VariableCheck.EQUAL.value
            while_var = LoopWhile(
                variable_name=action_data["while_variable_name"],
                check=VariableCheck(var_check),
                variable_value=action_data["while_variable_value"],
            )
        return LoopAction(
            id=id,
            loop_type=loop_type,
            loop_count=action_data["count"],
            time_out_ms=time_out_ms,
            while_var=while_var,
            delay_ms=delay_ms,
        )

    def __deepcopy__(self, memo):
        loop_action = LoopAction(
            id="",
            loop_type=self._loop_type,
            loop_count=self._loop_count,
            time_out_ms=self._time_out_ms,
            while_var=copy.deepcopy(self._while_var),
            delay_ms=self._delay_ms,
        )
        loop_action.enabled = self._enabled

        self._copy_children_actions(new_parent=loop_action)
        self._copy_sub_actions(new_main=loop_action)

        return loop_action
