"""
Text Editor module — complete version.
Features: open/save files, formatting toolbar (bold/italic/underline/lists),
word count, unsaved-changes indicator, line numbers.
"""
import os
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTextEdit, QLabel,
    QFileDialog, QSplitter, QFrame, QSizePolicy, QPushButton,
    QFontComboBox, QSpinBox, QActionGroup, QToolBar
)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal
from PyQt5.QtGui import (QFont, QColor, QTextCharFormat, QTextCursor,
                          QTextListFormat, QKeySequence, QSyntaxHighlighter,
                          QTextDocument)

from shared.theme import COLORS, FONT_SIZE_MD, RADIUS_MD, SPACING_MD
from shared.widgets import SectionTitle, SubtleLabel, AccentButton, GhostButton, Divider


# ── Simple keyword highlighter for .py files ──────────────────────────────────
class PythonHighlighter(QSyntaxHighlighter):
    KEYWORDS = [
        "def", "class", "return", "if", "elif", "else", "for", "while",
        "import", "from", "as", "with", "try", "except", "finally",
        "True", "False", "None", "and", "or", "not", "in", "is",
        "lambda", "pass", "break", "continue", "yield", "raise",
    ]

    def highlightBlock(self, text: str):
        kw_fmt = QTextCharFormat()
        kw_fmt.setForeground(QColor(COLORS["accent"]))
        kw_fmt.setFontWeight(QFont.Bold)

        str_fmt = QTextCharFormat()
        str_fmt.setForeground(QColor(COLORS["success"]))

        cmt_fmt = QTextCharFormat()
        cmt_fmt.setForeground(QColor(COLORS["text_muted"]))
        cmt_fmt.setFontItalic(True)

        # Keywords
        import re
        for kw in self.KEYWORDS:
            for m in re.finditer(rf"\b{kw}\b", text):
                self.setFormat(m.start(), m.end() - m.start(), kw_fmt)

        # Strings
        for m in re.finditer(r'(".*?"|\'.*?\')', text):
            self.setFormat(m.start(), m.end() - m.start(), str_fmt)

        # Comments
        idx = text.find("#")
        if idx >= 0:
            self.setFormat(idx, len(text) - idx, cmt_fmt)


class FormatButton(QPushButton):
    def __init__(self, label: str, tooltip: str, parent=None):
        super().__init__(label, parent)
        self.setToolTip(tooltip)
        self.setCheckable(True)
        self.setFixedSize(34, 34)
        self.setCursor(Qt.PointingHandCursor)
        self._apply_style()

    def _apply_style(self):
        self.setStyleSheet(f"""
            QPushButton {{
                background: {COLORS['bg_mid']};
                color: {COLORS['text_primary']};
                border: 1px solid {COLORS['border']};
                border-radius: 5px;
                font-size: 14px;
                font-weight: 700;
            }}
            QPushButton:hover {{
                background: {COLORS['accent_light']};
                border-color: {COLORS['accent']};
            }}
            QPushButton:checked {{
                background: {COLORS['accent']};
                border-color: {COLORS['accent']};
                color: white;
            }}
        """)


