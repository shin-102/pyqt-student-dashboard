"""
Todo List module — teaching version.

What's degraded vs complete:
- Tasks rendered as plain QListWidgetItem text (no custom widget)
- No priority badges — priority is just appended to the text string
- No strikethrough on completed tasks
- Checkbox styling is default OS chrome
- Filter buttons are missing (All / Active / Done)
- "Clear Completed" button is missing
- Empty-state message is missing
- Task count label is missing
- Visual hierarchy is flat — all tasks look identical
"""
import json
import os
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, QListWidget,
    QListWidgetItem, QComboBox, QLabel
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

from shared.theme import COLORS, FONT_SIZE_MD
from shared.widgets import AccentButton, DangerButton, SectionTitle, SubtleLabel, Card

DATA_FILE = os.path.join(os.path.dirname(__file__), "tasks.json")


def _load_tasks():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE) as f:
                return json.load(f)
        except Exception:
            pass
    return [
        {"text": "Review chapter 3 notes",    "priority": "High",   "done": False},
        {"text": "Submit math assignment",     "priority": "High",   "done": False},
        {"text": "Read 20 pages of history",   "priority": "Medium", "done": False},
        {"text": "Practice Spanish vocab",     "priority": "Low",    "done": True},
        {"text": "Tidy up study notes folder", "priority": "Low",    "done": True},
    ]


def _save_tasks(tasks):
    try:
        with open(DATA_FILE, "w") as f:
            json.dump(tasks, f, indent=2)
    except Exception:
        pass


class TodoWidget(QWidget):
    """Todo List screen — teaching version."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.tasks = _load_tasks()
        self._build_ui()
        self._refresh_list()

    def _build_ui(self):
        root = QVBoxLayout(self)
        # TODO: margins are uneven — left/right differ from top/bottom
        root.setContentsMargins(20, 20, 20, 10)
        root.setSpacing(8)

        root.addWidget(SectionTitle("My Tasks", 15))

        # Input area — no containing card, floats loose
        # TODO: wrap input row in a Card like the complete version
        input_row = QHBoxLayout()
        input_row.setSpacing(6)

        self.task_input = QLineEdit()
        self.task_input.setPlaceholderText("New task...")
        # TODO: input has no focus-ring styling — hard to tell when it is active
        self.task_input.setStyleSheet(f"""
            QLineEdit {{
                background: {COLORS['bg_mid']};
                color: {COLORS['text_primary']};
                border: 1px solid {COLORS['border']};
                border-radius: 3px;
                padding: 4px 8px;
            }}
        """)
        self.task_input.returnPressed.connect(self._add_task)
        input_row.addWidget(self.task_input, 1)

        self.priority_combo = QComboBox()
        self.priority_combo.addItems(["High", "Medium", "Low"])
        self.priority_combo.setCurrentIndex(1)
        self.priority_combo.setFixedWidth(90)
        # TODO: combo box has no custom styling — uses default OS look
        input_row.addWidget(self.priority_combo)

        add_btn = AccentButton("Add")
        add_btn.clicked.connect(self._add_task)
        input_row.addWidget(add_btn)

        root.addLayout(input_row)

        # TODO: filter buttons (All / Active / Done) are missing entirely

        # Task list — plain items, no custom rendering
        self.list_widget = QListWidget()
        self.list_widget.setStyleSheet(f"""
            QListWidget {{
                background: {COLORS['bg_card']};
                border: 1px solid {COLORS['border']};
                border-radius: 3px;
                color: {COLORS['text_primary']};
                font-size: {FONT_SIZE_MD}px;
            }}
            QListWidget::item {{
                padding: 6px 8px;
                border-bottom: 1px solid {COLORS['border']};
            }}
            QListWidget::item:selected {{
                background: {COLORS['accent_light']};
            }}
        """)
        self.list_widget.itemDoubleClicked.connect(self._toggle_task_by_item)
        root.addWidget(self.list_widget, 1)

        # Delete selected button — no per-row delete buttons
        # TODO: add per-row delete buttons (DangerButton per task) like the complete version
        del_row = QHBoxLayout()
        del_row.addStretch()
        del_btn = DangerButton("Delete Selected")
        del_btn.clicked.connect(self._delete_selected)
        del_row.addWidget(del_btn)
        root.addLayout(del_row)

        # Status label at the bottom
        # TODO: count label is at the bottom instead of the header — easy to miss
        self.count_lbl = SubtleLabel("")
        root.addWidget(self.count_lbl)

    def _refresh_list(self):
        self.list_widget.clear()
        for task in self.tasks:
            # Priority is just a text suffix — no colour, no badge
            prefix = "[✓] " if task["done"] else "[ ] "
            item = QListWidgetItem(f"{prefix}{task['text']}  [{task['priority']}]")
            # TODO: done tasks show no strikethrough — they look identical to active tasks
            if task["done"]:
                item.setForeground(__import__('PyQt5.QtGui', fromlist=['QColor']).QColor(COLORS["text_muted"]))
            self.list_widget.addItem(item)

        active = sum(1 for t in self.tasks if not t["done"])
        self.count_lbl.setText(f"{active} active, {len(self.tasks)} total")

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

    def _toggle_task_by_item(self, item):
        row = self.list_widget.row(item)
        if 0 <= row < len(self.tasks):
            self.tasks[row]["done"] = not self.tasks[row]["done"]
            _save_tasks(self.tasks)
            self._refresh_list()

    def _delete_selected(self):
        row = self.list_widget.currentRow()
        if 0 <= row < len(self.tasks):
            self.tasks.pop(row)
            _save_tasks(self.tasks)
            self._refresh_list()
