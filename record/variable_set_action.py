from typing import Any, Dict
from record.action import (
    DEFAULT_DELAY_MS,
    Action,
    ActionReadData,
    ActionRunner,
    ActionSaver,
    ActionType,
)


class VariableSetAction(Action):

    def __init__(
        self,
        id: str,
        variable_name: str,
        variable_value: str,
        delay_ms=DEFAULT_DELAY_MS,
    ):
        super().__init__(
            id=id,
            type=ActionType.VARIABLE_SET,
            delay_ms=delay_ms,
        )
        self._variable_name = variable_name
        self._variable_value = variable_value

    @property
    def variable_name(self) -> str:
        return self._variable_name

    @variable_name.setter
    def variable_name(self, value: str):
        self._variable_name = value

    @property
    def variable_value(self) -> str:
        return self._variable_value

    @variable_value.setter
    def variable_value(self, value: str):
        self._variable_value = value

    def create_description_text(self) -> str:
        return f"Set variable [{self._variable_name} = {self._variable_value}]"

    def execute_action(self, runner: ActionRunner):
        if runner and runner.is_running() == False:
            return
        self._print_execute_info()
        runner.variable_manager.set_variable_action(
            variable_name=self._variable_name, variable_value=self._variable_value
        )
        print(
            f"{self._variable_name} = {runner.variable_manager.get_variable_value(variable_name=self._variable_name)}"
        )
        self._exec_delay(runner=runner)

    def _create_field_data(self, saver: ActionSaver) -> Dict[str, Any]:
        return {
            "variable_name": self._variable_name,
            "variable_value": self._variable_value,
        }

    @staticmethod
    def create_action_from_data(
        id: str, data: Dict[str, Any], read_data: ActionReadData
    ):
        action_data = data["action"]
        variable_name = action_data["variable_name"]
        variable_value = action_data["variable_value"]
        delay_ms = data["delay"]

        return VariableSetAction(
            id=id,
            variable_name=variable_name,
            variable_value=variable_value,
            delay_ms=delay_ms,
        )

    def __deepcopy__(self, memo):
        stop_script_action = VariableSetAction(
            id="",
            variable_name=self._variable_name,
            variable_value=self._variable_value,
            delay_ms=self._delay_ms,
        )
        stop_script_action.enabled = self._enabled
        return stop_script_action
