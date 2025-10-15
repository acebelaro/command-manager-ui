from typing import Any, Dict
from record.action import (
    DEFAULT_DELAY_MS,
    Action,
    ActionRunner,
    ActionSaver,
    ActionType,
)
from record.action_record_runner import SKIP_ACTION_TYPE


class ElseAction(Action):

    def __init__(
        self,
        id: str,
        type: ActionType,
        name: str,
        delay_ms=DEFAULT_DELAY_MS,
    ):
        super().__init__(
            id=id,
            type=type,
            accepts_child=True,
            delay_ms=delay_ms,
        )
        self._name = name

    def create_description_text(self) -> str:
        return self._name

    def execute_action(self, runner: ActionRunner):
        if runner and runner.is_running() == False:
            return
        self._print_execute_info()
        if self.has_children:
            for child in self.children:
                if child.type not in SKIP_ACTION_TYPE:
                    if child.enabled:
                        child.execute_action(runner=runner)
        self._exec_delay(runner=runner)

    def _create_field_data(self, saver: ActionSaver) -> Dict[str, Any]:
        data = {}
        return data
