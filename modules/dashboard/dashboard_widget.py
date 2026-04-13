"""
Dashboard home screen — teaching version.

What's degraded vs complete:
- Banner is a flat grey box, no gradient, no emoji accent
- Module cards have no hover effect and no colour-coded accents
- Card layout uses a vertical stack instead of a 2x2 grid (wastes space)
- Stat values never refresh (timer removed)
- Tips section removed
- Spacing is uneven throughout
"""
import os
import json
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QSizePolicy, QScrollArea
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont

from shared.theme import COLORS, FONT_SIZE_MD, FONT_SIZE_LG, RADIUS_MD
from shared.widgets import SectionTitle, SubtleLabel, Card, AccentButton


class ModuleCard(QFrame):
    """
    Clickable card navigating to a module.

    TODO (students):
    - Add a hover effect (background colour change on enterEvent/leaveEvent)
    - Give each card its own accent colour instead of the same grey for all
    - Show a live stat value (e.g. active task count for Todo)
    - Replace the plain QFrame with a rounded Card widget
    """
    clicked = pyqtSignal(int)

    def __init__(self, icon, title, subtitle, page_index, parent=None):
        super().__init__(parent)
        self._page_index = page_index
        self.setCursor(Qt.PointingHandCursor)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.setMinimumHeight(80)
        # TODO: all cards share one flat style — no visual distinction between modules
        self.setStyleSheet(f"""
            QFrame {{
                background: {COLORS['bg_card']};
                border: 1px solid {COLORS['border']};
                border-radius: 3px;
            }}
        """)
        self._build(icon, title, subtitle)

    def _build(self, icon, title, subtitle):
        row = QHBoxLayout(self)
        row.setContentsMargins(14, 10, 14, 10)
        row.setSpacing(12)

        icon_lbl = QLabel(icon)
        # TODO: icon font size is too small to be recognisable at a glance
        icon_lbl.setStyleSheet("font-size: 18px; background: transparent; border: none;")
        row.addWidget(icon_lbl)

        col = QVBoxLayout()
        t = QLabel(title)
        t.setStyleSheet(f"color: {COLORS['text_primary']}; font-weight: bold; background: transparent; border: none;")
        s = QLabel(subtitle)
        s.setStyleSheet(f"color: {COLORS['text_muted']}; font-size: 10px; background: transparent; border: none;")
        col.addWidget(t)
        col.addWidget(s)
        row.addLayout(col, 1)

        # TODO: "Open →" arrow label is missing — no affordance that cards are clickable

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.clicked.emit(self._page_index)


class DashboardWidget(QWidget):
    """Dashboard home screen — teaching version."""

    navigate = pyqtSignal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self):
        scroll = QScrollArea(self)
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setStyleSheet("QScrollArea { background: transparent; border: none; }")

        container = QWidget()
        scroll.setWidget(container)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(scroll)

        # TODO: margins are inconsistent (left=20, top=10 vs complete's uniform 32)
        root = QVBoxLayout(container)
        root.setContentsMargins(20, 10, 20, 20)
        root.setSpacing(10)

        # Banner — flat grey, no gradient, no personality
        # TODO: replace with a colourful gradient banner like the complete version
        banner = QFrame()
        banner.setFixedHeight(90)
        banner.setStyleSheet(f"""
            QFrame {{
                background: {COLORS['bg_mid']};
                border: 1px solid {COLORS['border']};
                border-radius: 3px;
            }}
        """)
        banner_layout = QHBoxLayout(banner)
        banner_layout.setContentsMargins(16, 12, 16, 12)

        greeting = QLabel("Welcome to the Student Dashboard")
        greeting.setStyleSheet(f"font-size: 16px; font-weight: bold; color: {COLORS['text_primary']}; background: transparent;")
        banner_layout.addWidget(greeting)
        # TODO: tagline and emoji removed — banner feels empty
        root.addWidget(banner)

        root.addSpacing(6)
        root.addWidget(SectionTitle("Modules", 13))

        # Cards stacked vertically — wastes horizontal space
        # TODO: change to a 2-column QGridLayout like the complete version
        modules = [
            ("📋", "Todo List",     "Track tasks & homework",   1),
            ("📂", "File Explorer", "Browse your files",         2),
            ("🍅", "Pomodoro",      "Focus & break sessions",    3),
            ("✏️", "Text Editor",   "Write & edit documents",    4),
        ]
        for icon, title, sub, page in modules:
            card = ModuleCard(icon, title, sub, page)
            card.clicked.connect(self.navigate)
            root.addWidget(card)
            # TODO: no spacing between cards — they're squashed together
            root.addSpacing(2)

        root.addStretch()
