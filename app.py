"""
Entry point — Student Productivity Dashboard (complete version).
Run:  python app.py
"""
import sys
import os

# Make sure all imports resolve relative to this directory
sys.path.insert(0, os.path.dirname(__file__))

from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QFont
from shared.theme import APP_STYLESHEET
from main_window import MainWindow


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Student Dashboard")
    app.setOrganizationName("EduApps")

    # Global stylesheet
    app.setStyleSheet(APP_STYLESHEET)

    # Default font
    font = QFont("Segoe UI", 11)
    app.setFont(font)

    window = MainWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
