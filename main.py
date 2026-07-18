from __future__ import annotations

import sys

from PyQt5.QtWidgets import QApplication

from ui.window import MyMainWindow

if __name__ == "__main__":

    app = QApplication(sys.argv)

    app.setApplicationName("Fitness Partner")

    window = MyMainWindow()

    window.show()

    sys.exit(app.exec_())