from typing import Any, Dict
from record.action import (
    DEFAULT_DELAY_MS,
    ActionReadData,
    ActionRunner,
    ActionSaver,
    ActionType,
)
from record.else_action import ElseAction
from record.end_action import EndAction
from record.if_action import IfAction
from record.variable_manager import VariableCheck


class CheckVariableActionEnd(EndAction):

    def __init__(
        self,
        id: str,
        delay_ms=DEFAULT_DELAY_MS,
    ):
        super().__init__(
            id=id,
            type=ActionType.CHECK_VARIABLE_END,
            name="End Check Variable",
            delay_ms=delay_ms,
        )

    @staticmethod
    def create_action_from_data(
        id: str, data: Dict[str, Any], read_data: ActionReadData
    ):
        delay_ms = data["delay"]
        return CheckVariableActionEnd(
            id=id,
            delay_ms=delay_ms,
        )

    def __deepcopy__(self, memo):
        check_image_end_action = CheckVariableActionEnd(
            id="",
            delay_ms=self._delay_ms,
        )
        check_image_end_action.enabled = self._enabled
        return check_image_end_action


class CheckVariableActionElse(ElseAction):

    def __init__(
        self,
        id: str,
        delay_ms=DEFAULT_DELAY_MS,
    ):
        super().__init__(
            id=id,
            type=ActionType.CHECK_VARIABLE_ELSE,
            name="Else",
            delay_ms=delay_ms,
        )

    @staticmethod
    def create_action_from_data(
        id: str, data: Dict[str, Any], read_data: ActionReadData
    ):
        delay_ms = data["delay"]
        return CheckVariableActionElse(
            id=id,
            delay_ms=delay_ms,
        )

    def __deepcopy__(self, memo):
        check_image_else_action = CheckVariableActionElse(
            id="",
            delay_ms=self._delay_ms,
        )
        check_image_else_action.enabled = self._enabled
        self._copy_children_actions(new_parent=check_image_else_action)
        return check_image_else_action


class VariableCheckAction(IfAction):

    def __init__(
        self,
        id: str,
        variable_name: str,
        check: VariableCheck,
        variable_value: str,
        delay_ms=DEFAULT_DELAY_MS,
    ):
        super().__init__(
            id=id,
            type=ActionType.CHECK_VARIABLE,
            delay_ms=delay_ms,
        )
        self._variable_name = variable_name
        self._check = check
        self._variable_value = variable_value

    @property
    def variable_name(self) -> str:
        return self._variable_name

    @variable_name.setter
    def variable_name(self, value: str):
        self._variable_name = value

    @property
    def check(self) -> VariableCheck:
        return self._check

    @check.setter
    def check(self, value: VariableCheck):
        self._check = value

    @property
    def variable_value(self) -> str:
        return self._variable_value

    @variable_value.setter
    def variable_value(self, value: str):
        self._variable_value = value

    def create_description_text(self) -> str:
        return f"Check variable [{self._variable_name} {self._check.value} {self._variable_value}]"

    def _check_condition(self, runner: ActionRunner) -> bool:
        result = runner.variable_manager.check_variable_value(
            variable_name=self._variable_name,
            variable_value=self._variable_value,
            check=self._check,
        )
        return result

    def _create_field_data(self, saver: ActionSaver) -> Dict[str, Any]:
        return {
            "variable_name": self._variable_name,
            "check": self._check.value,
            "variable_value": self._variable_value,
        }

    @staticmethod
    def create_action_from_data(
        id: str, data: Dict[str, Any], read_data: ActionReadData
    ):
        action_data = data["action"]
        variable_name = action_data["variable_name"]
        var_check = action_data["check"]
        if var_check == "":
            var_check = VariableCheck.EQUAL.value
        check = VariableCheck(var_check)
        variable_value = action_data["variable_value"]
        delay_ms = data["delay"]

        return VariableCheckAction(
            id=id,
            variable_name=variable_name,
            check=check,
            variable_value=variable_value,
            delay_ms=delay_ms,
        )

    def __deepcopy__(self, memo):
        variable_check_action = VariableCheckAction(
            id="",
            variable_name=self._variable_name,
            check=self._check,
            variable_value=self._variable_value,
            delay_ms=self._delay_ms,
        )
        variable_check_action.enabled = self._enabled
        self._copy_children_actions(new_parent=variable_check_action)
        self._copy_sub_actions(new_main=variable_check_action)

        return variable_check_action
