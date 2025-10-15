from abc import ABC, abstractmethod
import copy
from datetime import datetime
from enum import Enum
from pathlib import Path
import time
from typing import Any, Dict, List, NamedTuple, Optional
import uuid

from PyQt6.QtCore import QObject
from record.variable_manager import VariableManager

DEFAULT_DELAY_MS = 100
DELAY_EXEC_INC_MS = 100


class ActionType(Enum):
    KEY_PRESS = "key_press"
    MOUSE_CLICK = "mouse_click"
    MOUSE_MOVE = "mouse_move"
    CHECK_IMAGE = "check_image"
    CHECK_IMAGE_ELSE = "check_image_else"
    CHECK_IMAGE_END = "check_image_end"
    SCRIPT_PLAY = "script_play"
    LOOP = "loop"
    LOOP_END = "loop_end"
    STOP_SCRIPT = "end_script"
    VARIABLE_SET = "set_variable"
    CHECK_VARIABLE = "check_variable"
    CHECK_VARIABLE_ELSE = "check_variable_else"
    CHECK_VARIABLE_END = "check_variable_end"


class ActionRunner(QObject):

    def __init__(self, variable_manager: VariableManager):
        super().__init__()
        self._variable_manager = variable_manager

    @property
    def variable_manager(self) -> VariableManager:
        return self._variable_manager

    @abstractmethod
    def is_running(self) -> bool:
        raise NotImplementedError()

    @abstractmethod
    def stop_run(self) -> bool:
        raise NotImplementedError()


class ActionSaver:

    def __init__(self, save_file: Path):
        self._save_file = save_file
        self._resources: List[Path] = []

    @property
    def save_file(self) -> Path:
        return self._save_file

    @property
    def resources(self) -> List[Path]:
        return self._resources

    def add_resources(self, resource: Path):
        self._resources.append(resource)


class ActionReadData:

    def __init__(self, resources_path: Path):
        self._resources_path = resources_path
        self._errors: List[str] = []

    @property
    def resources_path(self) -> Path:
        return self._resources_path

    @property
    def errors(self) -> List[str]:
        return self._errors

    def add_error(self, error: str):
        self._errors.append(error)


class AbstractAction(ABC):

    def __init__(
        self,
        id: str,
        type: ActionType,
        accepts_child: bool,
        delay_ms: int,
    ):
        super().__init__()
        if id == "":
            self._id = str(uuid.uuid4())
        else:
            self._id = id
        self._type = type
        self._accepts_child = accepts_child
        self._delay_ms = delay_ms
        self._enabled = True

    @property
    def id(self) -> str:
        return self._id

    @property
    def type(self) -> ActionType:
        return self._type

    @property
    def accepts_child(self) -> bool:
        return self._accepts_child

    @property
    def delay_ms(self) -> int:
        return self._delay_ms

    @delay_ms.setter
    def delay_ms(self, value: int):
        self._delay_ms = value

    @property
    def enabled(self) -> bool:
        return self._enabled

    @enabled.setter
    def enabled(self, value: bool):
        self._enabled = value

    def prepare_for_saving(self, saver: ActionSaver):
        """Overload as needed"""
        pass

    def delete_action_resources(self):
        """Overload as needed"""
        pass

    def create_data(self, saver: ActionSaver) -> Dict[str, Any]:
        data = {}
        data["id"] = self._id
        data["type"] = self._type.value
        data["delay"] = self._delay_ms
        data["action"] = self._create_field_data(saver=saver)
        data["enabled"] = self._enabled
        return data

    @abstractmethod
    def create_description_text(self) -> str:
        raise NotImplementedError()

    @abstractmethod
    def _create_field_data(self, saver: ActionSaver) -> Dict[str, Any]:
        raise NotImplemented()

    @abstractmethod
    def execute_action(self, runner: ActionRunner):
        raise NotImplementedError()

    def _print_execute_info(self):
        now = datetime.now()
        current_time = now.strftime("%H:%M:%S.") + f"{now.microsecond // 1000:03d}"
        print(f"[{current_time}] Executing {self.create_description_text()}")

    def _exec_delay(self, runner: ActionRunner):
        delay_elapsed = 0
        while delay_elapsed < self._delay_ms and runner.is_running():
            delay_elapsed = delay_elapsed + DELAY_EXEC_INC_MS
            time.sleep(0.100)

    @staticmethod
    @abstractmethod
    def create_action_from_data(
        id: str, data: Dict[str, Any], read_data: ActionReadData
    ):
        raise NotImplemented()

    @abstractmethod
    def remove_child(self, action):
        raise NotImplemented()

    @abstractmethod
    def __deepcopy__(self, memo):
        raise NotImplemented()


