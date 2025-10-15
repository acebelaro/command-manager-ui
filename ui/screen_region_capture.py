from PyQt6.QtWidgets import QDialog
from PyQt6.QtCore import Qt, QPoint, QTimer
from PyQt6.QtGui import QPainter, QColor, QKeyEvent

from common.point import Rect


class ScreenRegionCapture(QDialog):
    def __init__(
        self,
        min_width=10,
        min_height=10,
        max_width=-1,
        max_height=-1,
    ):
        super().__init__()

        self._min_width = min_width
        self._min_height = min_height

        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Dialog)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setModal(True)

        self.setMinimumSize(min_width, min_height)
        if max_width != -1 and max_height != -1:
            self.setMaximumSize(max_width, max_height)
        self.resize(300, 200)
        self.move(400, 250)

        self._dragging = False
        self._resizing = False
        self._drag_position = None
        self._resize_edge = None

        self._resize_margin = 10  # px around edges for resizing
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._update_position)

        self._rect_result: Rect = None

    @property
    def rect_result(self) -> Rect:
        return self._rect_result

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        color = QColor(0, 0, 0, 180)  # Semi-transparent black
        painter.setBrush(color)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawRoundedRect(self.rect(), 0, 0)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._resize_edge = self._detect_edge(event.pos())
            if self._resize_edge:
                self._resizing = True
                self._drag_position = event.globalPosition().toPoint()
            else:
                self._dragging = True
                self._drag_position = event.globalPosition().toPoint() - self.pos()

    def mouseMoveEvent(self, event):
        if self._resizing:
            self._resize_window(event.globalPosition().toPoint())
        elif self._dragging:
            self.move(event.globalPosition().toPoint() - self._drag_position)
        else:
            # Change cursor if near edge
            edge = self._detect_edge(event.pos())
            self._update_cursor(edge)

    def mouseReleaseEvent(self, event):
        self._dragging = False
        self._resizing = False
        self._resize_edge = None
        self._update_cursor(None)

    def keyPressEvent(self, event: QKeyEvent):
        key = event.key()
        if key == Qt.Key.Key_Enter or key == Qt.Key.Key_Return:
            self.accept()
            self._timer.stop()
            self._rect_result = Rect(
                x=self.pos().x(),
                y=self.pos().y(),
                width=self.size().width(),
                height=self.size().height(),
            )
        elif event.modifiers() & Qt.KeyboardModifier.ShiftModifier:
            resize = True
            width = self.size().width()
            height = self.size().height()
            if key == Qt.Key.Key_Right:
                # increase width
                width = width + 1
            elif key == Qt.Key.Key_Left:
                # decrease width
                if width > self._min_width:
                    width = width - 1
            elif key == Qt.Key.Key_Up:
                # decrease height
                if height > self._min_height:
                    height = height - 1
            elif key == Qt.Key.Key_Down:
                # increase height
                height = height + 1
            else:
                resize = False
            if resize:
                geom = self.geometry()
                geom.setWidth(width)
                geom.setHeight(height)
                self.setGeometry(geom)
        elif key == Qt.Key.Key_Escape:
            self.reject()
            self._timer.stop()
            self._rect_result = None
        elif key == Qt.Key.Key_Right:
            x = self.pos().x()
            new_x = x + 1
            self.move(new_x, self.pos().y())
        elif key == Qt.Key.Key_Left:
            x = self.pos().x()
            new_x = x - 1
            self.move(new_x, self.pos().y())
        elif key == Qt.Key.Key_Up:
            y = self.pos().y()
            new_y = y - 1
            self.move(self.pos().x(), new_y)
        elif key == Qt.Key.Key_Down:
            y = self.pos().y()
            new_y = y + 1
            self.move(self.pos().x(), new_y)

    def show(self, rect: Rect):
        self._rect_result = None
        self._timer.start(50)  # update every 50 millisecond
        if rect:
            self.move(rect.x, rect.y)
            self.resize(rect.width, rect.height)
        return self.exec()

    def _resize_window(self, current_pos):
        delta = current_pos - self._drag_position
        geom = self.geometry()

        if "left" in self._resize_edge:
            new_x = geom.x() + delta.x()
            new_width = geom.width() - delta.x()
            if new_width >= self.minimumWidth():
                geom.setX(new_x)
                geom.setWidth(new_width)

        if "right" in self._resize_edge:
            new_width = geom.width() + delta.x()
            if new_width >= self.minimumWidth():
                geom.setWidth(new_width)

        if "top" in self._resize_edge:
            new_y = geom.y() + delta.y()
            new_height = geom.height() - delta.y()
            if new_height >= self.minimumHeight():
                geom.setY(new_y)
                geom.setHeight(new_height)

        if "bottom" in self._resize_edge:
            new_height = geom.height() + delta.y()
            if new_height >= self.minimumHeight():
                geom.setHeight(new_height)

        self.setGeometry(geom)
        self._drag_position = current_pos

    def _detect_edge(self, pos: QPoint):
        x, y = pos.x(), pos.y()
        w, h = self.width(), self.height()
        margin = self._resize_margin

        edges = []
        if x <= margin:
            edges.append("left")
        elif x >= w - margin:
            edges.append("right")

        if y <= margin:
            edges.append("top")
        elif y >= h - margin:
            edges.append("bottom")

        return "-".join(edges) if edges else None

    def _update_cursor(self, edge):
        if edge in ["left", "right"]:
            self.setCursor(Qt.CursorShape.SizeHorCursor)
        elif edge in ["top", "bottom"]:
            self.setCursor(Qt.CursorShape.SizeVerCursor)
        elif edge in ["top-left", "bottom-right"]:
            self.setCursor(Qt.CursorShape.SizeFDiagCursor)
        elif edge in ["top-right", "bottom-left"]:
            self.setCursor(Qt.CursorShape.SizeBDiagCursor)
        else:
            self.setCursor(Qt.CursorShape.ArrowCursor)

    def _update_position(self):
        capture_rect = Rect(
            x=self.pos().x(),
            y=self.pos().y(),
            width=self.size().width(),
            height=self.size().height(),
        )
        self._report_screen_capture(capture_rect=capture_rect)

    def _report_screen_capture(self, capture_rect: Rect):
        pass
