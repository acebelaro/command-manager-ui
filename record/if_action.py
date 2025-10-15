from abc import abstractmethod
from record.action import (
    DEFAULT_DELAY_MS,
    Action,
    ActionRunner,
    ActionType,
)
from record.action_record_runner import SKIP_ACTION_TYPE


class IfAction(Action):

    def __init__(
        self,
        id: str,
        type: ActionType,
        delay_ms=DEFAULT_DELAY_MS,
    ):
        super().__init__(
            id=id,
            type=type,
            accepts_child=True,
            delay_ms=delay_ms,
        )

    def execute_action(self, runner: ActionRunner):
        if runner and runner.is_running() == False:
            return
        self._print_execute_info()

        result = self._check_condition(runner=runner)
        if result:
            self._execute_true_result_actions(runner=runner)
        elif self.has_sub_actions:
            print("Executing else.")
            self._sub_actions[0].execute_action(runner=runner)

        self._exec_delay(runner=runner)

    @abstractmethod
    def _check_condition(self, runner: ActionRunner) -> bool:
        raise NotImplementedError()

    def _execute_true_result_actions(self, runner: ActionRunner):
        if self.has_children:
            for child in self.children:
                if runner.is_running():
                    if child.type not in SKIP_ACTION_TYPE:
                        if child.enabled:
                            child.execute_action(runner=runner)
