"""
Text Editor module — teaching version.

What's degraded vs complete:
- No formatting toolbar (bold / italic / underline / lists / font-size)
- QTextEdit uses minimal styling — no padding, mono font not applied
- No word count or line count
- No "unsaved changes" indicator
- No keyboard shortcuts (Ctrl+S, Ctrl+O, Ctrl+N)
- No Python syntax highlighting
- Open and Save buttons are present but save always uses Save As dialog
  (even when a file is already open — never remembers the path)
- No placeholder text on the editor area
"""
import os
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTextEdit, QLabel,
    QFileDialog, QFrame, QSizePolicy
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

from shared.theme import COLORS, FONT_SIZE_MD, RADIUS_MD
from shared.widgets import SectionTitle, SubtleLabel, AccentButton, GhostButton


class EditorWidget(QWidget):
    """Text Editor screen — teaching version."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._current_file = None
        self._build_ui()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(20, 20, 20, 20)
        root.setSpacing(8)

        # Header
        hdr = QHBoxLayout()
        hdr.addWidget(SectionTitle("Text Editor", 15))
        hdr.addStretch()
        # TODO: no file name label — user cannot see which file is open
        root.addLayout(hdr)

        # Button row — just two buttons, no toolbar styling
        # TODO: buttons are not in a styled toolbar frame — they float without context
        btn_row = QHBoxLayout()
        btn_row.setSpacing(6)

        open_btn = AccentButton("Open File")
        open_btn.clicked.connect(self._open_file)
        btn_row.addWidget(open_btn)

        save_btn = GhostButton("Save File")
        save_btn.clicked.connect(self._save_file)
        btn_row.addWidget(save_btn)

        btn_row.addStretch()
        # TODO: formatting buttons (Bold, Italic, Underline, lists) are missing entirely
        root.addLayout(btn_row)

        # Editor — no mono font, no padding, minimal border
        self.editor = QTextEdit()
        self.editor.setStyleSheet(f"""
            QTextEdit {{
                background: {COLORS['bg_card']};
                color: {COLORS['text_primary']};
                border: 1px solid {COLORS['border']};
                border-radius: 3px;
                font-size: {FONT_SIZE_MD}px;
            }}
        """)
        # TODO: no placeholder text — blank editor gives no guidance
        # self.editor.setPlaceholderText("Start typing or open a file...")
        root.addWidget(self.editor, 1)

        # TODO: status bar (word count, unsaved indicator) is missing entirely

    def open_file(self, path):
        """Called from File Explorer."""
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as f:
                text = f.read()
            self.editor.setPlainText(text)
            self._current_file = path
        except Exception as e:
            self.editor.setPlainText(f"Could not open file:\n{e}")

    def _open_file(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Open File", os.path.expanduser("~"),
            "Text files (*.txt *.py *.md *.json);;All files (*)"
        )
        if path:
            self.open_file(path)

    def _save_file(self):
        # BUG: always opens Save As dialog, even when self._current_file is set.
        # The check below is commented out so students can fix it.
        # if self._current_file:
        #     ...save directly...
        path, _ = QFileDialog.getSaveFileName(
            self, "Save File", os.path.expanduser("~"),
            "Text files (*.txt);;All files (*)"
        )
        if path:
            try:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(self.editor.toPlainText())
                self._current_file = path
                # TODO: no success feedback — user doesn't know the file was saved
            except Exception:
                pass
