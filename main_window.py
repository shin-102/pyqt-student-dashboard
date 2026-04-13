"""
MainWindow — complete version.
Sidebar navigation + QStackedWidget holding all 5 module pages.
"""
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QStackedWidget,
    QPushButton, QLabel, QFrame, QSizePolicy, QSpacerItem
)
from PyQt5.QtCore import Qt, QSize
from PyQt5.QtGui import QFont, QIcon, QColor

from shared.theme import COLORS, FONT_SIZE_MD, RADIUS_MD
from modules.dashboard.dashboard_widget import DashboardWidget
from modules.todo.todo_widget import TodoWidget
from modules.explorer.explorer_widget import ExplorerWidget
from modules.pomodoro.pomodoro_widget import PomodoroWidget
from modules.editor.editor_widget import EditorWidget


NAV_ITEMS = [
    (0, "🏠", "Dashboard"),
    (1, "📋", "Todo List"),
    (2, "📂", "Explorer"),
    (3, "🍅", "Pomodoro"),
    (4, "✏️",  "Editor"),
]


class NavButton(QPushButton):
    """Sidebar navigation button."""
    def __init__(self, icon: str, label: str, page: int, parent=None):
        super().__init__(parent)
        self._page = page
        self._icon_txt = icon
        self._label = label
        self.setCheckable(True)
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedHeight(52)
        self._set_style(False)

    def _set_style(self, active: bool):
        bg     = COLORS["accent_light"] if active else "transparent"
        border = f"border-left: 3px solid {COLORS['accent']};" if active else "border-left: 3px solid transparent;"
        color  = COLORS["text_primary"] if active else COLORS["text_secondary"]
        self.setStyleSheet(f"""
            QPushButton {{
                background: {bg};
                color: {color};
                {border}
                border-radius: 0px;
                text-align: left;
                padding: 0 20px;
                font-size: {FONT_SIZE_MD}px;
                font-weight: {'700' if active else '400'};
            }}
            QPushButton:hover {{
                background: {COLORS['bg_mid']};
                color: {COLORS['text_primary']};
            }}
        """)
        self.setText(f"  {self._icon_txt}   {self._label}")

    def set_active(self, active: bool):
        self.setChecked(active)
        self._set_style(active)


class Sidebar(QFrame):
    """Left navigation sidebar."""
    def __init__(self, on_navigate, parent=None):
        super().__init__(parent)
        self.setFixedWidth(200)
        self.setStyleSheet(f"""
            QFrame {{
                background: {COLORS['bg_mid']};
                border-right: 1px solid {COLORS['border']};
                border-radius: 0px;
            }}
        """)
        self._on_navigate = on_navigate
        self._buttons: list[NavButton] = []
        self._build()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # App branding
        brand = QLabel("  🎓  Dashboard")
        brand.setFixedHeight(64)
        brand.setStyleSheet(f"""
            font-size: 15px;
            font-weight: 800;
            color: {COLORS['text_primary']};
            background: {COLORS['bg_dark']};
            border-bottom: 1px solid {COLORS['border']};
            padding-left: 8px;
        """)
        layout.addWidget(brand)

        # Spacer top
        layout.addSpacing(12)

        # Nav buttons
        for page, icon, label in NAV_ITEMS:
            btn = NavButton(icon, label, page)
            btn.clicked.connect(lambda _, p=page: self._on_navigate(p))
            self._buttons.append(btn)
            layout.addWidget(btn)

        layout.addStretch()

        # Bottom info
        version = QLabel("  v1.0  —  Student Edition")
        version.setStyleSheet(f"font-size: 10px; color: {COLORS['text_muted']}; background: transparent; padding: 12px 0;")
        layout.addWidget(version)

    def set_active(self, page: int):
        for btn in self._buttons:
            btn.set_active(btn._page == page)


class MainWindow(QMainWindow):
    """Top-level application window."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Student Productivity Dashboard")
        self.resize(1100, 720)
        self.setMinimumSize(800, 560)
        self._build_ui()
        self.navigate(0)

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        central.setStyleSheet(f"background: {COLORS['bg_dark']};")

        h_layout = QHBoxLayout(central)
        h_layout.setContentsMargins(0, 0, 0, 0)
        h_layout.setSpacing(0)

        # Sidebar
        self.sidebar = Sidebar(self.navigate)
        h_layout.addWidget(self.sidebar)

        # Main content area
        self.stack = QStackedWidget()
        self.stack.setStyleSheet(f"background: {COLORS['bg_dark']};")
        h_layout.addWidget(self.stack, 1)

        # Instantiate all modules
        self.dashboard = DashboardWidget()
        self.dashboard.navigate.connect(self.navigate)

        self.todo     = TodoWidget()
        self.explorer = ExplorerWidget()
        self.pomodoro = PomodoroWidget()
        self.editor   = EditorWidget()

        # Wire explorer → editor
        self.explorer.open_in_editor.connect(self._open_in_editor)

        for w in (self.dashboard, self.todo, self.explorer,
                  self.pomodoro, self.editor):
            self.stack.addWidget(w)

    def navigate(self, page: int):
        self.stack.setCurrentIndex(page)
        self.sidebar.set_active(page)

    def _open_in_editor(self, path: str):
        self.editor.open_file(path)
        self.navigate(4)
