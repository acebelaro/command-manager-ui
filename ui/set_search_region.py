from PyQt6.QtWidgets import QLineEdit

from common.point import Rect
from ui.screen_region_capture import ScreenRegionCapture


class SearchRegion(ScreenRegionCapture):
    def __init__(
        self,
        editX: QLineEdit,
        editY: QLineEdit,
        editWidth: QLineEdit,
        editHeight: QLineEdit,
    ):
        super().__init__()

        self._editX = editX
        self._editY = editY
        self._editWidth = editWidth
        self._editHeight = editHeight

    def _report_screen_capture(self, capture_rect: Rect):
        self._editX.setText(str(capture_rect.x))
        self._editY.setText(str(capture_rect.y))
        self._editWidth.setText(str(capture_rect.width))
        self._editHeight.setText(str(capture_rect.height))
