"""
Todo List module — complete version.
Features: add, delete, check-off, priority tags, empty-state, item count.
"""
import json
import os
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, QListWidget,
    QListWidgetItem, QLabel, QComboBox, QFrame, QSizePolicy,
    QAbstractItemView, QCheckBox
)
from PyQt5.QtCore import Qt, QSize
from PyQt5.QtGui import QFont, QColor

from shared.theme import COLORS, FONT_SIZE_MD, FONT_SIZE_LG, SPACING_MD, SPACING_SM
from shared.widgets import (AccentButton, DangerButton, GhostButton,
                            SectionTitle, SubtleLabel, Card, Badge, Divider)

PRIORITY_META = {
    "High":   ("danger",  "🔴"),
    "Medium": ("warning", "🟡"),
    "Low":    ("success", "🟢"),
}

DATA_FILE = os.path.join(os.path.dirname(__file__), "tasks.json")


def _load_tasks() -> list[dict]:
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE) as f:
                return json.load(f)
        except Exception:
            pass
    # Sample data on first run
    return [
        {"text": "Review chapter 3 notes",    "priority": "High",   "done": False},
        {"text": "Submit math assignment",     "priority": "High",   "done": False},
        {"text": "Read 20 pages of history",   "priority": "Medium", "done": False},
        {"text": "Practice Spanish vocab",     "priority": "Low",    "done": True},
        {"text": "Tidy up study notes folder", "priority": "Low",    "done": True},
    ]


def _save_tasks(tasks: list[dict]) -> None:
    try:
        with open(DATA_FILE, "w") as f:
            json.dump(tasks, f, indent=2)
    except Exception:
        pass


class TaskItem(QWidget):
    """Custom widget rendered inside each QListWidgetItem."""

    def __init__(self, task: dict, on_toggle, on_delete, parent=None):
        super().__init__(parent)
        self.task = task
        self.on_toggle = on_toggle
        self.on_delete = on_delete
        self._build()

    def _build(self):
        row = QHBoxLayout(self)
        row.setContentsMargins(12, 8, 12, 8)
        row.setSpacing(12)

        # Checkbox
        self.check = QCheckBox()
        self.check.setChecked(self.task["done"])
        self.check.setStyleSheet(f"""
            QCheckBox::indicator {{
                width: 18px;
                height: 18px;
                border: 2px solid {COLORS['accent']};
                border-radius: 4px;
                background: transparent;
            }}
            QCheckBox::indicator:checked {{
                background: {COLORS['accent']};
                image: none;
            }}
        """)
        self.check.stateChanged.connect(lambda _: self.on_toggle(self.task))
        row.addWidget(self.check)

        # Task text
        self.text_lbl = QLabel(self.task["text"])
        self.text_lbl.setWordWrap(True)
        font = QFont()
        font.setPointSize(FONT_SIZE_MD)
        if self.task["done"]:
            font.setStrikeOut(True)
            self.text_lbl.setStyleSheet(f"color: {COLORS['text_muted']}; background: transparent;")
        else:
            self.text_lbl.setStyleSheet(f"color: {COLORS['text_primary']}; background: transparent;")
        self.text_lbl.setFont(font)
        self.text_lbl.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        row.addWidget(self.text_lbl, 1)

        # Priority badge
        color_key, icon = PRIORITY_META.get(self.task["priority"], ("muted", ""))
        badge = Badge(f"{icon} {self.task['priority']}", color_key)
        badge.setFixedWidth(80)
        row.addWidget(badge)

        # Delete button
        del_btn = DangerButton("✕")
        del_btn.setFixedSize(32, 32)
        del_btn.setStyleSheet(del_btn.styleSheet() + "padding: 0px; font-size: 12px;")
        del_btn.clicked.connect(lambda: self.on_delete(self.task))
        row.addWidget(del_btn)

        self.setStyleSheet(f"""
            QWidget {{
                background: {'%s' % COLORS['bg_mid'] if self.task['done'] else '%s' % COLORS['bg_card']};
                border-radius: 8px;
            }}
        """)


