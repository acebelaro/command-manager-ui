from typing import Callable, List, Optional

from PyQt6.QtWidgets import (
    QCheckBox,
    QPushButton,
    QLineEdit,
    QDialog,
)
from PyQt6.QtGui import QIntValidator, QPixmap
from PyQt6.QtCore import Qt, QTimer

from common.image import ScreenImage
from common.point import Rect
from control.hw import MouseControl, ScreenControl
from record.action import DEFAULT_DELAY_MS
from record.check_image_action import (
    AfterImageFoundAction,
    CheckImageAction,
    CheckImageActionElse,
    CheckImageActionEnd,
    RegionSetting,
)
from ui.action_edit_modal import ActionEditModal
from ui.message_window import MessageWindow
from ui.qt.check_image import Ui_CheckImageEditModal
from ui.qt.set_region import Ui_SetRegionModal
from ui.screen_region_capture import ScreenRegionCapture
from ui.set_search_region import SearchRegion

DEFAULT_CHECK_IMAGE_CONFIDENCE = 98
DEFAULT_TIMEOUT_MS = 100


class SetRegionModal(QDialog):

    def __init__(
        self,
    ):
        super().__init__()
        self._ui = Ui_SetRegionModal()
        self._ui.setupUi(self)
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._update_position)

        self._ui.editRegionX.setReadOnly(True)
        self._ui.editRegionY.setReadOnly(True)
        self._ui.editRegionWidth.setReadOnly(True)
        self._ui.editRegionHeight.setReadOnly(True)

        self._ui.btnOK.clicked.connect(self._ok)
        self._ui.btnCancel.clicked.connect(self._cancel)

    @property
    def _x(self) -> int:
        try:
            return int(self._ui.editRegionX.text())
        except:
            return -1

    @property
    def _y(self) -> int:
        try:
            return int(self._ui.editRegionY.text())
        except:
            return -1

    @property
    def _width(self) -> int:
        try:
            return int(self._ui.editRegionWidth.text())
        except:
            return -1

    @property
    def _height(self) -> int:
        try:
            return int(self._ui.editRegionHeight.text())
        except:
            return -1

    def show(self, rect: Rect):
        self._timer.start(50)  # update every 50 millisecond
        if rect:
            self.move(rect.x, rect.y)
            self.resize(rect.width, rect.height)
        return self.exec()

    def get_rect(self) -> Rect:
        if self._x != -1 and self._y != -1 and self._width != -1 and self._height != -1:
            return Rect(
                x=self._x,
                y=self._y,
                width=self._width,
                height=self._height,
            )
        return None

    def closeEvent(self, event):
        self._timer.stop()

    def _update_position(self):
        self._ui.editRegionX.setText(str(self.pos().x()))
        self._ui.editRegionY.setText(str(self.pos().y()))
        self._ui.editRegionWidth.setText(str(self.size().width()))
        self._ui.editRegionHeight.setText(str(self.size().height()))

    def _ok(self):
        self.accept()

    def _cancel(self):
        self.reject()


