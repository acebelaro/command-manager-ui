from pathlib import Path

from PyQt6.QtGui import QPixmap
from PIL import ImageQt
from PIL import Image


class ScreenImage:

    def __init__(self):
        self._image: Image.Image = None
        self._qt_image: ImageQt.ImageQt = None

    @property
    def image(self) -> Image.Image:
        return self._image

    @property
    def image_as_pixmap(self) -> QPixmap:
        if self._image and self._qt_image:
            pixmap = QPixmap.fromImage(self._qt_image)
            return pixmap
        return None

    def set_image(self, image: Image.Image):
        self._image = image
        if self._image:
            self._qt_image = ImageQt.ImageQt(self._image)
        else:
            self._qt_image = None

    def set_image_by_file(self, image_file: Path):
        self._image = Image.open(image_file.as_posix())
        self._qt_image = ImageQt.ImageQt(self._image)

    def save_image(self, image_file_path: Path):
        if self._image:
            self._image.save(image_file_path.as_posix(), "PNG")

    def clear(self):
        self._image = None
        self._qt_image = None

    def copy(self):
        screen_image = ScreenImage()
        screen_image.set_image(self.image)
        return screen_image
