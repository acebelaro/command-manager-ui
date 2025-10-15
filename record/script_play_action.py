from pathlib import Path
from typing import Any, Callable, Dict
from record.action import (
    DEFAULT_DELAY_MS,
    Action,
    ActionReadData,
    ActionRunner,
    ActionSaver,
    ActionType,
)


class ScriptPlayAction(Action):

    def __init__(
        self,
        id: str,
        script: Path,
        script_runner: Callable[[Path, ActionRunner], None] = None,
        delay_ms=DEFAULT_DELAY_MS,
    ):
        super().__init__(
            id=id,
            type=ActionType.SCRIPT_PLAY,
            delay_ms=delay_ms,
        )
        self._script = script
        self._script_runner = script_runner

    @property
    def script(self) -> Path:
        return self._script

    @script.setter
    def script(self, value: Path):
        self._script = value

    def set_script_runner(self, script_runner: Callable[[Path, ActionRunner], None]):
        self._script_runner = script_runner

    def create_description_text(self) -> str:
        script_name = ""
        if self._script:
            script_name = self._script.name
        return f"Play script '{script_name}'"

    def execute_action(self, runner: ActionRunner):
        if runner and runner.is_running() == False:
            return
        self._print_execute_info()
        if self._script_runner:
            self._script_runner(self._script, runner)
        self._exec_delay(runner=runner)

    def _create_field_data(self, saver: ActionSaver) -> Dict[str, Any]:
        script_data = ""
        if self._script:
            script_data = self._script.as_posix()
        return {
            "script": script_data,
        }

    @staticmethod
    def create_action_from_data(
        id: str, data: Dict[str, Any], read_data: ActionReadData
    ):
        action_data = data["action"]
        script_data = action_data["script"]

        script = None
        if script_data != "":
            script = Path(script_data)

        if script.exists() == False:
            read_data.add_error(f"Script does not exists '{script.as_posix()}'")
            return None
        delay_ms = data["delay"]

        return ScriptPlayAction(
            id=id,
            script=script,
            delay_ms=delay_ms,
        )

    def __deepcopy__(self, memo):
        stop_script_action = ScriptPlayAction(
            id="",
            script=self._script,
            script_runner=self._script_runner,
            delay_ms=self._delay_ms,
        )
        stop_script_action.enabled = self._enabled
        return stop_script_action
