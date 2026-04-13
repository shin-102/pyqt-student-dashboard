"""
File Explorer module — complete version.
Features: directory tree, file detail panel, open-in-editor signal, breadcrumb path.
"""
import os
import datetime
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTreeView, QFileSystemModel,
    QLabel, QSplitter, QFrame, QAbstractItemView, QLineEdit,
    QSizePolicy, QPushButton, QListWidget, QListWidgetItem
)
from PyQt5.QtCore import Qt, QDir, QModelIndex, pyqtSignal, QSortFilterProxyModel
from PyQt5.QtGui import QFont, QColor

from shared.theme import COLORS, FONT_SIZE_MD, SPACING_MD, SPACING_LG, RADIUS_MD
from shared.widgets import SectionTitle, SubtleLabel, Card, AccentButton, GhostButton, Divider


def _fmt_size(nbytes: int) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if nbytes < 1024:
            return f"{nbytes:.1f} {unit}"
        nbytes /= 1024
    return f"{nbytes:.1f} TB"


def _fmt_time(ts: float) -> str:
    return datetime.datetime.fromtimestamp(ts).strftime("%Y-%m-%d  %H:%M")


class FileDetailPanel(QFrame):
    """Right panel showing info about the selected file/folder."""

    open_requested = pyqtSignal(str)  # path

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet(f"""
            QFrame {{
                background: {COLORS['bg_card']};
                border-radius: {RADIUS_MD}px;
                border: 1px solid {COLORS['border']};
            }}
        """)
        self._build()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        self.icon_lbl = QLabel("📁")
        self.icon_lbl.setAlignment(Qt.AlignCenter)
        self.icon_lbl.setStyleSheet("font-size: 48px; background: transparent; border: none;")
        layout.addWidget(self.icon_lbl)

        self.name_lbl = QLabel("Select a file or folder")
        self.name_lbl.setAlignment(Qt.AlignCenter)
        self.name_lbl.setWordWrap(True)
        self.name_lbl.setStyleSheet(f"""
            font-size: 14px;
            font-weight: 700;
            color: {COLORS['text_primary']};
            background: transparent;
            border: none;
        """)
        layout.addWidget(self.name_lbl)

        layout.addWidget(Divider())

        # Metadata rows
        self.meta_frame = QFrame()
        self.meta_frame.setStyleSheet("background: transparent; border: none;")
        self.meta_layout = QVBoxLayout(self.meta_frame)
        self.meta_layout.setSpacing(6)
        self.meta_layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.meta_frame)

        layout.addStretch()

        self.open_btn = AccentButton("📂  Open in Editor")
        self.open_btn.setVisible(False)
        self.open_btn.clicked.connect(self._emit_open)
        layout.addWidget(self.open_btn)

        self._current_path = ""

    def _add_meta_row(self, key: str, value: str):
        row = QHBoxLayout()
        k = QLabel(key)
        k.setStyleSheet(f"color: {COLORS['text_muted']}; font-size: 11px; background: transparent; border: none;")
        k.setFixedWidth(80)
        v = QLabel(value)
        v.setStyleSheet(f"color: {COLORS['text_secondary']}; font-size: 11px; background: transparent; border: none;")
        v.setWordWrap(True)
        row.addWidget(k)
        row.addWidget(v, 1)
        self.meta_layout.addLayout(row)

    def show_path(self, path: str):
        self._current_path = path
        # Clear old meta rows
        while self.meta_layout.count():
            item = self.meta_layout.takeAt(0)
            if item.layout():
                while item.layout().count():
                    child = item.layout().takeAt(0)
                    if child.widget():
                        child.widget().deleteLater()
            elif item.widget():
                item.widget().deleteLater()

        if not path or not os.path.exists(path):
            self.name_lbl.setText("Select a file or folder")
            self.icon_lbl.setText("📁")
            self.open_btn.setVisible(False)
            return

        name = os.path.basename(path) or path
        is_dir = os.path.isdir(path)

        self.name_lbl.setText(name)
        self.icon_lbl.setText("📁" if is_dir else self._file_icon(name))

        try:
            stat = os.stat(path)
            self._add_meta_row("Type",     "Folder" if is_dir else os.path.splitext(name)[1].upper() or "File")
            self._add_meta_row("Modified", _fmt_time(stat.st_mtime))
            if not is_dir:
                self._add_meta_row("Size", _fmt_size(stat.st_size))
            self._add_meta_row("Path",     path)
        except OSError:
            pass

        # Show "open in editor" only for text-like files
        text_exts = {".txt", ".py", ".md", ".json", ".csv", ".html",
                     ".css", ".js", ".xml", ".yaml", ".yml", ".ini", ".cfg"}
        is_text = not is_dir and os.path.splitext(name)[1].lower() in text_exts
        self.open_btn.setVisible(is_text)

    def _file_icon(self, name: str) -> str:
        ext = os.path.splitext(name)[1].lower()
        icons = {
            ".py": "🐍", ".txt": "📄", ".md": "📝", ".pdf": "📕",
            ".png": "🖼️", ".jpg": "🖼️", ".jpeg": "🖼️", ".gif": "🖼️",
            ".mp3": "🎵", ".mp4": "🎬", ".zip": "📦", ".json": "📋",
            ".csv": "📊", ".html": "🌐", ".css": "🎨", ".js": "⚙️",
        }
        return icons.get(ext, "📄")

    def _emit_open(self):
        if self._current_path:
            self.open_requested.emit(self._current_path)


