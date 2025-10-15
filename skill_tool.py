from pathlib import Path
import sys
from PyQt6.QtWidgets import QApplication
from ui.skill_tool_main import SkillToolMainWindow


if __name__ == "__main__":

    app = QApplication([])
    window = SkillToolMainWindow()
    window.show()
    sys.exit(app.exec())
