"""
MainWindow — teaching version.

What's degraded vs complete:
- Sidebar is narrower with no branding logo area
- Nav buttons have no active/selected visual state
- No version label at the bottom of the sidebar
- Window title does not update when navigating
- Sidebar background identical to content area (no visual separation)
"""
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QStackedWidget,
    QPushButton, QLabel, QFrame, QSizePolicy
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

from shared.theme import COLORS, FONT_SIZE_MD
from modules.dashboard.dashboard_widget import DashboardWidget
from modules.todo.todo_widget import TodoWidget
from modules.explorer.explorer_widget import ExplorerWidget
from modules.pomodoro.pomodoro_widget import PomodoroWidget
from modules.editor.editor_widget import EditorWidget

NAV_ITEMS = [
    (0, "🏠  Dashboard"),
    (1, "📋  Todo List"),
    (2, "📂  Explorer"),
    (3, "🍅  Pomodoro"),
    (4, "✏️   Editor"),
]


class Sidebar(QFrame):
    """Left navigation sidebar — teaching version (no active state styling)."""

    def __init__(self, on_navigate, parent=None):
        super().__init__(parent)
        self.setFixedWidth(170)      # TODO: slightly too narrow — text gets clipped
        # TODO: sidebar background is the same colour as bg_dark — no visual separation
        self.setStyleSheet(f"""
            QFrame {{
                background: {COLORS['bg_dark']};
                border-right: 1px solid {COLORS['border']};
            }}
        """)
        self._on_navigate = on_navigate
        self._buttons = []
        self._build()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # TODO: no app branding / logo at the top of the sidebar
        layout.addSpacing(16)

        for page, label in NAV_ITEMS:
            btn = QPushButton(label)
            btn.setFixedHeight(46)
            btn.setCursor(Qt.PointingHandCursor)
            btn.clicked.connect(lambda _, p=page: self._on_navigate(p))
            # TODO: all nav buttons look identical — selected page is not highlighted
            btn.setStyleSheet(f"""
                QPushButton {{
                    background: transparent;
                    color: {COLORS['text_secondary']};
                    border: none;
                    text-align: left;
                    padding: 0 16px;
                    font-size: {FONT_SIZE_MD}px;
                }}
                QPushButton:hover {{
                    background: {COLORS['bg_mid']};
                    color: {COLORS['text_primary']};
                }}
            """)
            self._buttons.append((page, btn))
            layout.addWidget(btn)

        layout.addStretch()

    def set_active(self, page):
        # TODO: this method exists but does nothing — active page is never highlighted
        pass


class MainWindow(QMainWindow):
    """Top-level application window — teaching version."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Student Dashboard")
        self.resize(1000, 680)
        self.setMinimumSize(780, 520)
        self._build_ui()
        self.navigate(0)

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)

        h_layout = QHBoxLayout(central)
        h_layout.setContentsMargins(0, 0, 0, 0)
        h_layout.setSpacing(0)

        self.sidebar = Sidebar(self.navigate)
        h_layout.addWidget(self.sidebar)

        self.stack = QStackedWidget()
        h_layout.addWidget(self.stack, 1)

        self.dashboard = DashboardWidget()
        self.dashboard.navigate.connect(self.navigate)

        self.todo     = TodoWidget()
        self.explorer = ExplorerWidget()
        self.pomodoro = PomodoroWidget()
        self.editor   = EditorWidget()

        self.explorer.open_in_editor.connect(self._open_in_editor)

        for w in (self.dashboard, self.todo, self.explorer,
                  self.pomodoro, self.editor):
            self.stack.addWidget(w)

    def navigate(self, page):
        self.stack.setCurrentIndex(page)
        self.sidebar.set_active(page)
        # TODO: window title does not update to show current module name

    def _open_in_editor(self, path):
        self.editor.open_file(path)
        self.navigate(4)