class RegionControlSetting:

    def __init__(
        self,
        checkFindInRegion: QCheckBox,
        btnSetRegion: QPushButton,
        editRegionX: QLineEdit,
        editRegionY: QLineEdit,
        editRegionWidth: QLineEdit,
        editRegionHeight: QLineEdit,
    ):
        self._checkFindInRegion = checkFindInRegion
        self._btnSetRegion = btnSetRegion
        self._editRegionX = editRegionX
        self._editRegionY = editRegionY
        self._editRegionWidth = editRegionWidth
        self._editRegionHeight = editRegionHeight

        self._editRegionX.setReadOnly(True)
        self._editRegionY.setReadOnly(True)
        self._editRegionWidth.setReadOnly(True)
        self._editRegionHeight.setReadOnly(True)

        self._checkFindInRegion.clicked.connect(self._use_update)
        self._btnSetRegion.clicked.connect(self._set_region)

        self._set_search_region = SearchRegion(
            editX=self._editRegionX,
            editY=self._editRegionY,
            editWidth=self._editRegionWidth,
            editHeight=self._editRegionHeight,
        )

        self._current_region_setting: RegionSetting = None

        self._use_update()

    @property
    def _x(self) -> int:
        try:
            return int(self._editRegionX.text())
        except:
            return -1

    @property
    def _y(self) -> int:
        try:
            return int(self._editRegionY.text())
        except:
            return -1

    @property
    def _width(self) -> int:
        try:
            return int(self._editRegionWidth.text())
        except:
            return -1

    @property
    def _height(self) -> int:
        try:
            return int(self._editRegionHeight.text())
        except:
            return -1

    def set_value(self, region_setting: RegionSetting):
        self._current_region_setting = region_setting
        if self._current_region_setting:
            self._checkFindInRegion.setChecked(self._current_region_setting.use)
            self._set_rect(rect=self._current_region_setting.rect)
            self._use_update()
        else:
            self.clear()

    def get_setting(self) -> RegionSetting:
        if self._x != -1 and self._y != -1 and self._width != -1 and self._height != -1:
            return RegionSetting(
                use=self._checkFindInRegion.isChecked(),
                rect=Rect(
                    x=self._x,
                    y=self._y,
                    width=self._width,
                    height=self._height,
                ),
            )
        return None

    def clear(self):
        self._checkFindInRegion.setChecked(False)
        self._editRegionX.setText("")
        self._editRegionY.setText("")
        self._editRegionWidth.setText("")
        self._editRegionHeight.setText("")
        self._use_update()

    def _set_rect(self, rect: Rect):
        self._editRegionX.setText(str(rect.x))
        self._editRegionY.setText(str(rect.y))
        self._editRegionWidth.setText(str(rect.width))
        self._editRegionHeight.setText(str(rect.height))

    def _use_update(self):
        enabled = self._checkFindInRegion.isChecked()
        self._btnSetRegion.setEnabled(enabled)
        self._editRegionX.setEnabled(enabled)
        self._editRegionY.setEnabled(enabled)
        self._editRegionWidth.setEnabled(enabled)
        self._editRegionHeight.setEnabled(enabled)

    def _set_region(self):
        rect = None
        if self._current_region_setting:
            rect = self._current_region_setting.rect
        result = self._set_search_region.show(rect=rect)
        if result == QDialog.DialogCode.Accepted:
            # update current setting
            self._current_region_setting = self.get_setting()
        else:
            # revert rect
            if self._current_region_setting:
                self._set_rect(rect=self._current_region_setting.rect)


class ImageSelectButton:

    def __init__(
        self,
        button: QPushButton,
        index: int,
        image_button_selected: Callable[[int], None],
    ):
        self._button = button
        self._index = index
        self._button.setObjectName("imageButton")
        self._button.clicked.connect(lambda: image_button_selected(index))

    def show(self):
        self._button.setEnabled(True)
        self._button.setVisible(True)

    def hide(self):
        self._button.setEnabled(False)
        self._button.setVisible(False)

    def set_as_selected(self):
        self._button.setProperty("class", "button-selected")
        self._button.setStyleSheet(
            """
    .button {
    }

    .button-selected {
        font-weight: bold;
        color: blue;   
    }
"""
        )

    def clear_selection(self):
        self._button.setProperty("class", "button")
        self._button.setStyleSheet(
            """
    .button {
    }

    .button-selected {
        font-weight: bold;
        color: blue;   
    }
"""
        )


class ImageSelectButtonGroup:

    def __init__(
        self,
        buttons: List[QPushButton],
        set_immage_display: Callable[[Optional[ScreenImage]], None],
    ):
        self._set_immage_display = set_immage_display
        self._image_select_buttons: List[ImageSelectButton] = []
        self._screen_images: List[Optional[ScreenImage]] = []
        self._current_index = 0
        self._active_screen_image_count = 1

        index = 0
        for button in buttons:
            image_select_button = ImageSelectButton(
                button=button,
                index=index,
                image_button_selected=self._image_button_selected,
            )
            self._image_select_buttons.append(image_select_button)
            self._screen_images.append(None)
            index = index + 1
        self._image_select_buttons[0].show()
        self._select_button_selected(index=self._current_index)

    @property
    def images(self) -> List[ScreenImage]:
        return [s for s in self._screen_images if s and s.image_as_pixmap]

    @property
    def current_image(self) -> Optional[ScreenImage]:
        if self._current_index != -1:
            return self._screen_images[self._current_index]
        return None

    @property
    def _slot_count(self) -> int:
        return len(self._image_select_buttons)

    def add_new_image_slot(self):
        if self._active_screen_image_count < self._slot_count:
            # add if current image is alreaduy set
            if self.current_image:
                self._image_select_buttons[self._active_screen_image_count].show()
                self._screen_images[self._active_screen_image_count] = None
                self._set_current_index(index=self._active_screen_image_count)
                self._active_screen_image_count = self._active_screen_image_count + 1
            else:
                MessageWindow.show_error(
                    f"Set current image first before adding new image"
                )
        else:
            MessageWindow.show_error(f"Only up to {self._slot_count} can be added!")

    def set_image_of_current_selected(self, screen_image: ScreenImage):
        if self._current_index != -1:
            self._screen_images[self._current_index] = screen_image
            self._set_immage_display(screen_image)

    def set_images(self, screen_images: List[ScreenImage]):
        self.clear()
        screen_image_count = len(screen_images)
        if screen_image_count > 0:
            for index in range(self._slot_count):
                if index < screen_image_count:
                    self._screen_images[index] = screen_images[index]
                    self._image_select_buttons[index].show()
                else:
                    self._screen_images[index] = None
                    self._image_select_buttons[index].hide()

            self._active_screen_image_count = screen_image_count
            self._set_current_index(index=0)
        else:
            pass

    def delete_image_of_current_selected(self):
        if self._current_index != -1:
            if self._active_screen_image_count > 1:
                index_to_show_after_delete = self._current_index - 1

                del self._screen_images[self._current_index]
                self._screen_images.append(None)
                self._active_screen_image_count = self._active_screen_image_count - 1

                if index_to_show_after_delete < 0:
                    index_to_show_after_delete = 0

                # hide last button
                self._image_select_buttons[self._active_screen_image_count].hide()

                self._set_current_index(index=index_to_show_after_delete)
            else:
                MessageWindow.show_error(f"Cannot delete last image slot")

    def clear(self):
        self._current_index = 0
        self._active_screen_image_count = 1
        self._set_immage_display(None)

        for i in range(self._slot_count):
            self._screen_images[i] = None
            self._image_select_buttons[i].hide()
        self._image_select_buttons[0].show()

        self._select_button_selected(index=self._current_index)

    def _image_button_selected(self, index: int):
        self._set_current_index(index=index)

    def _set_current_index(self, index: int):
        print(f"Setting index to {index}")
        self._current_index = index
        self._select_button_selected(index=self._current_index)
        screen_image = self._screen_images[self._current_index]
        self._set_immage_display(screen_image)

    def _select_button_selected(self, index: int):
        for i in range(self._slot_count):
            if i == index:
                self._image_select_buttons[i].set_as_selected()
            else:
                self._image_select_buttons[i].clear_selection()


