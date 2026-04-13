"""
Shared color palette, fonts, and style helpers for the Student Dashboard.
All modules import from here so the look stays consistent.
"""

# ── Palette ──────────────────────────────────────────────────────────────────
COLORS = {
    "bg_dark":      "#1E1E2E",
    "bg_mid":       "#2A2A3E",
    "bg_card":      "#313145",
    "accent":       "#7C6AF7",
    "accent_hover": "#9B8EFF",
    "accent_light": "#3D3560",
    "text_primary": "#E8E8F0",
    "text_secondary":"#9090A8",
    "text_muted":   "#5A5A72",
    "success":      "#4CAF82",
    "warning":      "#F0A050",
    "danger":       "#E05560",
    "border":       "#3E3E56",
}

# ── Typography ────────────────────────────────────────────────────────────────
FONT_FAMILY = "Segoe UI, Arial, sans-serif"
FONT_SIZE_SM  = 11
FONT_SIZE_MD  = 13
FONT_SIZE_LG  = 16
FONT_SIZE_XL  = 22
FONT_SIZE_XXL = 32

# ── Radii / spacing ───────────────────────────────────────────────────────────
RADIUS_SM = 6
RADIUS_MD = 10
RADIUS_LG = 16
SPACING_SM = 8
SPACING_MD = 16
SPACING_LG = 24

# ── Reusable QSS snippets ─────────────────────────────────────────────────────
def card_style(radius: int = RADIUS_MD) -> str:
    return f"""
        background: {COLORS['bg_card']};
        border-radius: {radius}px;
        border: 1px solid {COLORS['border']};
    """

def button_style(bg: str | None = None, hover: str | None = None) -> str:
    bg    = bg    or COLORS["accent"]
    hover = hover or COLORS["accent_hover"]
    return f"""
        QPushButton {{
            background: {bg};
            color: {COLORS['text_primary']};
            border: none;
            border-radius: {RADIUS_SM}px;
            padding: 8px 18px;
            font-size: {FONT_SIZE_MD}px;
            font-weight: 600;
        }}
        QPushButton:hover {{ background: {hover}; }}
        QPushButton:pressed {{ background: {COLORS['accent_light']}; }}
        QPushButton:disabled {{ background: {COLORS['bg_mid']}; color: {COLORS['text_muted']}; }}
    """

def input_style() -> str:
    return f"""
        QLineEdit, QTextEdit, QPlainTextEdit {{
            background: {COLORS['bg_mid']};
            color: {COLORS['text_primary']};
            border: 1px solid {COLORS['border']};
            border-radius: {RADIUS_SM}px;
            padding: 6px 10px;
            font-size: {FONT_SIZE_MD}px;
        }}
        QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus {{
            border: 1px solid {COLORS['accent']};
        }}
    """

def scroll_style() -> str:
    return f"""
        QScrollBar:vertical {{
            background: {COLORS['bg_mid']};
            width: 8px;
            border-radius: 4px;
        }}
        QScrollBar::handle:vertical {{
            background: {COLORS['accent_light']};
            border-radius: 4px;
            min-height: 20px;
        }}
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
        QScrollBar:horizontal {{
            background: {COLORS['bg_mid']};
            height: 8px;
            border-radius: 4px;
        }}
        QScrollBar::handle:horizontal {{
            background: {COLORS['accent_light']};
            border-radius: 4px;
        }}
        QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{ width: 0; }}
    """

# ── Full application stylesheet ───────────────────────────────────────────────
APP_STYLESHEET = f"""
    QWidget {{
        background: {COLORS['bg_dark']};
        color: {COLORS['text_primary']};
        font-family: {FONT_FAMILY};
        font-size: {FONT_SIZE_MD}px;
    }}
    QToolTip {{
        background: {COLORS['bg_card']};
        color: {COLORS['text_primary']};
        border: 1px solid {COLORS['border']};
        padding: 4px 8px;
        border-radius: {RADIUS_SM}px;
    }}
    QSplitter::handle {{
        background: {COLORS['border']};
    }}
    QSplitter::handle:horizontal {{ width: 1px; }}
    QSplitter::handle:vertical   {{ height: 1px; }}
    {scroll_style()}
"""
