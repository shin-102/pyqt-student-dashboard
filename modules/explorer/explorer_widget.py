"""
File Explorer module — teaching version.

What's degraded vs complete:
- Tree has no alternating row colours and minimal styling
- Detail panel replaced with a plain single QLabel (no metadata rows)
- "Open in Editor" button is always visible (even for folders / binary files)
- Breadcrumb path bar removed — replaced by a window-title style static label
- Up / Home navigation buttons removed
- Column widths not set — name column is too narrow by default
- No file-type icons in the detail area
- Splitter removed — layout is a simple VBoxLayout (tree takes full width)
"""
import os
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTreeView, QFileSystemModel,
    QLabel, QFrame, QAbstractItemView, QSizePolicy
)
from PyQt5.QtCore import Qt, QDir, QModelIndex, pyqtSignal
from PyQt5.QtGui import QFont

from shared.theme import COLORS, FONT_SIZE_MD, RADIUS_MD
from shared.widgets import SectionTitle, SubtleLabel, AccentButton, GhostButton


class ExplorerWidget(QWidget):
    """File Explorer screen — teaching version."""

    open_in_editor = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._selected_path = ""
        self._build_ui()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(20, 20, 20, 20)
        root.setSpacing(8)

        root.addWidget(SectionTitle("File Explorer", 15))

        # TODO: path bar is a plain read-only label — no breadcrumb, no editable path
        self.path_lbl = QLabel(QDir.homePath())
        self.path_lbl.setStyleSheet(f"""
            color: {COLORS['text_muted']};
            font-size: 10px;
            background: {COLORS['bg_mid']};
            border: 1px solid {COLORS['border']};
            padding: 3px 6px;
            border-radius: 3px;
        """)
        self.path_lbl.setWordWrap(False)
        root.addWidget(self.path_lbl)

        # File system model
        self.model = QFileSystemModel()
        self.model.setRootPath(QDir.homePath())
        self.model.setFilter(QDir.AllEntries | QDir.NoDotAndDotDot)

        # Tree view — no alternating rows, no custom header, no sorting indicator
        self.tree = QTreeView()
        self.tree.setModel(self.model)
        self.tree.setRootIndex(self.model.index(QDir.homePath()))
        # TODO: all 4 columns visible — "Type" column is redundant and wastes space
        # TODO: column widths are whatever Qt defaults to — Name column is too narrow
        self.tree.setSortingEnabled(False)   # TODO: sorting disabled — hard to find files
        self.tree.setSelectionMode(QAbstractItemView.SingleSelection)
        self.tree.selectionModel().currentChanged.connect(self._on_select)
        self.tree.doubleClicked.connect(self._on_double_click)
        self.tree.setStyleSheet(f"""
            QTreeView {{
                background: {COLORS['bg_card']};
                border: 1px solid {COLORS['border']};
                color: {COLORS['text_primary']};
                font-size: {FONT_SIZE_MD}px;
            }}
            QTreeView::item:selected {{
                background: {COLORS['accent_light']};
            }}
        """)
        root.addWidget(self.tree, 1)

        # Bottom row: selected file label + open button
        # TODO: "Open in Editor" is always enabled — clicking on a folder crashes
        #        the editor gracefully (shows error text) but the UX is confusing.
        #        Students should disable the button when a folder is selected.
        bottom = QHBoxLayout()
        self.selected_lbl = SubtleLabel("No file selected")
        bottom.addWidget(self.selected_lbl, 1)

        self.open_btn = AccentButton("Open in Editor")
        self.open_btn.clicked.connect(self._emit_open)
        bottom.addWidget(self.open_btn)
        root.addLayout(bottom)

    def _on_select(self, current: QModelIndex, _prev):
        path = self.model.filePath(current)
        self._selected_path = path
        name = os.path.basename(path) if path else ""
        self.selected_lbl.setText(name or "No file selected")
        # TODO: path_lbl not updated on selection — only shows home dir always
        # self.path_lbl.setText(path)  # students can uncomment this

    def _on_double_click(self, index: QModelIndex):
        path = self.model.filePath(index)
        if os.path.isdir(path):
            self.tree.setRootIndex(index)
            # TODO: path_lbl not updated when navigating into a directory
            # self.path_lbl.setText(path)

    def _emit_open(self):
        if self._selected_path:
            self.open_in_editor.emit(self._selected_path)