class CheckImageEditModal(ActionEditModal):

    def __init__(self):
        super().__init__(
            window_title="Check Image",
        )

        self._ui = Ui_CheckImageEditModal()
        self._ui.setupUi(self)

        self._image_capture = ScreenRegionCapture()
        self._loaded_else_action: CheckImageActionElse = None
        self._loaded_end_action: CheckImageActionEnd = None

        self._image_select_button_group = ImageSelectButtonGroup(
            buttons=[
                self._ui.btnImage1,
                self._ui.btnImage2,
                self._ui.btnImage3,
                self._ui.btnImage4,
                self._ui.btnImage5,
            ],
            set_immage_display=self._set_target_screen_image,
        )

        self._ui.labelImageDisplay.setStyleSheet("border: 1px solid black;")
        self._ui.labelImageDisplay.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._ui.editDelay.setText(f"{DEFAULT_DELAY_MS}")

        self._ui.btnSetImage.clicked.connect(self._set_image)
        self._ui.btnCheckTargetOnScreen.clicked.connect(self._check_target_on_screen)
        self._ui.btnOK.clicked.connect(self._add)
        self._ui.btnCancel.clicked.connect(self._cancel)
        self._ui.btnAddImage.clicked.connect(
            self._image_select_button_group.add_new_image_slot
        )
        self._ui.btnDeleteImage.clicked.connect(
            self._image_select_button_group.delete_image_of_current_selected
        )

        self._ui.editConfidence.setValidator(QIntValidator(0, 100))
        self._ui.editDelay.setValidator(QIntValidator())
        self._ui.editTimeOut.setValidator(QIntValidator(0, 10000))

        self._after_action_selections = [x.value for x in list(AfterImageFoundAction)]
        self._ui.selectAfterFoundAction.addItems(self._after_action_selections)

        self._region_setting = RegionControlSetting(
            checkFindInRegion=self._ui.checkFindInRegion,
            btnSetRegion=self._ui.btnSetRegion,
            editRegionX=self._ui.editRegionX,
            editRegionY=self._ui.editRegionY,
            editRegionWidth=self._ui.editRegionWidth,
            editRegionHeight=self._ui.editRegionHeight,
        )

        self.setWindowTitle(self._window_title)

    def clear(self) -> str:
        self._loaded_action = None
        self._loaded_else_action = None
        self._loaded_end_action = None
        self._ui.editConfidence.setText(f"{DEFAULT_CHECK_IMAGE_CONFIDENCE}")
        self._ui.selectAfterFoundAction.setCurrentText(self._after_action_selections[0])
        self._ui.editDelay.setText(f"{DEFAULT_DELAY_MS}")
        self._ui.editTimeOut.setText(f"{DEFAULT_TIMEOUT_MS}")
        self._ui.labelImageDisplay.clear()
        self._ui.labelImageDisplay.setText("No image")
        self._region_setting.clear()
        self._image_select_button_group.clear()

    def load_action(self, action: CheckImageAction) -> str:
        self._image_select_button_group.clear()
        self._loaded_action = action
        self._loaded_else_action = action.sub_actions[0]
        self._loaded_end_action = action.sub_actions[1]
        if action.target_images_count > 0:
            self._image_select_button_group.set_images(
                screen_images=action.target_images
            )
        self._ui.editConfidence.setText(f"{action.confidence}")
        self._ui.editTimeOut.setText(f"{action.time_out_ms}")
        self._ui.selectAfterFoundAction.setCurrentText(
            action.after_image_found_action.value
        )
        self._ui.editDelay.setText(f"{action.delay_ms}")
        self._region_setting.set_value(region_setting=action.region)

    def get_error(self):
        error = ""
        if len(self._image_select_button_group.images) == 0:
            error = "Set image to check."
        elif self._ui.editConfidence.text() == "":
            error = "Confidence % not set"
        return error

    def get_action(self) -> CheckImageAction:

        confidence = int(self._ui.editConfidence.text())
        region_setting = self._region_setting.get_setting()
        after_image_found_action = AfterImageFoundAction(
            self._ui.selectAfterFoundAction.currentText()
        )
        delay_ms = ActionEditModal._get_ms_from_line_edit(
            line_edit=self._ui.editDelay
        )
        time_out_ms_text = self._ui.editTimeOut.text()
        if len(time_out_ms_text) == 0:
            time_out_ms_text = "0"
        time_out_ms = int(time_out_ms_text)
        if self._loaded_action:
            self._loaded_action.target_images = self._image_select_button_group.images
            self._loaded_action.region = region_setting
            self._loaded_action.confidence = confidence
            self._loaded_action.time_out_ms = time_out_ms
            self._loaded_action.after_image_found_action = after_image_found_action
            self._loaded_action.delay_ms = delay_ms

            return self._loaded_action
        else:
            check_image_action = CheckImageAction(
                id="",
                target_images=self._image_select_button_group.images,
                region=region_setting,
                confidence=confidence,
                time_out_ms=time_out_ms,
                after_image_found_action=after_image_found_action,
                delay_ms=delay_ms,
            )

            check_image_else_action = CheckImageActionElse(id="")
            check_image_action.add_sub_action(sub_action=check_image_else_action)

            check_image_end_action = CheckImageActionEnd(id="")
            check_image_action.add_sub_action(sub_action=check_image_end_action)

            return check_image_action

    def _set_image(self):
        result = self._image_capture.show(rect=None)
        if result == QDialog.DialogCode.Accepted:
            target_image = ScreenControl.take_screen_shot(
                region_rect=self._image_capture.rect_result,
            )
            screen_image = ScreenImage()
            screen_image.set_image(image=target_image)
            self._image_select_button_group.set_image_of_current_selected(
                screen_image=screen_image
            )

    def _check_target_on_screen(self):
        current_selected_image = self._image_select_button_group.current_image
        if current_selected_image and current_selected_image.image_as_pixmap:
            confidence_text = self._ui.editConfidence.text()

            confidence = 0
            if confidence_text != "":
                confidence = int(confidence_text)

            region_rect = None
            region = self._region_setting.get_setting()
            if region and region.use:
                region_rect = region.rect

            location = ScreenControl.find_image_in_screen(
                image=current_selected_image.image,
                region_rect=region_rect,
                confidence=confidence,
            )
            if location:
                MouseControl.move(
                    x=location.x,
                    y=location.y,
                )

    def _set_target_screen_image(self, screen_image: ScreenImage):
        if screen_image and screen_image.image_as_pixmap:
            self._display_image(image_pixmap=screen_image.image_as_pixmap)
        else:
            self._ui.labelImageDisplay.clear()
            self._ui.labelImageDisplay.setText("No image")

    def _display_image(self, image_pixmap: QPixmap):
        try:
            if image_pixmap is None or image_pixmap.isNull():
                self._ui.labelImageDisplay.setText("Failed to load image.")
                return False
            else:
                image_size = image_pixmap.size()
                display_size = self._ui.labelImageDisplay.size()

                # scale if larger
                if (
                    image_size.width() > display_size.width()
                    or image_size.height() > display_size.height()
                ):
                    # Scale pixmap to fit label while keeping aspect ratio
                    scaled_pixmap = image_pixmap.scaled(
                        self._ui.labelImageDisplay.size(),
                        Qt.AspectRatioMode.KeepAspectRatio,
                        Qt.TransformationMode.SmoothTransformation,
                    )
                    self._ui.labelImageDisplay.setPixmap(scaled_pixmap)
                else:
                    self._ui.labelImageDisplay.setPixmap(image_pixmap)
        except Exception as error:
            print("Error in setting and displaying image")
            print(error)
