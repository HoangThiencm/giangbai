"""Bộ 5 mẫu giao diện (Theme) chuẩn đồng bộ với Trợ lý Hoàng Thiên (app_canhan) — chuyển đổi tức thì."""

from __future__ import annotations

THEME_CHOICES: list[tuple[str, str]] = [
    ("navy_default", "Navy Studio (Mặc định)"),
    ("aurora_glass", "Aurora Glass (Kính mờ pha lê)"),
    ("emerald_academic", "Ngọc Bích Sư phạm (Xanh dịu mắt)"),
    ("warm_paper", "Giấy Kem Cổ điển (Đọc lâu đỡ mỏi mắt)"),
    ("midnight_pro", "Midnight Dark (Chế độ Tối hiện đại)"),
]

_PALETTES: dict[str, dict[str, str]] = {
    "navy_default": {
        "bg": "#F4F7FB",
        "surface": "#FFFFFF",
        "surface_alt": "#F8FAFC",
        "border": "#E2E8F0",
        "border_strong": "#CBD5E1",
        "text": "#0F172A",
        "muted": "#64748B",
        "primary": "#2563EB",
        "primary_hover": "#1D4ED8",
        "primary_soft": "#EFF6FF",
        "primary_border": "#BFDBFE",
        "accent": "#0F766E",
        "accent_hover": "#0D5C56",
        "nav_bg": "#0F172A",
        "nav_border": "#1E293B",
        "nav_text": "#CBD5E1",
        "nav_hover": "#1E293B",
        "nav_active_bg": "#1E3A8A",
        "nav_active_text": "#FFFFFF",
        "nav_active_bar": "#60A5FA",
        "nav_pill_bg": "#1E293B",
        "nav_pill_text": "#93C5FD",
        "hero_bg": "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #EFF6FF, stop:1 #F0FDFA)",
        "danger_bg": "#FFF1F2",
        "danger_text": "#BE123C",
        "danger_border": "#FECDD3",
        "sel_bg": "#DBEAFE",
        "sel_text": "#0F172A",
        "hdr_bg": "#F1F5F9",
    },
    "aurora_glass": {
        "bg": "#EEF2FF",
        "surface": "#FFFFFF",
        "surface_alt": "#F5F3FF",
        "border": "#DDD6FE",
        "border_strong": "#C4B5FD",
        "text": "#1E1B4B",
        "muted": "#5B557E",
        "primary": "#6366F1",
        "primary_hover": "#4F46E5",
        "primary_soft": "#EEF2FF",
        "primary_border": "#C7D2FE",
        "accent": "#0EA5E9",
        "accent_hover": "#0284C7",
        "nav_bg": "#1E1B4B",
        "nav_border": "#312E81",
        "nav_text": "#C7D2FE",
        "nav_hover": "#312E81",
        "nav_active_bg": "#4338CA",
        "nav_active_text": "#FFFFFF",
        "nav_active_bar": "#A5B4FC",
        "nav_pill_bg": "#312E81",
        "nav_pill_text": "#E0E7FF",
        "hero_bg": "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #E0E7FF, stop:1 #E0F2FE)",
        "danger_bg": "#FFF1F2",
        "danger_text": "#BE123C",
        "danger_border": "#FECDD3",
        "sel_bg": "#E0E7FF",
        "sel_text": "#1E1B4B",
        "hdr_bg": "#EDE9FE",
    },
    "emerald_academic": {
        "bg": "#F2FBF8",
        "surface": "#FFFFFF",
        "surface_alt": "#F0FDF9",
        "border": "#CCFBF1",
        "border_strong": "#99F6E4",
        "text": "#0F2924",
        "muted": "#4B6B65",
        "primary": "#0F766E",
        "primary_hover": "#115E59",
        "primary_soft": "#F0FDFA",
        "primary_border": "#99F6E4",
        "accent": "#0284C7",
        "accent_hover": "#0369A1",
        "nav_bg": "#063730",
        "nav_border": "#0B4F45",
        "nav_text": "#CCFBF1",
        "nav_hover": "#0D4F46",
        "nav_active_bg": "#0F766E",
        "nav_active_text": "#FFFFFF",
        "nav_active_bar": "#5EEAD4",
        "nav_pill_bg": "#0B4F45",
        "nav_pill_text": "#99F6E4",
        "hero_bg": "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #CCFBF1, stop:1 #ECFEFF)",
        "danger_bg": "#FFF1F2",
        "danger_text": "#BE123C",
        "danger_border": "#FECDD3",
        "sel_bg": "#CCFBF1",
        "sel_text": "#0F2924",
        "hdr_bg": "#E6F7F4",
    },
    "warm_paper": {
        "bg": "#FAF6EE",
        "surface": "#FFFDF9",
        "surface_alt": "#F5EFE4",
        "border": "#E7DCC8",
        "border_strong": "#D6C5A9",
        "text": "#292524",
        "muted": "#6B5E52",
        "primary": "#B45309",
        "primary_hover": "#92400E",
        "primary_soft": "#FEF3C7",
        "primary_border": "#FDE68A",
        "accent": "#0F766E",
        "accent_hover": "#115E59",
        "nav_bg": "#292524",
        "nav_border": "#44403C",
        "nav_text": "#E7E5E4",
        "nav_hover": "#3F3A36",
        "nav_active_bg": "#92400E",
        "nav_active_text": "#FFFBEB",
        "nav_active_bar": "#FBBF24",
        "nav_pill_bg": "#3F3A36",
        "nav_pill_text": "#FDE68A",
        "hero_bg": "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #FEF3C7, stop:1 #FAF6EE)",
        "danger_bg": "#FEF2F2",
        "danger_text": "#B91C1C",
        "danger_border": "#FECACA",
        "sel_bg": "#FDE68A",
        "sel_text": "#292524",
        "hdr_bg": "#F3EBDC",
    },
    "midnight_pro": {
        "bg": "#0F172A",
        "surface": "#1E293B",
        "surface_alt": "#162033",
        "border": "#334155",
        "border_strong": "#475569",
        "text": "#F1F5F9",
        "muted": "#94A3B8",
        "primary": "#14B8A6",
        "primary_hover": "#0D9488",
        "primary_soft": "#134E4A",
        "primary_border": "#0F766E",
        "accent": "#3B82F6",
        "accent_hover": "#2563EB",
        "nav_bg": "#020617",
        "nav_border": "#1E293B",
        "nav_text": "#94A3B8",
        "nav_hover": "#1E293B",
        "nav_active_bg": "#134E4A",
        "nav_active_text": "#5EEAD4",
        "nav_active_bar": "#14B8A6",
        "nav_pill_bg": "#0F172A",
        "nav_pill_text": "#5EEAD4",
        "hero_bg": "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #1E293B, stop:1 #134E4A)",
        "danger_bg": "#4C1D24",
        "danger_text": "#FDA4AF",
        "danger_border": "#881337",
        "sel_bg": "#134E4A",
        "sel_text": "#F8FAFC",
        "hdr_bg": "#0F172A",
    },
}


