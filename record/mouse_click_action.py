from typing import Any, Dict
from control.hw import MouseButton, MouseClick, MouseControl
from record.action import (
    DEFAULT_DELAY_MS,
    Action,
    ActionReadData,
    ActionRunner,
    ActionSaver,
    ActionType,
)


class MouseClickAction(Action):

    def __init__(
        self,
        id: str,
        button=MouseButton.LEFT,
        click=MouseClick.CLICK,
        delay_ms=DEFAULT_DELAY_MS,
    ):
        super().__init__(
            id=id,
            type=ActionType.MOUSE_CLICK,
            delay_ms=delay_ms,
        )
        self._button = button
        self._click = click

    @property
    def button(self) -> MouseButton:
        return self._button

    @property
    def click(self) -> MouseClick:
        return self._click

    @button.setter
    def button(self, value: MouseButton):
        self._button = value

    @click.setter
    def click(self, value: MouseClick):
        self._click = value

    def create_description_text(self) -> str:
        return f"Mouse {self._button.value} {self._click.name}"

    def execute_action(self, runner: ActionRunner):
        if runner and runner.is_running() == False:
            return
        self._print_execute_info()
        MouseControl.click(
            mouse_button=self._button,
            mouse_click=self._click,
        )
        self._exec_delay(runner=runner)

    def _create_field_data(self, saver: ActionSaver) -> Dict[str, Any]:
        data = {}
        data["button"] = self._button.value
        data["click"] = self._click.value
        return data

    @staticmethod
    def create_action_from_data(
        id: str, data: Dict[str, Any], read_data: ActionReadData
    ):
        action_data = data["action"]
        delay_ms = data["delay"]
        button = MouseButton.LEFT
        click = MouseClick.CLICK
        if "button" in action_data:
            button = MouseButton(action_data["button"])
        if "click" in action_data:
            click = MouseClick(action_data["click"])
        return MouseClickAction(
            id=id,
            button=button,
            click=click,
            delay_ms=delay_ms,
        )

    def __deepcopy__(self, memo):
        mouse_click_action = MouseClickAction(
            id="",
            button=self._button,
            click=self._click,
            delay_ms=self._delay_ms,
        )
        mouse_click_action.enabled = self._enabled
        return mouse_click_action
