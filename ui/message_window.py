from PyQt6.QtWidgets import QMessageBox


class MessageWindow:

    @staticmethod
    def confirm(text: str) -> bool:
        msg_box = QMessageBox()
        msg_box.setWindowTitle("Confirm")
        msg_box.setText(text)
        msg_box.setIcon(QMessageBox.Icon.Question)
        msg_box.setStandardButtons(
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        msg_box.setDefaultButton(QMessageBox.StandardButton.No)
        result = msg_box.exec()
        return result == QMessageBox.StandardButton.Yes

    @staticmethod
    def show_error(text: str):
        msg_box = QMessageBox()
        msg_box.setWindowTitle("Confirm")
        msg_box.setText(text)
        msg_box.setIcon(QMessageBox.Icon.Critical)
        msg_box.setStandardButtons(QMessageBox.StandardButton.Ok)
        msg_box.setDefaultButton(QMessageBox.StandardButton.Ok)
        msg_box.exec()
