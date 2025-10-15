import json
import os
from pathlib import Path
import shutil
from typing import Any, Callable, Dict, List, NamedTuple
import uuid

from record.action import Action, ActionReadData, ActionRunner, ActionSaver, ActionType
from record.check_image_action import (
    CheckImageAction,
    CheckImageActionElse,
    CheckImageActionEnd,
)
from record.loop_action import LoopAction, LoopEndAction
from record.script_play_action import ScriptPlayAction
from record.key_press_action import KeyPressAction
from record.mouse_click_action import MouseClickAction
from record.mouse_move_action import MouseMoveAction
from record.script_play_action import ScriptPlayAction
from record.stop_script_action import StopScriptAction
from record.variable_set_action import VariableSetAction
from record.variable_check_action import (
    CheckVariableActionElse,
    CheckVariableActionEnd,
    VariableCheckAction,
)
from ui.message_window import MessageWindow
from utils.zip_file import unzip_file, zip_files

ACTION_FILE_EXTENSION = ".ran"
ACTION_DATA_JSON_FILE_NAME = "actions.json"

ACTION_CREATOR_MAP: Dict[ActionType, Callable[[str, Dict[str, Any]], Action]] = {
    ActionType.KEY_PRESS: KeyPressAction.create_action_from_data,
    ActionType.MOUSE_CLICK: MouseClickAction.create_action_from_data,
    ActionType.MOUSE_MOVE: MouseMoveAction.create_action_from_data,
    ActionType.CHECK_IMAGE: CheckImageAction.create_action_from_data,
    ActionType.CHECK_IMAGE_ELSE: CheckImageActionElse.create_action_from_data,
    ActionType.CHECK_IMAGE_END: CheckImageActionEnd.create_action_from_data,
    ActionType.SCRIPT_PLAY: ScriptPlayAction.create_action_from_data,
    ActionType.LOOP: LoopAction.create_action_from_data,
    ActionType.LOOP_END: LoopEndAction.create_action_from_data,
    ActionType.STOP_SCRIPT: StopScriptAction.create_action_from_data,
    ActionType.VARIABLE_SET: VariableSetAction.create_action_from_data,
    ActionType.CHECK_VARIABLE: VariableCheckAction.create_action_from_data,
    ActionType.CHECK_VARIABLE_ELSE: CheckVariableActionElse.create_action_from_data,
    ActionType.CHECK_VARIABLE_END: CheckVariableActionEnd.create_action_from_data,
}

ACTION_TYPE_SKIP_ADD_AS_CHILD: List[ActionType] = [
    ActionType.CHECK_IMAGE_END,
    ActionType.LOOP_END,
    ActionType.CHECK_VARIABLE_END,
]


class ActionReaderActionFileDoesNotExistError(Exception):

    def __init__(self, action_file: Path):
        super().__init__(f"Action file '{action_file.as_posix()}' does not exist.")


class ActionReaderReadError(Exception):

    def __init__(self, action_file: Path):
        super().__init__(f"Error in reading action file '{action_file.as_posix()}'.")


class ActionReaderWriteError(Exception):

    def __init__(self, action_file: Path):
        super().__init__(f"Error in writing action file '{action_file.as_posix()}'.")


class ActionFileData(NamedTuple):
    actions: List[Action]
    errors: List[str] = []


