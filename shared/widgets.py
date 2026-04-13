"""
Reusable small widgets used across multiple modules.
"""
from PyQt5.QtWidgets import (QLabel, QPushButton, QFrame, QHBoxLayout,
                             QVBoxLayout, QWidget, QSizePolicy)
from PyQt5.QtCore import Qt, QSize
from PyQt5.QtGui import QFont, QColor, QPainter, QPen, QBrush
from shared.theme import COLORS, FONT_SIZE_MD, FONT_SIZE_LG, RADIUS_MD, button_style


class SectionTitle(QLabel):
    """Bold section heading label."""
    def __init__(self, text: str, size: int = FONT_SIZE_LG, parent=None):
        super().__init__(text, parent)
        f = QFont()
        f.setPointSize(size)
        f.setBold(True)
        self.setFont(f)
        self.setStyleSheet(f"color: {COLORS['text_primary']}; background: transparent;")


class SubtleLabel(QLabel):
    """Muted secondary label."""
    def __init__(self, text: str, parent=None):
        super().__init__(text, parent)
        self.setStyleSheet(f"color: {COLORS['text_secondary']}; background: transparent; font-size: {FONT_SIZE_MD}px;")


class Card(QFrame):
    """Rounded dark card container."""
    def __init__(self, parent=None, padding: int = 16):
        super().__init__(parent)
        self.setStyleSheet(f"""
            QFrame {{
                background: {COLORS['bg_card']};
                border-radius: {RADIUS_MD}px;
                border: 1px solid {COLORS['border']};
            }}
        """)
        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(padding, padding, padding, padding)
        self._layout.setSpacing(8)

    def layout(self):
        return self._layout


class AccentButton(QPushButton):
    """Primary action button."""
    def __init__(self, text: str, parent=None):
        super().__init__(text, parent)
        self.setStyleSheet(button_style())
        self.setCursor(Qt.PointingHandCursor)


class GhostButton(QPushButton):
    """Secondary ghost/outline button."""
    def __init__(self, text: str, parent=None):
        super().__init__(text, parent)
        self.setStyleSheet(f"""
            QPushButton {{
                background: transparent;
                color: {COLORS['accent']};
                border: 1px solid {COLORS['accent']};
                border-radius: 6px;
                padding: 7px 16px;
                font-size: {FONT_SIZE_MD}px;
                font-weight: 600;
            }}
            QPushButton:hover {{
                background: {COLORS['accent_light']};
            }}
            QPushButton:pressed {{
                background: {COLORS['accent']};
                color: white;
            }}
        """)
        self.setCursor(Qt.PointingHandCursor)


class DangerButton(QPushButton):
    """Destructive action button."""
    def __init__(self, text: str, parent=None):
        super().__init__(text, parent)
        self.setStyleSheet(button_style(COLORS["danger"], "#FF6B78"))
        self.setCursor(Qt.PointingHandCursor)


class Divider(QFrame):
    """Thin horizontal rule."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFrameShape(QFrame.HLine)
        self.setFixedHeight(1)
        self.setStyleSheet(f"background: {COLORS['border']}; border: none;")


class Badge(QLabel):
    """Small colored tag/badge."""
    COLORS_MAP = {
        "accent":  (COLORS["accent"],       "#FFFFFF"),
        "success": (COLORS["success"],      "#FFFFFF"),
        "warning": (COLORS["warning"],      "#1E1E2E"),
        "danger":  (COLORS["danger"],       "#FFFFFF"),
        "muted":   (COLORS["text_muted"],   "#FFFFFF"),
    }

    def __init__(self, text: str, color_key: str = "accent", parent=None):
        super().__init__(text, parent)
        bg, fg = self.COLORS_MAP.get(color_key, (COLORS["accent"], "#FFFFFF"))
        self.setStyleSheet(f"""
            QLabel {{
                background: {bg};
                color: {fg};
                border-radius: 4px;
                padding: 2px 8px;
                font-size: 10px;
                font-weight: 700;
            }}
        """)
        self.setAlignment(Qt.AlignCenter)
