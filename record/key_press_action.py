from typing import Any, Dict, Optional
from control.hw import KeyConrol
from record.action import (
    DEFAULT_DELAY_MS,
    Action,
    ActionReadData,
    ActionRunner,
    ActionSaver,
    ActionType,
)


class KeyPressAction(Action):

    def __init__(
        self,
        id: str,
        key: str,
        delay_ms=DEFAULT_DELAY_MS,
    ):
        super().__init__(
            id=id,
            type=ActionType.KEY_PRESS,
            delay_ms=delay_ms,
        )
        self._key = key

    @property
    def key(self) -> str:
        return self._key

    @key.setter
    def key(self, key: str) -> str:
        self._key = key

    def create_description_text(self) -> str:
        return f"Press '{self._key}'"

    def execute_action(self, runner: ActionRunner):
        if runner and runner.is_running() == False:
            return
        self._print_execute_info()
        KeyConrol.key_press(self._key)
        self._exec_delay(runner=runner)

    def _create_field_data(self, saver: ActionSaver) -> Dict[str, Any]:
        return {
            "key": self._key,
        }

    @staticmethod
    def create_action_from_data(
        id: str, data: Dict[str, Any], read_data: ActionReadData
    ):
        action_data = data["action"]
        delay_ms = data["delay"]
        return KeyPressAction(
            id=id,
            key=action_data["key"],
            delay_ms=delay_ms,
        )

    def __deepcopy__(self, memo):
        key_press_action = KeyPressAction(
            id="",
            key=self._key,
            delay_ms=self._delay_ms,
        )
        key_press_action.enabled = self._enabled
        return key_press_action