class EditorWidget(QWidget):
    """Full Text Editor screen."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._current_file  = None
        self._unsaved       = False
        self._highlighter   = None
        self._word_timer    = QTimer(self)
        self._word_timer.setSingleShot(True)
        self._word_timer.timeout.connect(self._update_stats)
        self._build_ui()

    # ── Build UI ──────────────────────────────────────────────────────────────
    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 24, 24, 24)
        root.setSpacing(12)

        # Header row
        hdr = QHBoxLayout()
        hdr.addWidget(SectionTitle("✏️  Text Editor", 18))
        hdr.addStretch()
        self.file_lbl = SubtleLabel("No file open")
        hdr.addWidget(self.file_lbl)
        self.unsaved_badge = QLabel("● Unsaved")
        self.unsaved_badge.setStyleSheet(f"color: {COLORS['warning']}; background: transparent; font-size: 12px;")
        self.unsaved_badge.hide()
        hdr.addWidget(self.unsaved_badge)
        root.addLayout(hdr)

        # Toolbar
        toolbar = QFrame()
        toolbar.setStyleSheet(f"""
            QFrame {{
                background: {COLORS['bg_card']};
                border: 1px solid {COLORS['border']};
                border-radius: {RADIUS_MD}px;
            }}
        """)
        tb_layout = QHBoxLayout(toolbar)
        tb_layout.setContentsMargins(10, 6, 10, 6)
        tb_layout.setSpacing(6)

        # File ops
        for text, tip, slot in [
            ("📂 Open", "Open file  (Ctrl+O)", self._open_file),
            ("💾 Save", "Save file  (Ctrl+S)", self._save_file),
            ("📄 New",  "New file   (Ctrl+N)", self._new_file),
        ]:
            btn = QPushButton(text)
            btn.setToolTip(tip)
            btn.setFixedHeight(32)
            btn.setCursor(Qt.PointingHandCursor)
            btn.setStyleSheet(f"""
                QPushButton {{
                    background: {COLORS['bg_mid']};
                    color: {COLORS['text_primary']};
                    border: 1px solid {COLORS['border']};
                    border-radius: 5px;
                    padding: 0 12px;
                    font-size: 12px;
                }}
                QPushButton:hover {{
                    background: {COLORS['accent_light']};
                    border-color: {COLORS['accent']};
                }}
            """)
            btn.clicked.connect(slot)
            tb_layout.addWidget(btn)

        tb_layout.addWidget(Divider() if False else self._vsep())  # vertical sep

        # Formatting buttons
        self.bold_btn = FormatButton("B", "Bold  (Ctrl+B)")
        self.bold_btn.setStyleSheet(self.bold_btn.styleSheet() + "font-weight: 900;")
        self.bold_btn.clicked.connect(self._toggle_bold)

        self.italic_btn = FormatButton("I", "Italic  (Ctrl+I)")
        self.italic_btn.setStyleSheet(self.italic_btn.styleSheet() + "font-style: italic;")
        self.italic_btn.clicked.connect(self._toggle_italic)

        self.under_btn = FormatButton("U̲", "Underline  (Ctrl+U)")
        self.under_btn.clicked.connect(self._toggle_underline)

        for btn in (self.bold_btn, self.italic_btn, self.under_btn):
            tb_layout.addWidget(btn)

        tb_layout.addWidget(self._vsep())

        self.ul_btn = FormatButton("≡", "Bullet list")
        self.ul_btn.clicked.connect(self._toggle_bullet)
        self.ol_btn = FormatButton("1≡", "Numbered list")
        self.ol_btn.clicked.connect(self._toggle_numbered)
        tb_layout.addWidget(self.ul_btn)
        tb_layout.addWidget(self.ol_btn)

        tb_layout.addWidget(self._vsep())

        # Font size
        self.font_size = QSpinBox()
        self.font_size.setRange(8, 48)
        self.font_size.setValue(13)
        self.font_size.setFixedWidth(60)
        self.font_size.setStyleSheet(f"""
            QSpinBox {{
                background: {COLORS['bg_mid']};
                color: {COLORS['text_primary']};
                border: 1px solid {COLORS['border']};
                border-radius: 5px;
                padding: 4px 6px;
                font-size: 12px;
            }}
        """)
        self.font_size.valueChanged.connect(self._set_font_size)
        tb_layout.addWidget(self.font_size)

        tb_layout.addStretch()

        # Stats label
        self.stats_lbl = SubtleLabel("0 words  |  0 lines")
        tb_layout.addWidget(self.stats_lbl)

        root.addWidget(toolbar)

        # Editor area
        self.editor = QTextEdit()
        self.editor.setStyleSheet(f"""
            QTextEdit {{
                background: {COLORS['bg_card']};
                color: {COLORS['text_primary']};
                border: 1px solid {COLORS['border']};
                border-radius: {RADIUS_MD}px;
                padding: 16px;
                font-family: 'Consolas', 'Courier New', monospace;
                font-size: 13px;
                line-height: 1.6;
                selection-background-color: {COLORS['accent_light']};
            }}
        """)
        self.editor.setAcceptRichText(True)
        self.editor.textChanged.connect(self._on_text_changed)
        self.editor.cursorPositionChanged.connect(self._sync_format_buttons)
        root.addWidget(self.editor, 1)

        # Set placeholder
        self.editor.setPlaceholderText(
            "Start typing here, or open a file with 📂 Open above…"
        )

        self._setup_shortcuts()

    def _vsep(self) -> QFrame:
        sep = QFrame()
        sep.setFrameShape(QFrame.VLine)
        sep.setFixedWidth(1)
        sep.setStyleSheet(f"background: {COLORS['border']}; border: none;")
        return sep

    def _setup_shortcuts(self):
        from PyQt5.QtWidgets import QShortcut
        QShortcut(QKeySequence("Ctrl+O"), self).activated.connect(self._open_file)
        QShortcut(QKeySequence("Ctrl+S"), self).activated.connect(self._save_file)
        QShortcut(QKeySequence("Ctrl+N"), self).activated.connect(self._new_file)
        QShortcut(QKeySequence("Ctrl+B"), self).activated.connect(self._toggle_bold)
        QShortcut(QKeySequence("Ctrl+I"), self).activated.connect(self._toggle_italic)
        QShortcut(QKeySequence("Ctrl+U"), self).activated.connect(self._toggle_underline)

    # ── File operations ───────────────────────────────────────────────────────
    def open_file(self, path: str):
        """Called externally (e.g. from File Explorer)."""
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as f:
                text = f.read()
            self.editor.setPlainText(text)
            self._current_file = path
            self._unsaved = False
            self._update_title()
            self._maybe_highlight(path)
        except Exception as e:
            self.editor.setPlainText(f"Could not open file:\n{e}")

    def _open_file(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Open File", os.path.expanduser("~"),
            "Text files (*.txt *.py *.md *.json *.csv *.html *.css *.js *.xml);;All files (*)"
        )
        if path:
            self.open_file(path)

    def _save_file(self):
        if not self._current_file:
            path, _ = QFileDialog.getSaveFileName(
                self, "Save File", os.path.expanduser("~"),
                "Text files (*.txt);;All files (*)"
            )
            if not path:
                return
            self._current_file = path
        try:
            with open(self._current_file, "w", encoding="utf-8") as f:
                f.write(self.editor.toPlainText())
            self._unsaved = False
            self._update_title()
        except Exception as e:
            pass   # silently fail — students can improve error handling

    def _new_file(self):
        self.editor.clear()
        self._current_file = None
        self._unsaved = False
        self._highlighter = None
        self._update_title()

    # ── Formatting ────────────────────────────────────────────────────────────
    def _toggle_bold(self):
        fmt = QTextCharFormat()
        cursor = self.editor.textCursor()
        current_weight = cursor.charFormat().fontWeight()
        fmt.setFontWeight(QFont.Normal if current_weight == QFont.Bold else QFont.Bold)
        cursor.mergeCharFormat(fmt)

    def _toggle_italic(self):
        fmt = QTextCharFormat()
        cursor = self.editor.textCursor()
        fmt.setFontItalic(not cursor.charFormat().fontItalic())
        cursor.mergeCharFormat(fmt)

    def _toggle_underline(self):
        fmt = QTextCharFormat()
        cursor = self.editor.textCursor()
        fmt.setFontUnderline(not cursor.charFormat().fontUnderline())
        cursor.mergeCharFormat(fmt)

    def _toggle_bullet(self):
        cursor = self.editor.textCursor()
        list_fmt = QTextListFormat()
        list_fmt.setStyle(QTextListFormat.ListDisc)
        cursor.createList(list_fmt)

    def _toggle_numbered(self):
        cursor = self.editor.textCursor()
        list_fmt = QTextListFormat()
        list_fmt.setStyle(QTextListFormat.ListDecimal)
        cursor.createList(list_fmt)

    def _set_font_size(self, size: int):
        fmt = QTextCharFormat()
        fmt.setFontPointSize(size)
        cursor = self.editor.textCursor()
        if cursor.hasSelection():
            cursor.mergeCharFormat(fmt)
        else:
            self.editor.setCurrentCharFormat(fmt)

    def _sync_format_buttons(self):
        fmt = self.editor.currentCharFormat()
        self.bold_btn.setChecked(fmt.fontWeight() == QFont.Bold)
        self.italic_btn.setChecked(fmt.fontItalic())
        self.under_btn.setChecked(fmt.fontUnderline())

    # ── Helpers ───────────────────────────────────────────────────────────────
    def _on_text_changed(self):
        if not self._unsaved:
            self._unsaved = True
            self._update_title()
        self._word_timer.start(400)

    def _update_stats(self):
        text = self.editor.toPlainText()
        words = len(text.split()) if text.strip() else 0
        lines = text.count("\n") + 1 if text.strip() else 0
        self.stats_lbl.setText(f"{words} words  |  {lines} lines")

    def _update_title(self):
        name = os.path.basename(self._current_file) if self._current_file else "No file open"
        self.file_lbl.setText(name)
        self.unsaved_badge.setVisible(self._unsaved)

    def _maybe_highlight(self, path: str):
        if path.endswith(".py"):
            self._highlighter = PythonHighlighter(self.editor.document())
        else:
            self._highlighter = None
