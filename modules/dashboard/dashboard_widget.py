"""
Dashboard home screen — complete version.
Shows summary cards for each module plus a welcome banner.
"""
import os
import json
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QGridLayout, QSizePolicy, QPushButton, QScrollArea
)
from PyQt5.QtCore import Qt, pyqtSignal, QTimer
from PyQt5.QtGui import QFont, QColor

from shared.theme import COLORS, FONT_SIZE_MD, FONT_SIZE_LG, SPACING_MD, SPACING_LG, RADIUS_MD
from shared.widgets import SectionTitle, SubtleLabel, Card, AccentButton, GhostButton


# ── Summary card ──────────────────────────────────────────────────────────────
class ModuleCard(QFrame):
    """Clickable summary card that navigates to a module."""
    clicked = pyqtSignal(int)   # emits the module page index

    def __init__(self, icon: str, title: str, subtitle: str,
                 stat: str, stat_label: str, page_index: int,
                 accent: str = COLORS["accent"], parent=None):
        super().__init__(parent)
        self._page_index = page_index
        self._accent = accent
        self.setCursor(Qt.PointingHandCursor)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.setMinimumHeight(150)
        self._normal_style  = self._make_style(accent, False)
        self._hover_style   = self._make_style(accent, True)
        self.setStyleSheet(self._normal_style)
        self._build(icon, title, subtitle, stat, stat_label)

    def _make_style(self, accent: str, hover: bool) -> str:
        bg = COLORS["bg_mid"] if hover else COLORS["bg_card"]
        return f"""
            QFrame {{
                background: {bg};
                border-radius: {RADIUS_MD}px;
                border: 1px solid {'%s' % accent if hover else COLORS['border']};
            }}
        """

    def _build(self, icon, title, subtitle, stat, stat_label):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(8)

        # Top row: icon + title
        top = QHBoxLayout()
        icon_lbl = QLabel(icon)
        icon_lbl.setStyleSheet(f"font-size: 28px; background: transparent; border: none;")
        top.addWidget(icon_lbl)
        top.addSpacing(8)

        col = QVBoxLayout()
        title_lbl = QLabel(title)
        f = QFont()
        f.setPointSize(FONT_SIZE_LG - 2)
        f.setBold(True)
        title_lbl.setFont(f)
        title_lbl.setStyleSheet(f"color: {COLORS['text_primary']}; background: transparent; border: none;")
        sub_lbl = QLabel(subtitle)
        sub_lbl.setStyleSheet(f"color: {COLORS['text_muted']}; font-size: 11px; background: transparent; border: none;")
        col.addWidget(title_lbl)
        col.addWidget(sub_lbl)
        top.addLayout(col)
        top.addStretch()
        layout.addLayout(top)

        # Stat
        stat_lbl = QLabel(stat)
        stat_lbl.setStyleSheet(f"font-size: 26px; font-weight: 800; color: {self._accent}; background: transparent; border: none;")
        layout.addWidget(stat_lbl)

        desc_lbl = QLabel(stat_label)
        desc_lbl.setStyleSheet(f"font-size: 11px; color: {COLORS['text_muted']}; background: transparent; border: none;")
        layout.addWidget(desc_lbl)

        layout.addStretch()

        # Arrow hint
        arrow = QLabel("→  Open")
        arrow.setStyleSheet(f"font-size: 11px; color: {self._accent}; background: transparent; border: none;")
        layout.addWidget(arrow, alignment=Qt.AlignRight)
        self.stat_lbl = stat_lbl

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.clicked.emit(self._page_index)

    def enterEvent(self, event):
        self.setStyleSheet(self._hover_style)

    def leaveEvent(self, event):
        self.setStyleSheet(self._normal_style)

    def update_stat(self, value: str):
        self.stat_lbl.setText(value)


