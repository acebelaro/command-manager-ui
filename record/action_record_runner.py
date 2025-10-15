import threading
from typing import Callable, List

from PyQt6.QtCore import pyqtSignal

import keyboard
from record.action import Action, ActionRunner, ActionType
from record.variable_manager import VariableManager

SKIP_ACTION_TYPE = [
    ActionType.CHECK_IMAGE_ELSE,
    ActionType.CHECK_IMAGE_END,
]


class ActionRecordRunner(ActionRunner):

    show_error = pyqtSignal(str)

    def __init__(self, variable_manager: VariableManager):
        super().__init__(variable_manager=variable_manager)
        self._is_running_lock = threading.Lock()
        self._is_running = False

    def execute_actions_in_thread(
        self,
        actions: List[Action],
        loop: bool,
        run_completed_callback: Callable[[], None],
    ) -> bool:
        res = False
        with self._is_running_lock:
            self._is_running = True
        self._variable_manager.reset()
        thread = threading.Thread(
            target=self._execute_actions,
            args=(actions, loop, run_completed_callback),
        )
        thread.start()
        res = True
        return res

    def stop(self):
        print("Stopping...")
        with self._is_running_lock:
            self._is_running = False
            print("Stopped")

    @staticmethod
    def execute_actions(actions: List[Action], runner: ActionRunner):
        if runner and runner.is_running() == False:
            return
        for action in actions:
            if action.type not in SKIP_ACTION_TYPE:
                action.execute_action(runner=runner)

    def is_running(self) -> bool:
        if self._is_running:
            # check if
            if keyboard.is_pressed("pause"):
                self.stop()
        return self._is_running

    def stop_run(self):
        self.stop()

    def _execute_actions(
        self,
        actions: List[Action],
        loop: bool,
        run_completed_callback: Callable[[], None],
    ):
        try:
            index = 0
            action_count = len(actions)
            is_running = True
            while is_running:
                with self._is_running_lock:
                    is_running = self._is_running
                if is_running == False:
                    run_completed_callback()
                    break
                action = actions[index]
                if action.type not in SKIP_ACTION_TYPE:
                    if action.enabled:
                        action.execute_action(runner=self)
                index = index + 1
                if index >= action_count:
                    if loop:
                        index = 0
                    else:
                        with self._is_running_lock:
                            self._is_running = False
                        run_completed_callback()
                        break
        except Exception as e:
            error = f"""Error in run:

{str(e)}"""
            with self._is_running_lock:
                self._is_running = False
            self.show_error.emit(error)
            run_completed_callback()