class ExplorerWidget(QWidget):
    """Full File Explorer screen."""

    open_in_editor = pyqtSignal(str)  # forwarded to main window

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 24, 24, 24)
        root.setSpacing(16)

        # Header
        hdr = QHBoxLayout()
        hdr.addWidget(SectionTitle("📂  File Explorer", 18))
        hdr.addStretch()

        home_btn = GhostButton("🏠  Home")
        home_btn.setFixedHeight(32)
        home_btn.clicked.connect(self._go_home)
        hdr.addWidget(home_btn)
        root.addLayout(hdr)

        # Breadcrumb / path bar
        path_row = QHBoxLayout()
        path_row.setSpacing(8)
        self.path_edit = QLineEdit()
        self.path_edit.setReadOnly(True)
        self.path_edit.setStyleSheet(f"""
            QLineEdit {{
                background: {COLORS['bg_card']};
                color: {COLORS['text_secondary']};
                border: 1px solid {COLORS['border']};
                border-radius: 6px;
                padding: 5px 10px;
                font-size: 12px;
            }}
        """)
        path_row.addWidget(self.path_edit, 1)

        up_btn = GhostButton("↑ Up")
        up_btn.setFixedWidth(70)
        up_btn.setFixedHeight(32)
        up_btn.clicked.connect(self._go_up)
        path_row.addWidget(up_btn)
        root.addLayout(path_row)

        # Splitter: tree + detail panel
        splitter = QSplitter(Qt.Horizontal)
        splitter.setChildrenCollapsible(False)
        splitter.setHandleWidth(2)

        # Tree
        self.model = QFileSystemModel()
        self.model.setRootPath(QDir.homePath())
        self.model.setFilter(QDir.AllEntries | QDir.NoDotAndDotDot | QDir.Hidden)

        self.tree = QTreeView()
        self.tree.setModel(self.model)
        self.tree.setRootIndex(self.model.index(QDir.homePath()))
        self.tree.setColumnWidth(0, 220)
        self.tree.hideColumn(2)   # type column — redundant
        self.tree.setAnimated(True)
        self.tree.setAlternatingRowColors(True)
        self.tree.setSortingEnabled(True)
        self.tree.sortByColumn(0, Qt.AscendingOrder)
        self.tree.setSelectionMode(QAbstractItemView.SingleSelection)
        self.tree.selectionModel().currentChanged.connect(self._on_select)
        self.tree.doubleClicked.connect(self._on_double_click)
        self.tree.setStyleSheet(f"""
            QTreeView {{
                background: {COLORS['bg_card']};
                border: 1px solid {COLORS['border']};
                border-radius: {RADIUS_MD}px;
                color: {COLORS['text_primary']};
                font-size: {FONT_SIZE_MD}px;
                outline: none;
            }}
            QTreeView::item {{
                padding: 4px 8px;
                border-radius: 4px;
            }}
            QTreeView::item:selected {{
                background: {COLORS['accent_light']};
                color: {COLORS['text_primary']};
            }}
            QTreeView::item:hover {{
                background: {COLORS['bg_mid']};
            }}
            QHeaderView::section {{
                background: {COLORS['bg_mid']};
                color: {COLORS['text_secondary']};
                border: none;
                padding: 6px 8px;
                font-size: 11px;
                font-weight: 700;
            }}
        """)
        splitter.addWidget(self.tree)

        # Detail panel
        self.detail = FileDetailPanel()
        self.detail.open_requested.connect(self.open_in_editor)
        self.detail.setMinimumWidth(220)
        splitter.addWidget(self.detail)

        splitter.setSizes([480, 240])
        root.addWidget(splitter, 1)

        self._update_path_bar(QDir.homePath())

    # ── Navigation ────────────────────────────────────────────────────────────
    def _on_select(self, current: QModelIndex, _prev):
        path = self.model.filePath(current)
        self.detail.show_path(path)
        self._update_path_bar(path)

    def _on_double_click(self, index: QModelIndex):
        path = self.model.filePath(index)
        if os.path.isdir(path):
            self.tree.setRootIndex(index)
            self._update_path_bar(path)

    def _go_up(self):
        current_root = self.tree.rootIndex()
        parent = current_root.parent()
        if parent.isValid():
            self.tree.setRootIndex(parent)
            self._update_path_bar(self.model.filePath(parent))

    def _go_home(self):
        home = QDir.homePath()
        self.tree.setRootIndex(self.model.index(home))
        self._update_path_bar(home)

    def _update_path_bar(self, path: str):
        self.path_edit.setText(path)
