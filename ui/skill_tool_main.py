from datetime import datetime
import os
from pathlib import Path
import threading
import time
from typing import List
from PyQt6.QtCore import QObject
from PyQt6.QtGui import QIcon, QDoubleValidator
from PyQt6.QtWidgets import QLabel, QWidget, QLineEdit, QCheckBox
from PyQt6.QtWidgets import QMainWindow

from common.image import ScreenImage
from common.point import Rect
from control.hw import KeyConrol, ScreenControl
from ui.message_window import MessageWindow
from ui.resources import Resources
from ui.qt.skill_tool import Ui_SkillTool

KEYS: List[str] = [
    "1",
    "2",
    "3",
    "4",
    "5",
    "q",
    "w",
    "e",
    "r",
    "t",
]

SKILL_IMAGE_SIZE = 35
CONFIDENCE = 0.98


class SkillControl:

    def __init__(
        self,
        check_enabled: QCheckBox,
        label_skill_image: QLabel,
        edit_delay: QLineEdit,
        skill_key: str,
    ):
        self._check_enabled = check_enabled
        self._label_skill_image = label_skill_image
        self._edit_delay = edit_delay
        self._skill_key = skill_key

        self._skill_image = None
        self._next_cast_time = 0.0

        validator = QDoubleValidator(0.0, 30.0, 2)  # min, max, decimals
        validator.setNotation(QDoubleValidator.Notation.StandardNotation)
        self._edit_delay.setValidator(validator)
        self._edit_delay.setText("")
        self._check_enabled.setChecked(False)

    @property
    def has_image(self) -> bool:
        if self._skill_image != None:
            return True
        return False

    @property
    def is_enabled(self) -> bool:
        return self._check_enabled.isChecked()

    @property
    def _delay(self) -> float:
        try:
            delay_text = self._edit_delay.text()
            if delay_text != "":
                return float(delay_text)
        except:
            pass
        return 0.0

    def take_skill_image(self, x: int, y: int):
        region_rect = Rect(
            x=x,
            y=y,
            width=SKILL_IMAGE_SIZE,
            height=SKILL_IMAGE_SIZE,
        )
        first_skill_image = ScreenControl.take_screen_shot(region_rect=region_rect)
        self._skill_image = ScreenImage()
        self._skill_image.set_image(image=first_skill_image)
        self._label_skill_image.setPixmap(self._skill_image.image_as_pixmap)

    def reset(self):
        self._next_cast_time = 0.0
        self._delay_add_value = 0.0
        if self._delay > 0.0:
            self._delay_add_value = self._delay * 0.10
            if self._delay_add_value < 1.0:
                self._delay_add_value = 1.0

    def cast_skill(self):
        if self.is_enabled and self._skill_image:
            point = ScreenControl.find_image_in_screen2(
                image=self._skill_image.image,
                confidence=CONFIDENCE,
            )
            if point and self._check_by_next_cast_time():
                now = datetime.now()
                formatted_time = (
                    now.strftime("%H:%M:%S.") + f"{int(now.microsecond / 1000):03d}"
                )
                print(f"Press {self._skill_key} at {formatted_time}")
                KeyConrol.key_press(self._skill_key)
                if self._delay > 0.0:
                    dt = datetime.fromtimestamp(self._next_cast_time / 1000.0)
                    formatted_time = (
                        dt.strftime("%H:%M:%S.") + f"{int(dt.microsecond / 1000):03d}"
                    )
                    print(f"Next cast '{self._skill_key}' is {formatted_time}")

    def clear_image(self):
        self._skill_image = None
        self._edit_delay.setText("0.0")
        self._label_skill_image.setText("...")

    def set_checked(self, checked: bool):
        self._check_enabled.setChecked(checked)

    def set_enabled(self, enabled: bool):
        self._check_enabled.setEnabled(enabled)
        self._label_skill_image.setEnabled(enabled)
        self._edit_delay.setEnabled(enabled)

    def _check_by_next_cast_time(self) -> bool:
        if self._delay > 0.0:
            current_millis = int(time.time() * 1000)
            if self._next_cast_time <= current_millis:
                self._next_cast_time = (
                    (self._delay * 1000)
                    + current_millis
                    + (self._delay_add_value * 1000)
                )
                return True
            else:
                return False
        return True


class SkillToolRunner(QObject):

    def __init__(self):
        super().__init__()
        self._is_running_lock = threading.Lock()
        self._is_running = False

    @property
    def is_running(self) -> bool:
        return self._is_running

    def start(self, skill_controls: List[SkillControl]):
        with self._is_running_lock:
            self._is_running = True
        thread = threading.Thread(
            target=self._execute_run,
            args=(skill_controls,),
        )
        thread.start()

    def stop(self):
        with self._is_running_lock:
            self._is_running = False

    def _execute_run(self, skill_controls: List[SkillControl]):
        index = 0
        while True:
            is_running = False
            with self._is_running_lock:
                is_running = self._is_running
            if is_running:
                skill_control = skill_controls[index]
                skill_control.cast_skill()
            else:
                break
            index = index + 1
            if index >= len(skill_controls):
                index = 0


class SkillToolMainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self._ui = Ui_SkillTool()
        self._ui.setupUi(self)

        self._type_b_image = ScreenImage()
        self._type_b_image.set_image_by_file(
            image_file=Path(os.getcwd()).joinpath("resources", "type-b.png")
        )

        self._controls: List[QWidget] = [
            self._ui.btnGet,
            self._ui.btnClear,
        ]

        self._skill_controls: List[SkillControl] = [
            SkillControl(
                check_enabled=self._ui.checkSkill1,
                label_skill_image=self._ui.labelSkill1,
                edit_delay=self._ui.editDelay1,
                skill_key="1",
            ),
            SkillControl(
                check_enabled=self._ui.checkSkill2,
                label_skill_image=self._ui.labelSkill2,
                edit_delay=self._ui.editDelay2,
                skill_key="2",
            ),
            SkillControl(
                check_enabled=self._ui.checkSkill3,
                label_skill_image=self._ui.labelSkill3,
                edit_delay=self._ui.editDelay3,
                skill_key="3",
            ),
            SkillControl(
                check_enabled=self._ui.checkSkill4,
                label_skill_image=self._ui.labelSkill4,
                edit_delay=self._ui.editDelay4,
                skill_key="4",
            ),
            SkillControl(
                check_enabled=self._ui.checkSkill5,
                label_skill_image=self._ui.labelSkill5,
                edit_delay=self._ui.editDelay5,
                skill_key="5",
            ),
            SkillControl(
                check_enabled=self._ui.checkSkill6,
                label_skill_image=self._ui.labelSkill6,
                edit_delay=self._ui.editDelay6,
                skill_key="q",
            ),
            SkillControl(
                check_enabled=self._ui.checkSkill7,
                label_skill_image=self._ui.labelSkill7,
                edit_delay=self._ui.editDelay7,
                skill_key="w",
            ),
            SkillControl(
                check_enabled=self._ui.checkSkill8,
                label_skill_image=self._ui.labelSkill8,
                edit_delay=self._ui.editDelay8,
                skill_key="e",
            ),
            SkillControl(
                check_enabled=self._ui.checkSkill9,
                label_skill_image=self._ui.labelSkill9,
                edit_delay=self._ui.editDelay9,
                skill_key="r",
            ),
            SkillControl(
                check_enabled=self._ui.checkSkill10,
                label_skill_image=self._ui.labelSkill10,
                edit_delay=self._ui.editDelay10,
                skill_key="t",
            ),
        ]

        self._runner = SkillToolRunner()

        icon_file = Resources.get_resource(file=Path("icon.ico"))
        if icon_file:
            self.setWindowIcon(QIcon(icon_file.as_posix()))

        self._ui.btnGet.clicked.connect(self._get_button_clicked)
        self._ui.btnClear.clicked.connect(self._clear_button_clicked)
        self._ui.btnRun.clicked.connect(self._run_button_clicked)
        self._ui.btnCheckAll.clicked.connect(self._check_all_button_clicked)
        self._ui.btnUncheckAll.clicked.connect(self._uncheck_all_button_clicked)

    @property
    def _has_skill_images(self) -> bool:
        skill_control_with_images_and_enabled = [
            x for x in self._skill_controls if x.has_image and x.is_enabled
        ]
        if len(skill_control_with_images_and_enabled) > 0:
            return True
        return False

    def closeEvent(self, event):
        if self._runner.is_running:
            self._runner.stop()

    def _get_button_clicked(self):
        point = ScreenControl.find_image_in_screen2(
            image=self._type_b_image.image,
            confidence=CONFIDENCE,
            get_center=False,
            region_rect=None,
        )
        if point:
            x = point.x + 1
            y = point.y + 61
            index = 0
            while index < len(self._skill_controls):
                self._skill_controls[index].take_skill_image(x=x, y=y)
                y = y + 38
                index = index + 1
        else:
            MessageWindow.show_error("Reference image (type-b) not found in screen!")

    def _clear_button_clicked(self):
        for skill_control in self._skill_controls:
            skill_control.clear_image()

    def _run_button_clicked(self):
        if self._runner.is_running == False:
            if self._has_skill_images > 0:
                for skill_control in self._skill_controls:
                    skill_control.reset()
                self._runner.start(
                    skill_controls=self._skill_controls,
                )
                self._ui.btnRun.setText("STOP")
                self._set_conrol_enabled(enabled=False)
        else:
            self._runner.stop()
            self._ui.btnRun.setText("RUN")
            self._set_conrol_enabled(enabled=True)

    def _set_conrol_enabled(self, enabled: bool):
        for control in self._controls:
            control.setEnabled(enabled)
        for skill_control in self._skill_controls:
            skill_control.set_enabled(enabled=enabled)

    def _check_all_button_clicked(self):
        for skill_control in self._skill_controls:
            skill_control.set_checked(checked=True)

    def _uncheck_all_button_clicked(self):
        for skill_control in self._skill_controls:
            skill_control.set_checked(checked=False)