class ActionFileReaderWriter:

    @staticmethod
    def read_action_file(
        action_file: Path,
        script_runner: Callable[[Path, ActionRunner], None],
    ) -> ActionFileData:
        if action_file.exists():
            print(f"Reading action file '{action_file.as_posix()}'")
            try:
                errors: List[str] = []
                temporary_unzip_directory = Path(os.getcwd()).joinpath(
                    str(uuid.uuid4())
                )
                unzip_file(
                    zip_file_path=action_file, dest_dir=temporary_unzip_directory
                )

                action_json_file = temporary_unzip_directory.joinpath(
                    ACTION_DATA_JSON_FILE_NAME
                )
                if action_json_file.exists():
                    print(
                        f"Reading action data json file '{action_json_file.as_posix()}'"
                    )

                    actions: List[Action] = []
                    with open(action_json_file.as_posix(), "r") as f:
                        action_json_file_data = json.load(f)

                        action_read_data = ActionReadData(
                            resources_path=temporary_unzip_directory,
                        )

                        if "actions" in action_json_file_data:
                            actions = (
                                ActionFileReaderWriter._get_actions_from_action_data(
                                    actions_data=action_json_file_data["actions"],
                                    script_runner=script_runner,
                                    action_read_data=action_read_data,
                                )
                            )

                            if len(action_read_data.errors) > 0:
                                errors.extend(action_read_data.errors)
                                error_text = str.join("\r\n", action_read_data.errors)
                                MessageWindow.show_error(error_text)

                    print(f"Read complete")

                shutil.rmtree(temporary_unzip_directory.as_posix())

                return ActionFileData(actions=actions, errors=errors)
            except Exception as error:
                print(error)
                raise ActionReaderReadError(action_file=action_file)
        else:
            raise ActionReaderActionFileDoesNotExistError(action_file=action_file)

    @staticmethod
    def write_action_file(
        action_file_data: ActionFileData,
        action_file: Path,
    ):
        try:
            save_directory = action_file.parent
            action_json_file = save_directory.joinpath("actions.json")
            with open(action_json_file.as_posix(), "w") as f:
                data = {}
                saver = ActionSaver(save_file=action_file)
                all_action_data = []
                for action in action_file_data.actions:
                    action_data = ActionFileReaderWriter._create_action_save_data(
                        action=action,
                        saver=saver,
                    )
                    all_action_data.extend(action_data)

                data["actions"] = all_action_data
                json.dump(data, f, indent=4)

            print(f"Saved action data to {action_json_file.as_posix()}")

            if action_file.suffix != ACTION_FILE_EXTENSION:
                name = f"{action_file.name}{ACTION_FILE_EXTENSION}"
                action_file = action_file.parent.joinpath(name)
            files_to_zip: List[Path] = []
            files_to_zip.append(action_json_file)
            files_to_zip.extend(saver.resources)
            zip_files(
                zip_filename=action_file,
                files_to_zip=files_to_zip,
            )

            print(f"Saved action file {action_file.as_posix()}")

            # delete resources since already zipped
            for file in files_to_zip:
                os.remove(file.as_posix())

        except Exception as error:
            print(error)
            raise ActionReaderWriteError(action_file=action_file)

    @staticmethod
    def _create_action_save_data(action: Action, saver: ActionSaver) -> List[Any]:
        action_data = []
        action.prepare_for_saving(saver=saver)
        action_data.append(action.create_data(saver=saver))

        if action.has_children:
            for child_action in action.children:
                child_action_data = ActionFileReaderWriter._create_action_save_data(
                    action=child_action, saver=saver
                )
                action_data.extend(child_action_data)

        if action.has_sub_actions:
            for sub_action in action.sub_actions:
                sub_action_data = ActionFileReaderWriter._create_action_save_data(
                    action=sub_action, saver=saver
                )
                action_data.extend(sub_action_data)

        return action_data

    @staticmethod
    def _get_actions_from_action_data(
        actions_data: Dict[str, Any],
        script_runner: Callable[[Path, ActionRunner], None],
        action_read_data: ActionReadData,
    ) -> List[Action]:
        actions: List[Action] = []
        all_actions: List[Action] = []
        for action_data in actions_data:
            action = ActionFileReaderWriter._create_action_from_action_data(
                action_data=action_data,
                all_actions=all_actions,
                action_read_data=action_read_data,
            )
            if action:
                all_actions.append(action)

                if action.type == ActionType.SCRIPT_PLAY:
                    script_play_action: ScriptPlayAction = action
                    script_play_action.set_script_runner(script_runner=script_runner)

                if action.parent is None and action.is_sub_action == False:
                    print(f"Adding '{action.create_description_text()}' from read.")
                    actions.append(action)

        return actions

    @staticmethod
    def _create_action_from_action_data(
        action_data: Dict[str, Any],
        all_actions: List[Action],
        action_read_data: ActionReadData,
    ) -> Action:
        action: Action = None
        action_type = ActionType(action_data["type"])
        if action_type in ACTION_CREATOR_MAP:
            action = ACTION_CREATOR_MAP[action_type](
                action_data["id"],
                action_data,
                action_read_data,
            )
            enabled = True
            if "enabled" in action_data:
                enabled = action_data["enabled"]
            if action:
                action.enabled = enabled
                ActionFileReaderWriter._set_parent(
                    action_data=action_data, action=action, actions=all_actions
                )
                ActionFileReaderWriter._set_main(
                    action_data=action_data, action=action, actions=all_actions
                )
                ActionFileReaderWriter._set_sub_of(
                    action_data=action_data, action=action, actions=all_actions
                )
        return action

    @staticmethod
    def _set_parent(action_data: Dict[str, Any], action: Action, actions: List[Action]):
        parent_action = ActionFileReaderWriter._get_action_of_id_from_property(
            action_data=action_data,
            property="parent_id",
            actions=actions,
        )
        if parent_action:
            print(
                f"Setting {parent_action.create_description_text()} as parent of '{action.create_description_text()}'"
            )
            action.set_parent(parent=parent_action)
            if action.type not in ACTION_TYPE_SKIP_ADD_AS_CHILD:
                parent_action.add_child(action=action, insert_sibling=None)

    @staticmethod
    def _set_main(action_data: Dict[str, Any], action: Action, actions: List[Action]):
        main_action = ActionFileReaderWriter._get_action_of_id_from_property(
            action_data=action_data,
            property="main_id",
            actions=actions,
        )
        if main_action:
            print(
                f"Setting '{main_action.create_description_text()}' as main of '{action.create_description_text()}'"
            )
            action.set_main(main=main_action)

    @staticmethod
    def _set_sub_of(action_data: Dict[str, Any], action: Action, actions: List[Action]):
        main_action = ActionFileReaderWriter._get_action_of_id_from_property(
            action_data=action_data,
            property="sub_of_id",
            actions=actions,
        )
        if main_action:
            print(
                f"Setting '{action.create_description_text()}' as sub action of '{main_action.create_description_text()}'"
            )
            main_action.add_sub_action(sub_action=action)

    @staticmethod
    def _get_action_of_id_from_property(
        action_data: Dict[str, Any], property: str, actions: List[Action]
    ) -> Action:
        action = None
        if property in action_data and action_data[property] != "":
            action = next(
                (a for a in actions if a.id == action_data[property]),
                None,
            )
        return action
