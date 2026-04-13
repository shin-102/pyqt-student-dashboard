"""
Reusable small widgets — teaching version.
Several widgets are simplified or unstyled; students can polish them.
"""
from PyQt5.QtWidgets import (QLabel, QPushButton, QFrame, QHBoxLayout,
                             QVBoxLayout, QWidget, QSizePolicy)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from shared.theme import COLORS, FONT_SIZE_MD, FONT_SIZE_LG, RADIUS_MD, button_style


class SectionTitle(QLabel):
    def __init__(self, text, size=FONT_SIZE_LG, parent=None):
        super().__init__(text, parent)
        f = QFont()
        f.setPointSize(size)
        f.setBold(True)
        self.setFont(f)
        # TODO: text colour is hard-coded; could follow theme
        self.setStyleSheet("color: #DDDDDD; background: transparent;")


class SubtleLabel(QLabel):
    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        self.setStyleSheet(f"color: {COLORS['text_secondary']}; background: transparent;")


class Card(QFrame):
    """Basic card container — no shadow, flat border."""
    def __init__(self, parent=None, padding=12):
        super().__init__(parent)
        # TODO: border-radius is very small (3 px). Students can increase it.
        self.setStyleSheet(f"""
            QFrame {{
                background: {COLORS['bg_card']};
                border-radius: 3px;
                border: 1px solid {COLORS['border']};
            }}
        """)
        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(padding, padding, padding, padding)
        self._layout.setSpacing(6)

    def layout(self):
        return self._layout


class AccentButton(QPushButton):
    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        self.setStyleSheet(button_style())
        # NOTE: cursor not set — buttons don't show pointer on hover
        # self.setCursor(Qt.PointingHandCursor)  # students can uncomment this


class GhostButton(QPushButton):
    """Ghost button — currently just a flat grey outline, no real hover state."""
    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        self.setStyleSheet(f"""
            QPushButton {{
                background: transparent;
                color: {COLORS['text_secondary']};
                border: 1px solid {COLORS['border']};
                border-radius: 3px;
                padding: 5px 12px;
                font-size: {FONT_SIZE_MD}px;
            }}
        """)


class DangerButton(QPushButton):
    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        self.setStyleSheet(button_style(COLORS["danger"], COLORS["danger"]))


class Divider(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFrameShape(QFrame.HLine)
        self.setFixedHeight(1)
        self.setStyleSheet(f"background: {COLORS['border']}; border: none;")


class Badge(QLabel):
    """Badge — all badges look the same regardless of colour_key."""
    COLORS_MAP = {
        "accent":  (COLORS["accent"],  "#FFFFFF"),
        "success": (COLORS["success"], "#FFFFFF"),   # same as accent!
        "warning": (COLORS["warning"], "#1E1E2E"),
        "danger":  (COLORS["danger"],  "#FFFFFF"),
        "muted":   (COLORS["text_muted"], "#FFFFFF"),
    }

    def __init__(self, text, color_key="accent", parent=None):
        super().__init__(text, parent)
        bg, fg = self.COLORS_MAP.get(color_key, (COLORS["accent"], "#FFFFFF"))
        # TODO: Padding is very tight and the font size is too small to read easily
        self.setStyleSheet(f"""
            QLabel {{
                background: {bg};
                color: {fg};
                border-radius: 2px;
                padding: 1px 4px;
                font-size: 9px;
            }}
        """)
        self.setAlignment(Qt.AlignCenter)