def normalize_theme_name(name: str) -> str:
    n = (name or "").strip().lower()
    if n in _PALETTES:
        return n
    if n == "dark":
        return "midnight_pro"
    if n == "light":
        return "navy_default"
    return "navy_default"


def get_stylesheet(theme_name: str = "navy_default") -> str:
    key = normalize_theme_name(theme_name)
    p = _PALETTES[key]
    return f"""
* {{ outline: none; }}
QWidget {{
    font-family: "Segoe UI", "Inter", sans-serif;
    font-size: 13px;
    color: {p['text']};
    background: {p['bg']};
}}
QMainWindow {{ background: {p['bg']}; }}

/* ===== LEFT NAVIGATION SIDEBAR (NAVI) ===== */
#navRail {{
    background: {p['nav_bg']};
    border-right: 1px solid {p['nav_border']};
}}
#navRail QLabel {{ background: transparent; }}
#navBrand {{
    font-size: 16px;
    font-weight: 800;
    color: #F8FAFC;
    letter-spacing: 0.3px;
}}
#navBatchPill {{
    font-size: 11.5px;
    color: {p['nav_pill_text']};
    background: {p['nav_pill_bg']};
    border: 1px solid {p['nav_border']};
    border-radius: 8px;
    padding: 6px 9px;
}}
QLabel.navSection {{
    font-size: 10.5px;
    font-weight: 800;
    color: #64748B;
    letter-spacing: 0.8px;
    padding-left: 8px;
}}
QPushButton.navItem {{
    background: transparent;
    color: {p['nav_text']};
    border: none;
    border-left: 3px solid transparent;
    border-radius: 8px;
    padding: 9px 12px;
    text-align: left;
    font-size: 13px;
    font-weight: 600;
}}
QPushButton.navItem:hover {{
    background: {p['nav_hover']};
    color: #FFFFFF;
}}
QPushButton.navItem[active="true"] {{
    background: {p['nav_active_bg']};
    color: {p['nav_active_text']};
    border-left: 3px solid {p['nav_active_bar']};
    font-weight: 700;
}}
QPushButton.navAction {{
    background: {p['nav_pill_bg']};
    color: {p['nav_text']};
    border: 1px solid {p['nav_border']};
    border-radius: 8px;
    padding: 7px 10px;
    text-align: left;
    font-size: 12.5px;
    font-weight: 600;
}}
QPushButton.navAction:hover {{
    background: {p['nav_hover']};
    color: #FFFFFF;
}}

/* ===== CONTENT HEADER ===== */
#contentHeader {{
    background: {p['surface']};
    border-bottom: 1px solid {p['border']};
}}
#contentHeader QLabel {{ background: transparent; }}
#brandTitle {{ font-size: 15.5px; font-weight: 800; color: {p['text']}; }}
#brandSub {{ font-size: 12px; color: {p['muted']}; font-weight: 600; }}

/* ===== FLASH CARDS & GROUPBOXES ===== */
QFrame.heroCard {{
    background: {p['hero_bg']};
    border: 1px solid {p['primary_border']};
    border-radius: 16px;
}}
QFrame.flashCard {{
    background: {p['surface']};
    border: 1px solid {p['border']};
    border-radius: 16px;
}}
QFrame.flashCard:hover {{
    background: {p['surface_alt']};
    border: 1.5px solid {p['primary']};
}}
QLabel.cardIcon {{ font-size: 26px; background: transparent; }}
QLabel.cardTitle {{ font-size: 14.5px; font-weight: 800; color: {p['text']}; background: transparent; }}
QLabel.cardDesc {{ font-size: 12.5px; color: {p['muted']}; background: transparent; }}
QLabel.cardBadge {{
    font-size: 11.5px;
    font-weight: 700;
    color: {p['primary']};
    background: {p['primary_soft']};
    border: 1px solid {p['primary_border']};
    border-radius: 8px;
    padding: 3px 9px;
}}

QFrame.card, QGroupBox {{
    background: {p['surface']};
    border: 1px solid {p['border']};
    border-radius: 12px;
}}
QGroupBox {{
    margin-top: 10px;
    padding-top: 14px;
    font-weight: 700;
    color: {p['primary']};
}}
QGroupBox::title {{
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 6px;
    background: {p['surface']};
}}
QLabel.sectionTitle {{ font-size: 15px; font-weight: 800; color: {p['text']}; background: transparent; }}
QLabel.muted {{ color: {p['muted']}; font-size: 12px; background: transparent; }}
QLabel.kpiVal {{ font-size: 20px; font-weight: 800; color: {p['primary']}; background: transparent; }}
QLabel.kpiLbl {{ font-size: 11px; font-weight: 700; color: {p['muted']}; background: transparent; }}

/* ===== BUTTONS ===== */
QPushButton {{
    background: {p['surface']};
    border: 1px solid {p['border_strong']};
    border-radius: 8px;
    padding: 6px 12px;
    font-weight: 600;
    color: {p['text']};
}}
QPushButton:hover {{ background: {p['surface_alt']}; border-color: {p['primary']}; }}
QPushButton:disabled {{ color: {p['muted']}; opacity: 0.6; }}

QPushButton.primary {{
    background: {p['primary']};
    color: #FFFFFF;
    border: 1px solid {p['primary_hover']};
    font-weight: 700;
}}
QPushButton.primary:hover {{ background: {p['primary_hover']}; }}

QPushButton.accent {{
    background: {p['accent']};
    color: #FFFFFF;
    border: 1px solid {p['accent_hover']};
    font-weight: 700;
}}
QPushButton.accent:hover {{ background: {p['accent_hover']}; }}

QPushButton.danger {{
    background: {p['danger_bg']};
    color: {p['danger_text']};
    border: 1px solid {p['danger_border']};
}}
QPushButton.danger:hover {{ opacity: 0.9; }}

/* ===== INPUTS & TABLES ===== */
QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox, QTextEdit, QPlainTextEdit {{
    background: {p['surface']};
    border: 1px solid {p['border_strong']};
    border-radius: 7px;
    padding: 5px 8px;
    color: {p['text']};
}}
QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QTextEdit:focus {{
    border: 1.5px solid {p['primary']};
}}

QTableWidget, QTableView {{
    background: {p['surface']};
    alternate-background-color: {p['surface_alt']};
    gridline-color: {p['border']};
    border: 1px solid {p['border_strong']};
    border-radius: 8px;
    selection-background-color: {p['sel_bg']};
    selection-color: {p['sel_text']};
}}
QHeaderView::section {{
    background: {p['hdr_bg']};
    color: {p['text']};
    font-weight: 700;
    padding: 6px 8px;
    border: none;
    border-right: 1px solid {p['border']};
    border-bottom: 1px solid {p['border_strong']};
}}

QTabWidget::pane {{
    border: 1px solid {p['border']};
    border-radius: 10px;
    background: {p['surface']};
    top: -1px;
}}
QTabBar::tab {{
    background: {p['hdr_bg']};
    color: {p['muted']};
    padding: 7px 14px;
    margin-right: 4px;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    font-weight: 700;
}}
QTabBar::tab:selected {{
    background: {p['surface']};
    color: {p['primary']};
    border: 1px solid {p['border']};
    border-bottom: 2px solid {p['primary']};
}}

QProgressBar {{
    border: 1px solid {p['border_strong']};
    border-radius: 7px;
    background: {p['hdr_bg']};
    text-align: center;
    font-weight: 700;
    color: {p['text']};
}}
QProgressBar::chunk {{ background: {p['primary']}; border-radius: 6px; }}
QScrollArea {{ border: none; background: transparent; }}
"""
