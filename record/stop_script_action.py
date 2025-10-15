from typing import Any, Dict
from record.action import (
    DEFAULT_DELAY_MS,
    Action,
    ActionReadData,
    ActionRunner,
    ActionSaver,
    ActionType,
)


class StopScriptAction(Action):

    def __init__(
        self,
        id: str,
        delay_ms=DEFAULT_DELAY_MS,
    ):
        super().__init__(
            id=id,
            type=ActionType.STOP_SCRIPT,
            delay_ms=delay_ms,
        )

    def create_description_text(self) -> str:
        return f"Stop script"

    def execute_action(self, runner: ActionRunner):
        if runner and runner.is_running() == False:
            return
        self._print_execute_info()
        runner.stop_run()

    def _create_field_data(self, saver: ActionSaver) -> Dict[str, Any]:
        return {}

    @staticmethod
    def create_action_from_data(
        id: str, data: Dict[str, Any], read_data: ActionReadData
    ):
        delay_ms = data["delay"]
        return StopScriptAction(
            id=id,
            delay_ms=delay_ms,
        )

    def __deepcopy__(self, memo):
        stop_script_action = StopScriptAction(
            id="",
            delay_ms=self._delay_ms,
        )
        stop_script_action.enabled = self._enabled
        return stop_script_action
