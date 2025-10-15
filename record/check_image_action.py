from enum import Enum
import copy
import time
from typing import Any, Dict, List, NamedTuple
import uuid
from common.image import ScreenImage
from common.point import Point, Rect
from control.hw import MouseControl, ScreenControl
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


class AfterImageFoundAction(Enum):
    DO_NOTHING = "Do nothing"
    MOVE_MOUSE_ONLY = "Move mouse"
    MOVE_MOUSE_AND_CLICK = "Move mouse and click"


class RegionSetting(NamedTuple):
    use: bool
    rect: Rect


class CheckImageActionEnd(EndAction):

    def __init__(
        self,
        id: str,
        delay_ms=DEFAULT_DELAY_MS,
    ):
        super().__init__(
            id=id,
            type=ActionType.CHECK_IMAGE_END,
            name="End Check Image",
            delay_ms=delay_ms,
        )

    @staticmethod
    def create_action_from_data(
        id: str, data: Dict[str, Any], read_data: ActionReadData
    ):
        delay_ms = data["delay"]
        return CheckImageActionEnd(
            id=id,
            delay_ms=delay_ms,
        )

    def __deepcopy__(self, memo):
        check_image_end_action = CheckImageActionEnd(
            id="",
            delay_ms=self._delay_ms,
        )
        check_image_end_action.enabled = self._enabled
        return check_image_end_action


class CheckImageActionElse(ElseAction):

    def __init__(
        self,
        id: str,
        delay_ms=DEFAULT_DELAY_MS,
    ):
        super().__init__(
            id=id,
            type=ActionType.CHECK_IMAGE_ELSE,
            name="Else",
            delay_ms=delay_ms,
        )

    @staticmethod
    def create_action_from_data(
        id: str, data: Dict[str, Any], read_data: ActionReadData
    ):
        delay_ms = data["delay"]
        return CheckImageActionElse(
            id=id,
            delay_ms=delay_ms,
        )

    def __deepcopy__(self, memo):
        check_image_else_action = CheckImageActionElse(
            id="",
            delay_ms=self._delay_ms,
        )
        check_image_else_action.enabled = self._enabled
        self._copy_children_actions(new_parent=check_image_else_action)
        return check_image_else_action


