"""
Shared color palette and style helpers — teaching version.

TODO for students: This file has a very basic colour scheme with no visual
hierarchy. You can make the app look much better by refining these values
and adding missing helpers.
"""

# ── Palette ──────────────────────────────────────────────────────────────────
COLORS = {
    "bg_dark":       "#2B2B2B",
    "bg_mid":        "#333333",
    "bg_card":       "#3C3C3C",
    "accent":        "#5A7FD6",
    "accent_hover":  "#5A7FD6",   # same as accent — hover has no effect yet
    "accent_light":  "#3A4F80",
    "text_primary":  "#DDDDDD",
    "text_secondary":"#AAAAAA",
    "text_muted":    "#777777",
    "success":       "#5A7FD6",   # reuses accent — looks identical
    "warning":       "#CCAA44",
    "danger":        "#CC5555",
    "border":        "#555555",
}

FONT_FAMILY = "Arial, sans-serif"
FONT_SIZE_SM  = 10
FONT_SIZE_MD  = 12
FONT_SIZE_LG  = 14
FONT_SIZE_XL  = 18
FONT_SIZE_XXL = 26

RADIUS_SM = 3
RADIUS_MD = 5
RADIUS_LG = 8
SPACING_SM = 4
SPACING_MD = 10
SPACING_LG = 16


def card_style(radius=RADIUS_MD):
    return f"""
        background: {COLORS['bg_card']};
        border-radius: {radius}px;
        border: 1px solid {COLORS['border']};
    """


def button_style(bg=None, hover=None):
    bg    = bg    or COLORS["accent"]
    hover = hover or COLORS["accent_hover"]
    return f"""
        QPushButton {{
            background: {bg};
            color: {COLORS['text_primary']};
            border: none;
            border-radius: {RADIUS_SM}px;
            padding: 6px 14px;
            font-size: {FONT_SIZE_MD}px;
        }}
        QPushButton:hover {{ background: {hover}; }}
        QPushButton:disabled {{ background: {COLORS['bg_mid']}; color: {COLORS['text_muted']}; }}
    """


def input_style():
    return f"""
        QLineEdit, QTextEdit, QPlainTextEdit {{
            background: {COLORS['bg_mid']};
            color: {COLORS['text_primary']};
            border: 1px solid {COLORS['border']};
            border-radius: {RADIUS_SM}px;
            padding: 4px 8px;
            font-size: {FONT_SIZE_MD}px;
        }}
    """


def scroll_style():
    return ""


APP_STYLESHEET = f"""
    QWidget {{
        background: {COLORS['bg_dark']};
        color: {COLORS['text_primary']};
        font-family: {FONT_FAMILY};
        font-size: {FONT_SIZE_MD}px;
    }}
"""