class Action(AbstractAction):

    def __init__(
        self,
        type: ActionType,
        id: Optional[str] = "",
        accepts_child: Optional[bool] = False,
        parent: Optional[AbstractAction] = None,
        delay_ms=DEFAULT_DELAY_MS,
    ):
        super().__init__(
            id=id,
            type=type,
            accepts_child=accepts_child,
            delay_ms=delay_ms,
        )
        self._parent = parent
        self._main: Optional[AbstractAction] = None
        self._children: List[AbstractAction] = []
        self._sub_actions: List[AbstractAction] = []
        self._sub_of: Optional[AbstractAction] = None

    @property
    def parent(self) -> AbstractAction:
        return self._parent

    @property
    def main(self) -> Optional[AbstractAction]:
        return self._main

    @property
    def children(self) -> List[AbstractAction]:
        return self._children

    @property
    def sub_actions(self) -> List[AbstractAction]:
        return self._sub_actions

    @property
    def has_sub_actions(self) -> bool:
        return len(self._sub_actions) > 0

    @property
    def tail(self) -> AbstractAction:
        count = len(self._sub_actions)
        if count > 0:
            return self._sub_actions[count - 1]
        return None

    @property
    def has_children(self) -> bool:
        return len(self._children) > 0

    @property
    def is_head(self) -> bool:
        return self.is_sub_action == False

    @property
    def is_sub_action(self) -> bool:
        if self._sub_of:
            return True
        return False

    def set_parent(self, parent: AbstractAction):
        self._parent = parent

    def set_main(self, main: Optional[AbstractAction]):
        self._main = main

    def add_sub_action(self, sub_action: AbstractAction):
        self._sub_actions.append(sub_action)
        sub_action.set_sub_of(self)
        sub_action.set_main(main=self)

    def set_sub_of(self, action: Optional[AbstractAction]):
        self._sub_of = action

    def add_child(
        self,
        action: AbstractAction,
        insert_sibling: AbstractAction,
    ):
        if insert_sibling:
            if insert_sibling.id == self.id:
                # new first
                self._children.insert(0, action)
            else:
                self._insert_child_at_action_id(
                    action=action, insert_at_id=insert_sibling.id
                )
        else:
            self._children.append(action)

        print("Added child, current children:")
        self._print_child()

    def update_child_with_id(self, id: str, action: AbstractAction):
        child_index = self._get_child_index_by_id(action_id=id)
        if child_index != -1:
            self._children[child_index] = action
            print(f"Updated {child_index} child of {self.create_description_text()}")

    def remove_child(self, action: AbstractAction):
        index = -1
        child_index = 0
        for child_action in self._children:
            if child_action.id == action.id:
                index = child_index
                break
            child_index = child_index + 1
        if index != -1:
            del self._children[index]

        print("Removed child, current children:")
        self._print_child()

    def swap_child_actions(self, child_action1_id: str, child_action2_id: str):
        index1 = self._get_child_index_by_id(action_id=child_action1_id)
        index2 = self._get_child_index_by_id(action_id=child_action2_id)
        if index1 != -1 and index2 != -1:
            temp = self._children[index1]
            self._children[index1] = self._children[index2]
            self._children[index2] = temp

    def create_data(self, saver: ActionSaver) -> Dict[str, Any]:
        data = super().create_data(saver=saver)
        parent_id = ""
        main_id = ""
        sub_action_ids: List[str] = []
        sub_of_id = ""
        if self._parent:
            parent_id = self._parent.id
        if self._main:
            main_id = self._main.id
        if self.has_sub_actions:
            for sub_action in self._sub_actions:
                sub_action_ids.append(sub_action.id)
        if self._sub_of:
            sub_of_id = self._sub_of.id
        data["parent_id"] = parent_id
        data["main_id"] = main_id
        data["sub_action_ids"] = sub_action_ids
        data["sub_of_id"] = sub_of_id

        return data

    def _get_child_index_by_id(self, action_id: str) -> int:
        index = 0
        for child in self._children:
            if child.id == action_id:
                return index
            index = index + 1
        return -1

    def _print_child(self):
        i = 0
        for child in self._children:
            print(f"   [{i}] {child.create_description_text()}")
            i = i + 1

    def _insert_child_at_action_id(self, action: AbstractAction, insert_at_id: str):
        index = -1
        child_index = 0
        for child_action in self._children:
            if child_action.id == insert_at_id:
                index = child_index + 1
                break
            child_index = child_index + 1
        if index != -1:
            self._children.insert(index, action)
        else:
            self._children.append(action)

    def _copy_children_actions(self, new_parent: AbstractAction):
        for child_action in self._children:
            print(f"Copying children...")
            copy_child_action = copy.deepcopy(child_action)
            new_parent.add_child(copy_child_action, None)
            copy_child_action.set_parent(new_parent)

    def _copy_sub_actions(self, new_main: AbstractAction):
        for sub_action in self._sub_actions:
            new_main.add_sub_action(copy.deepcopy(sub_action))