class CheckImageAction(IfAction):

    def __init__(
        self,
        id: str,
        target_images: List[ScreenImage],
        region: RegionSetting,
        confidence: int,
        time_out_ms: int,
        after_image_found_action: AfterImageFoundAction,
        delay_ms=DEFAULT_DELAY_MS,
    ):
        super().__init__(
            id=id,
            type=ActionType.CHECK_IMAGE,
            delay_ms=delay_ms,
        )
        self._target_images = target_images
        self._region = region
        self._confidence = confidence
        self._time_out_ms = time_out_ms
        self._after_image_found_action = after_image_found_action

    @property
    def target_images(self) -> List[ScreenImage]:
        return self._target_images

    @target_images.setter
    def target_images(self, value: List[ScreenImage]):
        self._target_images = value

    @property
    def target_images_count(self) -> int:
        return len(self._target_images)

    @property
    def region(self) -> RegionSetting:
        return self._region

    @region.setter
    def region(self, value: RegionSetting):
        self._region = value

    @property
    def confidence(self) -> int:
        return self._confidence

    @confidence.setter
    def confidence(self, value: int):
        self._confidence = value

    @property
    def time_out_ms(self) -> int:
        return self._time_out_ms

    @time_out_ms.setter
    def time_out_ms(self, value: int):
        self._time_out_ms = value

    @property
    def after_image_found_action(self) -> AfterImageFoundAction:
        return self._after_image_found_action

    @after_image_found_action.setter
    def after_image_found_action(self, value: AfterImageFoundAction):
        self._after_image_found_action = value

    def create_description_text(self) -> str:
        action_texts: List[str] = ["Check Image"]
        if self._region and self._region.use:
            rect = self._region.rect
            action_texts.append(
                f"at ({rect.x},{rect.y}) size [{rect.width}x{rect.height}]"
            )
        if self._after_image_found_action == AfterImageFoundAction.MOVE_MOUSE_AND_CLICK:
            action_texts.append("and click image")
        elif self._after_image_found_action == AfterImageFoundAction.MOVE_MOUSE_ONLY:
            action_texts.append("and move mouse to image")

        return str.join(" ", action_texts)

    def _check_condition(self, runner: ActionRunner) -> bool:
        point = self._wait_for_image()
        if point:
            print(f"Image found at {point.x}, {point.y}")
            if (
                self._after_image_found_action
                == AfterImageFoundAction.MOVE_MOUSE_AND_CLICK
            ):
                MouseControl.move(x=point.x, y=point.y)
                time.sleep(0.5)
                MouseControl.click()
            elif (
                self._after_image_found_action == AfterImageFoundAction.MOVE_MOUSE_ONLY
            ):
                MouseControl.move(x=point.x, y=point.y)
            return True
        return False

    @staticmethod
    def create_action_from_data(
        id: str, data: Dict[str, Any], read_data: ActionReadData
    ):
        try:
            action_data = data["action"]
            target_image_file_names: List[str] = []
            target_images: List[ScreenImage] = []
            time_out_ms = DEFAULT_DELAY_MS

            if "target_image_files" in action_data:
                target_image_file_names.extend(action_data["target_image_files"])
            elif "target_image_file" in action_data:
                target_image_file_names.append(action_data["target_image_file"])

            if "time_out_ms" in action_data:
                time_out_ms = action_data["time_out_ms"]

            for target_image_file_name in target_image_file_names:
                target_image = CheckImageAction._get_read_target_image(
                    read_data=read_data,
                    image_file_name=target_image_file_name,
                )
                if target_image:
                    target_images.append(target_image)

            region = None
            if "region" in action_data:
                rect = Rect(
                    x=action_data["region"]["x"],
                    y=action_data["region"]["y"],
                    width=action_data["region"]["width"],
                    height=action_data["region"]["height"],
                )
                region = RegionSetting(
                    use=action_data["region"]["use"],
                    rect=rect,
                )
            confidence = action_data["confidence"]
            after_image_found_action = AfterImageFoundAction(
                action_data["after_image_found_action"]
            )
            delay_ms = data["delay"]
            return CheckImageAction(
                id=id,
                target_images=target_images,
                region=region,
                confidence=confidence,
                time_out_ms=time_out_ms,
                after_image_found_action=after_image_found_action,
                delay_ms=delay_ms,
            )
        except:
            return None

    @staticmethod
    def _get_read_target_image(read_data: ActionReadData, image_file_name: str):
        image_file = read_data.resources_path.joinpath(image_file_name)
        target_image = None
        if image_file.exists():
            print(f"Image resources '{image_file.as_posix()}'")
            target_image = ScreenImage()
            target_image.set_image_by_file(image_file=image_file)
        else:
            missing_image_file_resource_error = (
                f"Image file does not exist '{image_file_name}'"
            )
            read_data.add_error(missing_image_file_resource_error)
        return target_image

    def _create_field_data(self, saver: ActionSaver) -> Dict[str, Any]:
        target_image_files: List[str] = []
        for target_image in self._target_images:
            target_image_file = f"{str(uuid.uuid4())}.png"
            target_image_files.append(target_image_file)

            image_file_path = saver.save_file.parent.joinpath(target_image_file)
            target_image.save_image(image_file_path=image_file_path)
            saver.add_resources(resource=image_file_path)
            print(f"Adding image check resource '{image_file_path.as_posix()}'")
        data = {
            "target_image_files": target_image_files,
            "after_image_found_action": self._after_image_found_action.value,
            "confidence": self._confidence,
            "time_out_ms": self._time_out_ms,
        }
        if self._region:
            data["region"] = {
                "use": self._region.use,
                "x": self._region.rect.x,
                "y": self._region.rect.y,
                "width": self._region.rect.width,
                "height": self._region.rect.height,
            }
        return data

    def _wait_for_image(self) -> Point:

        region_rect = None
        if self._region and self._region.use:
            region_rect = self._region.rect

        start = time.time()
        time_out_s = self._time_out_ms / 1000
        point = None

        while (
            point is None and (time.time() - start) < time_out_s
        ):  # 0.1 seconds = 100 ms
            image_index = 0
            while image_index < self.target_images_count:
                image = self._target_images[image_index]
                point = ScreenControl.find_image_in_screen(
                    image=image.image,
                    confidence=self._confidence,
                    region_rect=region_rect,
                )
                if point:
                    break
                image_index = image_index + 1

        return point

    def __deepcopy__(self, memo):

        target_images: List[ScreenImage] = []
        for target_image in self.target_images:
            target_images.append(target_image.copy())

        check_image_action = CheckImageAction(
            id="",
            target_images=target_images,
            region=copy.deepcopy(self._region),
            confidence=self._confidence,
            time_out_ms=self._time_out_ms,
            after_image_found_action=self._after_image_found_action,
            delay_ms=self._delay_ms,
        )
        check_image_action.enabled = self._enabled

        self._copy_children_actions(new_parent=check_image_action)
        self._copy_sub_actions(new_main=check_image_action)

        return check_image_action
