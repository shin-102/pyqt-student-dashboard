"""
Pomodoro Timer module — complete version.
Features: work/break cycles, progress ring, session counter, clean state machine.
"""
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QSizePolicy, QGraphicsDropShadowEffect
)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal
from PyQt5.QtGui import QFont, QColor, QPainter, QPen, QBrush, QConicalGradient

from shared.theme import COLORS, SPACING_LG, SPACING_MD, FONT_SIZE_MD, RADIUS_MD
from shared.widgets import SectionTitle, SubtleLabel, Card, AccentButton, GhostButton


# ── Duration constants (seconds) ──────────────────────────────────────────────
WORK_DURATION  = 25 * 60
SHORT_BREAK    =  5 * 60
LONG_BREAK     = 15 * 60
SESSIONS_BEFORE_LONG = 4


class RingWidget(QWidget):
    """Circular countdown ring drawn with QPainter."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(260, 260)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self._progress = 1.0   # 1.0 = full ring, 0.0 = empty
        self._mode_color = COLORS["accent"]
        self._time_text  = "25:00"
        self._phase_text = "Work"

    def set_progress(self, fraction: float, time_str: str, phase: str, color: str):
        self._progress  = max(0.0, min(1.0, fraction))
        self._time_text = time_str
        self._phase_text = phase
        self._mode_color = color
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        side = min(self.width(), self.height())
        margin = 16
        rect_size = side - 2 * margin
        x = (self.width()  - rect_size) // 2
        y = (self.height() - rect_size) // 2

        from PyQt5.QtCore import QRectF
        rect = QRectF(x, y, rect_size, rect_size)

        # Background ring
        pen = QPen(QColor(COLORS["bg_mid"]))
        pen.setWidth(14)
        pen.setCapStyle(Qt.RoundCap)
        painter.setPen(pen)
        painter.drawEllipse(rect)

        # Progress arc
        if self._progress > 0:
            pen2 = QPen(QColor(self._mode_color))
            pen2.setWidth(14)
            pen2.setCapStyle(Qt.RoundCap)
            painter.setPen(pen2)
            span = int(360 * 16 * self._progress)
            painter.drawArc(rect, 90 * 16, -span)

        # Centre text — time
        painter.setPen(QColor(COLORS["text_primary"]))
        f_time = QFont("Segoe UI", int(rect_size * 0.18), QFont.Bold)
        painter.setFont(f_time)
        painter.drawText(
            QRectF(x, y + rect_size * 0.30, rect_size, rect_size * 0.30),
            Qt.AlignCenter,
            self._time_text,
        )

        # Centre text — phase label
        painter.setPen(QColor(COLORS["text_secondary"]))
        f_phase = QFont("Segoe UI", int(rect_size * 0.08))
        painter.setFont(f_phase)
        painter.drawText(
            QRectF(x, y + rect_size * 0.58, rect_size, rect_size * 0.18),
            Qt.AlignCenter,
            self._phase_text,
        )


class PomodoroWidget(QWidget):
    """Full Pomodoro Timer screen."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._sessions_done = 0
        self._phase         = "work"   # "work" | "short_break" | "long_break"
        self._total_secs    = WORK_DURATION
        self._remaining     = WORK_DURATION
        self._running       = False

        self._timer = QTimer(self)
        self._timer.setInterval(1000)
        self._timer.timeout.connect(self._tick)

        self._build_ui()
        self._refresh_ui()

    # ── Build UI ──────────────────────────────────────────────────────────────
    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 24, 24, 24)
        root.setSpacing(20)

        root.addWidget(SectionTitle("🍅  Pomodoro Timer", 18))

        # Phase selector buttons
        phase_row = QHBoxLayout()
        phase_row.setSpacing(8)
        self._phase_btns = {}
        for label, key in [("Work", "work"), ("Short Break", "short_break"), ("Long Break", "long_break")]:
            btn = QPushButton(label)
            btn.setCheckable(True)
            btn.setCursor(Qt.PointingHandCursor)
            btn.setFixedHeight(34)
            btn.clicked.connect(lambda _, k=key: self._switch_phase(k))
            self._phase_btns[key] = btn
            phase_row.addWidget(btn)
        phase_row.addStretch()
        root.addLayout(phase_row)

        self._style_phase_buttons()

        # Ring
        self.ring = RingWidget()
        self.ring.setMaximumHeight(300)
        root.addWidget(self.ring, 1)

        # Control buttons
        ctrl_row = QHBoxLayout()
        ctrl_row.setSpacing(12)
        ctrl_row.addStretch()

        self.reset_btn = GhostButton("↺  Reset")
        self.reset_btn.setFixedSize(120, 44)
        self.reset_btn.clicked.connect(self._reset)
        ctrl_row.addWidget(self.reset_btn)

        self.start_btn = AccentButton("▶  Start")
        self.start_btn.setFixedSize(140, 44)
        self.start_btn.clicked.connect(self._toggle)
        ctrl_row.addWidget(self.start_btn)

        ctrl_row.addStretch()
        root.addLayout(ctrl_row)

        # Session counter card
        stat_card = Card(padding=14)
        stat_row = QHBoxLayout()
        stat_row.setSpacing(24)

        for attr, key, icon in [
            ("sessions_lbl",  "sessions",  "🍅"),
            ("today_lbl",     "today",     "📅"),
        ]:
            col = QVBoxLayout()
            col.setAlignment(Qt.AlignCenter)
            val = QLabel("0")
            val.setAlignment(Qt.AlignCenter)
            val.setStyleSheet(f"font-size: 28px; font-weight: 800; color: {COLORS['accent']}; background: transparent;")
            desc = QLabel(f"{icon}  {'Sessions Today' if key == 'sessions' else 'Minutes Focused'}")
            desc.setAlignment(Qt.AlignCenter)
            desc.setStyleSheet(f"font-size: 11px; color: {COLORS['text_muted']}; background: transparent;")
            col.addWidget(val)
            col.addWidget(desc)
            stat_row.addLayout(col)
            setattr(self, attr, val)

        stat_card.layout().addLayout(stat_row)
        root.addWidget(stat_card)

    # ── Phase button styling ───────────────────────────────────────────────────
    def _style_phase_buttons(self):
        for key, btn in self._phase_btns.items():
            active = (key == self._phase)
            if active:
                btn.setStyleSheet(f"""
                    QPushButton {{
                        background: {COLORS['accent']};
                        color: white;
                        border: none;
                        border-radius: 6px;
                        padding: 6px 16px;
                        font-weight: 700;
                        font-size: {FONT_SIZE_MD}px;
                    }}
                """)
            else:
                btn.setStyleSheet(f"""
                    QPushButton {{
                        background: {COLORS['bg_card']};
                        color: {COLORS['text_secondary']};
                        border: 1px solid {COLORS['border']};
                        border-radius: 6px;
                        padding: 6px 16px;
                        font-size: {FONT_SIZE_MD}px;
                    }}
                    QPushButton:hover {{
                        background: {COLORS['bg_mid']};
                        color: {COLORS['text_primary']};
                    }}
                """)

    # ── Timer logic ───────────────────────────────────────────────────────────
    def _tick(self):
        if self._remaining > 0:
            self._remaining -= 1
            self._refresh_ui()
        else:
            self._session_complete()

    def _session_complete(self):
        self._timer.stop()
        self._running = False
        if self._phase == "work":
            self._sessions_done += 1
            self.sessions_lbl.setText(str(self._sessions_done))
            mins = self._sessions_done * (WORK_DURATION // 60)
            self.today_lbl.setText(str(mins))
            if self._sessions_done % SESSIONS_BEFORE_LONG == 0:
                self._switch_phase("long_break")
            else:
                self._switch_phase("short_break")
        else:
            self._switch_phase("work")
        self._refresh_ui()

    def _toggle(self):
        if self._running:
            self._timer.stop()
            self._running = False
            self.start_btn.setText("▶  Start")
        else:
            self._timer.start()
            self._running = True
            self.start_btn.setText("⏸  Pause")

    def _reset(self):
        self._timer.stop()
        self._running = False
        self._remaining = self._total_secs
        self.start_btn.setText("▶  Start")
        self._refresh_ui()

    def _switch_phase(self, phase: str):
        was_running = self._running
        self._timer.stop()
        self._running = False
        self.start_btn.setText("▶  Start")

        self._phase = phase
        if phase == "work":
            self._total_secs = WORK_DURATION
            self._remaining  = WORK_DURATION
        elif phase == "short_break":
            self._total_secs = SHORT_BREAK
            self._remaining  = SHORT_BREAK
        else:
            self._total_secs = LONG_BREAK
            self._remaining  = LONG_BREAK

        self._style_phase_buttons()
        self._refresh_ui()

    def _refresh_ui(self):
        mins, secs = divmod(self._remaining, 60)
        time_str = f"{mins:02d}:{secs:02d}"

        fraction = self._remaining / self._total_secs if self._total_secs else 0

        phase_labels = {
            "work":        ("Focus Time",   COLORS["accent"]),
            "short_break": ("Short Break",  COLORS["success"]),
            "long_break":  ("Long Break",   COLORS["warning"]),
        }
        label, color = phase_labels[self._phase]
        self.ring.set_progress(fraction, time_str, label, color)