class TodoWidget(QWidget):
    """Full Todo List screen."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.tasks = _load_tasks()
        self._build_ui()
        self._refresh_list()

    # ── Build ─────────────────────────────────────────────────────────────────
    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(SPACING_LG := 24, SPACING_LG, SPACING_LG, SPACING_LG)
        root.setSpacing(SPACING_MD := 16)

        # Header
        hdr = QHBoxLayout()
        title = SectionTitle("📋  My Tasks", 18)
        hdr.addWidget(title)
        hdr.addStretch()
        self.count_lbl = SubtleLabel("")
        hdr.addWidget(self.count_lbl)
        root.addLayout(hdr)

        # Input card
        input_card = Card(padding=14)
        input_row = QHBoxLayout()
        input_row.setSpacing(10)

        self.task_input = QLineEdit()
        self.task_input.setPlaceholderText("What do you need to do?")
        self.task_input.setMinimumHeight(38)
        self.task_input.setStyleSheet(f"""
            QLineEdit {{
                background: {COLORS['bg_mid']};
                color: {COLORS['text_primary']};
                border: 1px solid {COLORS['border']};
                border-radius: 6px;
                padding: 6px 12px;
                font-size: {FONT_SIZE_MD}px;
            }}
            QLineEdit:focus {{ border: 1px solid {COLORS['accent']}; }}
        """)
        self.task_input.returnPressed.connect(self._add_task)
        input_row.addWidget(self.task_input, 1)

        self.priority_combo = QComboBox()
        self.priority_combo.addItems(["High", "Medium", "Low"])
        self.priority_combo.setCurrentIndex(1)
        self.priority_combo.setFixedWidth(100)
        self.priority_combo.setStyleSheet(f"""
            QComboBox {{
                background: {COLORS['bg_mid']};
                color: {COLORS['text_primary']};
                border: 1px solid {COLORS['border']};
                border-radius: 6px;
                padding: 6px 10px;
            }}
            QComboBox::drop-down {{ border: none; width: 20px; }}
            QComboBox QAbstractItemView {{
                background: {COLORS['bg_card']};
                color: {COLORS['text_primary']};
                selection-background-color: {COLORS['accent']};
            }}
        """)
        input_row.addWidget(self.priority_combo)

        add_btn = AccentButton("+ Add Task")
        add_btn.setFixedHeight(38)
        add_btn.clicked.connect(self._add_task)
        input_row.addWidget(add_btn)

        input_card.layout().addLayout(input_row)
        root.addWidget(input_card)

        # Filter row
        filter_row = QHBoxLayout()
        filter_row.setSpacing(8)
        filter_row.addWidget(SubtleLabel("Filter:"))
        for label in ("All", "Active", "Done"):
            btn = GhostButton(label)
            btn.setFixedHeight(30)
            btn.setProperty("filter", label)
            btn.clicked.connect(lambda _, l=label: self._apply_filter(l))
            filter_row.addWidget(btn)
        filter_row.addStretch()

        clear_btn = GhostButton("Clear Completed")
        clear_btn.setFixedHeight(30)
        clear_btn.clicked.connect(self._clear_done)
        filter_row.addWidget(clear_btn)
        root.addLayout(filter_row)

        # Task list
        self.list_widget = QListWidget()
        self.list_widget.setStyleSheet(f"""
            QListWidget {{
                background: transparent;
                border: none;
                outline: none;
            }}
            QListWidget::item {{
                background: transparent;
                border: none;
                padding: 3px 0;
            }}
            QListWidget::item:selected {{
                background: transparent;
            }}
        """)
        self.list_widget.setSpacing(4)
        self.list_widget.setSelectionMode(QAbstractItemView.NoSelection)
        self.list_widget.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        root.addWidget(self.list_widget, 1)

        # Empty state
        self.empty_lbl = QLabel("🎉  No tasks here!\nAdd one above to get started.")
        self.empty_lbl.setAlignment(Qt.AlignCenter)
        self.empty_lbl.setStyleSheet(f"color: {COLORS['text_muted']}; font-size: 15px; background: transparent;")
        self.empty_lbl.hide()
        root.addWidget(self.empty_lbl)

        self._active_filter = "All"

    # ── Refresh ───────────────────────────────────────────────────────────────
    def _refresh_list(self):
        self.list_widget.clear()
        f = self._active_filter
        shown = [t for t in self.tasks if
                 (f == "All") or
                 (f == "Active" and not t["done"]) or
                 (f == "Done"   and     t["done"])]

        active = sum(1 for t in self.tasks if not t["done"])
        total  = len(self.tasks)
        self.count_lbl.setText(f"{active} active / {total} total")

        if not shown:
            self.list_widget.hide()
            self.empty_lbl.show()
        else:
            self.empty_lbl.hide()
            self.list_widget.show()
            for task in shown:
                item = QListWidgetItem(self.list_widget)
                w = TaskItem(task, self._toggle_task, self._delete_task)
                item.setSizeHint(QSize(0, 58))
                self.list_widget.setItemWidget(item, w)

    # ── Actions ───────────────────────────────────────────────────────────────
    def _add_task(self):
        text = self.task_input.text().strip()
        if not text:
            return
        self.tasks.insert(0, {
            "text":     text,
            "priority": self.priority_combo.currentText(),
            "done":     False,
        })
        self.task_input.clear()
        _save_tasks(self.tasks)
        self._refresh_list()

    def _toggle_task(self, task: dict):
        task["done"] = not task["done"]
        _save_tasks(self.tasks)
        self._refresh_list()

    def _delete_task(self, task: dict):
        self.tasks = [t for t in self.tasks if t is not task]
        _save_tasks(self.tasks)
        self._refresh_list()

    def _apply_filter(self, label: str):
        self._active_filter = label
        self._refresh_list()

    def _clear_done(self):
        self.tasks = [t for t in self.tasks if not t["done"]]
        _save_tasks(self.tasks)
        self._refresh_list()