class DashboardWidget(QWidget):
    """Dashboard home screen."""

    navigate = pyqtSignal(int)  # emits page index to main window

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()
        # Refresh stats every 30 s so they stay fresh if user is on dashboard
        self._refresh_timer = QTimer(self)
        self._refresh_timer.setInterval(30_000)
        self._refresh_timer.timeout.connect(self._refresh_stats)
        self._refresh_timer.start()
        self._refresh_stats()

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

        root = QVBoxLayout(container)
        root.setContentsMargins(32, 32, 32, 32)
        root.setSpacing(28)

        # Welcome banner
        banner = QFrame()
        banner.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:0,
                    stop:0 {COLORS['accent']},
                    stop:1 {COLORS['accent_light']}
                );
                border-radius: {RADIUS_MD}px;
                border: none;
            }}
        """)
        banner_layout = QHBoxLayout(banner)
        banner_layout.setContentsMargins(28, 24, 28, 24)

        left = QVBoxLayout()
        greeting = QLabel("Welcome back! 👋")
        greeting.setStyleSheet("font-size: 22px; font-weight: 800; color: white; background: transparent;")
        tagline = QLabel("Your productivity hub — everything you need in one place.")
        tagline.setStyleSheet("font-size: 13px; color: rgba(255,255,255,0.75); background: transparent;")
        left.addWidget(greeting)
        left.addWidget(tagline)
        banner_layout.addLayout(left, 1)

        emoji_lbl = QLabel("🎓")
        emoji_lbl.setStyleSheet("font-size: 52px; background: transparent;")
        emoji_lbl.setAlignment(Qt.AlignCenter)
        banner_layout.addWidget(emoji_lbl)
        root.addWidget(banner)

        # Section heading
        root.addWidget(SectionTitle("Quick Access", 15))

        # Module cards grid
        grid = QGridLayout()
        grid.setSpacing(16)

        self._cards = {}
        modules = [
            # (icon, title, subtitle, stat_placeholder, stat_label, page_idx, accent_color)
            ("📋", "Todo List",     "Track tasks & homework",      "—", "tasks active",       1, COLORS["accent"]),
            ("📂", "File Explorer", "Browse your files",           "—", "home folder",        2, COLORS["success"]),
            ("🍅", "Pomodoro",      "Focus & break sessions",      "0", "sessions today",     3, COLORS["warning"]),
            ("✏️", "Text Editor",   "Write & edit documents",      "—", "file open",          4, "#C87DFF"),
        ]
        for i, (icon, title, sub, stat, label, page, color) in enumerate(modules):
            card = ModuleCard(icon, title, sub, stat, label, page, color)
            card.clicked.connect(self.navigate)
            self._cards[page] = card
            grid.addWidget(card, i // 2, i % 2)

        root.addLayout(grid)

        # Tips section
        root.addWidget(SectionTitle("Tips for today", 15))
        tips_card = Card(padding=20)
        tips = [
            "🕐  Use the Pomodoro timer — 25 min focus, then a 5 min break.",
            "📋  Break big tasks into small steps and tick them off.",
            "📂  Keep your files organised — one folder per subject.",
            "✏️  Open a file from the Explorer to jump straight into editing.",
        ]
        for tip in tips:
            lbl = QLabel(tip)
            lbl.setStyleSheet(f"color: {COLORS['text_secondary']}; font-size: 13px; background: transparent;")
            lbl.setWordWrap(True)
            tips_card.layout().addWidget(lbl)
        root.addWidget(tips_card)
        root.addStretch()

    # ── Live stat refresh ─────────────────────────────────────────────────────
    def _refresh_stats(self):
        # Todo task count
        try:
            data_file = os.path.join(
                os.path.dirname(__file__), "..", "todo", "tasks.json"
            )
            if os.path.exists(data_file):
                with open(data_file) as f:
                    tasks = json.load(f)
                active = sum(1 for t in tasks if not t.get("done", False))
                self._cards[1].update_stat(str(active))
        except Exception:
            pass
