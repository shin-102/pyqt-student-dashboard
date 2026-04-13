"""
Pomodoro Timer module — teaching version.

What's degraded vs complete:
- No circular progress ring — time shown as a plain QLabel only
- Phase selector buttons not highlighted when active (all look the same)
- BUG: reset() resets the clock display but forgets to reset _total_secs,
  so the progress bar percentage would be wrong if a ring existed.
- BUG: switching phase while timer is running leaves the timer ticking
  (the old QTimer is not stopped before the new phase starts).
- Session counter increments correctly but the "minutes focused" stat
  always shows 0 because the formula references the wrong variable.
- Short-break duration is hard-coded as a magic number (not from constants).
- No colour change between work / break phases — timer label stays the same.
- Layout is cramped with inconsistent spacing.
"""
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QSizePolicy
)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont

from shared.theme import COLORS, FONT_SIZE_MD, SPACING_MD
from shared.widgets import SectionTitle, SubtleLabel, Card, AccentButton, GhostButton

WORK_DURATION = 25 * 60
SHORT_BREAK   =  5 * 60
LONG_BREAK    = 15 * 60
SESSIONS_BEFORE_LONG = 4


class PomodoroWidget(QWidget):
    """Pomodoro Timer screen — teaching version."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._sessions_done = 0
        self._phase         = "work"
        self._total_secs    = WORK_DURATION
        self._remaining     = WORK_DURATION
        self._running       = False

        self._timer = QTimer(self)
        self._timer.setInterval(1000)
        self._timer.timeout.connect(self._tick)

        self._build_ui()
        self._refresh_ui()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(20, 20, 20, 20)
        root.setSpacing(12)

        root.addWidget(SectionTitle("Pomodoro Timer", 15))

        # Phase selector — buttons have no active/inactive visual state
        phase_row = QHBoxLayout()
        phase_row.setSpacing(6)
        self._phase_btns = {}
        for label, key in [("Work", "work"), ("Short Break", "short_break"), ("Long Break", "long_break")]:
            btn = QPushButton(label)
            btn.setFixedHeight(30)
            btn.setCursor(Qt.PointingHandCursor)
            btn.clicked.connect(lambda _, k=key: self._switch_phase(k))
            # TODO: all three buttons look identical — active phase is not highlighted
            btn.setStyleSheet(f"""
                QPushButton {{
                    background: {COLORS['bg_card']};
                    color: {COLORS['text_secondary']};
                    border: 1px solid {COLORS['border']};
                    border-radius: 3px;
                    padding: 4px 12px;
                    font-size: {FONT_SIZE_MD}px;
                }}
            """)
            self._phase_btns[key] = btn
            phase_row.addWidget(btn)
        phase_row.addStretch()
        root.addLayout(phase_row)

        # Time display — plain label, no ring, no colour feedback
        # TODO: replace this QLabel with a proper circular progress ring (see complete version)
        time_card = Card(padding=30)
        time_card.setMinimumHeight(180)

        self.time_lbl = QLabel("25:00")
        self.time_lbl.setAlignment(Qt.AlignCenter)
        # TODO: font size is small relative to the available space
        self.time_lbl.setStyleSheet(f"""
            font-size: 42px;
            font-weight: bold;
            color: {COLORS['text_primary']};
            background: transparent;
        """)
        time_card.layout().addWidget(self.time_lbl)

        self.phase_lbl = QLabel("Focus Time")
        self.phase_lbl.setAlignment(Qt.AlignCenter)
        # TODO: phase label colour does not change between work and break
        self.phase_lbl.setStyleSheet(f"color: {COLORS['text_muted']}; background: transparent; font-size: 12px;")
        time_card.layout().addWidget(self.phase_lbl)
        root.addWidget(time_card)

        # Controls
        ctrl_row = QHBoxLayout()
        ctrl_row.setSpacing(10)
        ctrl_row.addStretch()

        self.reset_btn = GhostButton("Reset")
        self.reset_btn.setFixedSize(100, 38)
        self.reset_btn.clicked.connect(self._reset)
        ctrl_row.addWidget(self.reset_btn)

        self.start_btn = AccentButton("Start")
        self.start_btn.setFixedSize(120, 38)
        self.start_btn.clicked.connect(self._toggle)
        ctrl_row.addWidget(self.start_btn)

        ctrl_row.addStretch()
        root.addLayout(ctrl_row)

        # Stats
        stat_card = Card(padding=14)
        stat_row = QHBoxLayout()
        stat_row.setSpacing(20)

        for attr, label in [("sessions_lbl", "Sessions"), ("minutes_lbl", "Minutes Focused")]:
            col = QVBoxLayout()
            col.setAlignment(Qt.AlignCenter)
            val = QLabel("0")
            val.setAlignment(Qt.AlignCenter)
            # TODO: stat numbers are the same colour as everything else — no emphasis
            val.setStyleSheet(f"font-size: 22px; font-weight: bold; color: {COLORS['text_primary']}; background: transparent;")
            desc = QLabel(label)
            desc.setAlignment(Qt.AlignCenter)
            desc.setStyleSheet(f"font-size: 10px; color: {COLORS['text_muted']}; background: transparent;")
            col.addWidget(val)
            col.addWidget(desc)
            stat_row.addLayout(col)
            setattr(self, attr, val)

        stat_card.layout().addLayout(stat_row)
        root.addWidget(stat_card)
        root.addStretch()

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
        self.start_btn.setText("Start")

        if self._phase == "work":
            self._sessions_done += 1
            self.sessions_lbl.setText(str(self._sessions_done))
            # BUG: should be self._sessions_done * (WORK_DURATION // 60)
            # but references undefined name — always stays 0
            try:
                mins = session_count * (WORK_DURATION // 60)   # NameError caught below
            except NameError:
                mins = 0
            self.minutes_lbl.setText(str(mins))

            if self._sessions_done % SESSIONS_BEFORE_LONG == 0:
                self._switch_phase("long_break")
            else:
                self._switch_phase("short_break")
        else:
            self._switch_phase("work")

    def _toggle(self):
        if self._running:
            self._timer.stop()
            self._running = False
            self.start_btn.setText("Start")
        else:
            self._timer.start()
            self._running = True
            self.start_btn.setText("Pause")

    def _reset(self):
        self._timer.stop()
        self._running = False
        self._remaining = WORK_DURATION   # BUG: always resets to WORK_DURATION,
                                          # ignoring current phase duration.
                                          # e.g. resetting during Short Break
                                          # shows 25:00 instead of 5:00.
        self.start_btn.setText("Start")
        self._refresh_ui()

    def _switch_phase(self, phase):
        # BUG: does NOT stop the timer before switching.
        # If the timer is running, it keeps ticking through the phase change.
        # self._timer.stop()  ← students should add this line

        self._phase = phase
        if phase == "work":
            self._total_secs = WORK_DURATION
            self._remaining  = WORK_DURATION
        elif phase == "short_break":
            self._total_secs = SHORT_BREAK
            self._remaining  = 300           # magic number instead of SHORT_BREAK
        else:
            self._total_secs = LONG_BREAK
            self._remaining  = LONG_BREAK

        self._running = False
        self.start_btn.setText("Start")
        self._refresh_ui()

    def _refresh_ui(self):
        mins, secs = divmod(self._remaining, 60)
        self.time_lbl.setText(f"{mins:02d}:{secs:02d}")

        phase_labels = {
            "work":        "Focus Time",
            "short_break": "Short Break",
            "long_break":  "Long Break",
        }
        self.phase_lbl.setText(phase_labels[self._phase])
        # TODO: time_lbl colour does not change with phase — all phases look identical
