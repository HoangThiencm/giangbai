"""Bộ 5 giao diện (Theme) cho Trợ lý Hoàng Thiên — chuyển đổi tức thì không cần khởi động lại."""

from __future__ import annotations

from core.config import APP_DIR

_CHECK_IMG = (APP_DIR / "assets" / "check_white.png").as_posix()
_ARROW_DOWN_IMG = (APP_DIR / "assets" / "arrow_down.png").as_posix()
_ARROW_DOWN_LIGHT_IMG = (APP_DIR / "assets" / "arrow_down_light.png").as_posix()

THEME_CHOICES: list[tuple[str, str]] = [
    ("navy_default", "Navy Studio (Mặc định)"),
    ("aurora_glass", "Aurora Glass (Kính mờ pha lê — như ảnh mẫu)"),
    ("emerald_academic", "Ngọc Bích Sư phạm (Xanh dịu mắt)"),
    ("warm_paper", "Giấy Kem Cổ điển (Đọc lâu đỡ mỏi mắt)"),
    ("midnight_pro", "Midnight Dark (Chế độ Tối hiện đại)"),
]

BASE_NAVY_STYLE = """
* {
    outline: none;
}
QWidget {
    color: #0f172a;
    font-family: "Segoe UI", "Inter", sans-serif;
    font-size: 15px;
    background: #f5f7fb;
}
QMainWindow {
    background: #f5f7fb;
}

/* ===== TOP HEADER (DARK NAVY STUDIO) ===== */
#topHeader {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #0b1222, stop:1 #162442);
    border-bottom: 1px solid #1e3358;
}
#brandLogo {
    background: transparent;
}
#brand {
    background: transparent;
    color: #ffffff;
    font-size: 18px;
    font-weight: 800;
    letter-spacing: 0.6px;
}
#brandBadge {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #f59e0b, stop:1 #d97706);
    color: #ffffff;
    border: none;
    border-radius: 9px;
    padding: 3px 10px;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 0.5px;
}
#headerLabel {
    background: transparent;
    color: #cbd5e1;
    font-size: 12.5px;
    font-weight: 600;
}
#headerCombo {
    background: #1e293b;
    color: #f8fafc;
    border: 1px solid #334155;
    border-radius: 8px;
    padding: 5px 10px;
    font-weight: 600;
}
#headerCombo:hover {
    border-color: #60a5fa;
    background: #25344d;
}
#headerCombo QAbstractItemView {
    background: #1e293b;
    color: #f8fafc;
    border: 1px solid #475569;
    border-radius: 8px;
    padding: 4px;
    selection-background-color: #2563eb;
    selection-color: #ffffff;
}
#statusPillOk {
    background: #065f46;
    color: #ecfdf5;
    border: 1px solid #10b981;
    border-radius: 12px;
    padding: 4px 12px;
    font-size: 12px;
    font-weight: 700;
}
#statusPillBad {
    background: #991b1b;
    color: #fef2f2;
    border: 1px solid #f87171;
    border-radius: 12px;
    padding: 4px 12px;
    font-size: 12px;
    font-weight: 700;
}
#statusPillWait {
    background: #92400e;
    color: #fffbeb;
    border: 1px solid #fbbf24;
    border-radius: 12px;
    padding: 4px 12px;
    font-size: 12px;
    font-weight: 700;
}

/* ===== HORIZONTAL 3D ELEVATED TAB RIBBON ===== */
#navRibbon {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #162442, stop:1 #0f172a);
    border-bottom: 2px solid #2563eb;
}
#ribbonTab {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #223254, stop:1 #1a2744);
    color: #dbeafe;
    border: 1px solid #334b78;
    border-bottom: 3px solid #0d1629;
    border-radius: 9px;
    padding: 8px 8px;
    font-size: 13.5px;
    font-weight: 600;
}
#ribbonTab:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #2d4370, stop:1 #22345a);
    color: #ffffff;
    border-color: #60a5fa;
}
#ribbonTab:checked {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #3b82f6, stop:0.55 #2563eb, stop:1 #1d4ed8);
    color: #ffffff;
    border: 1px solid #93c5fd;
    border-bottom: 3px solid #1e3a8a;
    font-weight: 700;
}

/* ===== CARDS & TYPOGRAPHY ===== */
#pageTitle {
    background: transparent;
    font-size: 22px;
    font-weight: 700;
    color: #0f172a;
}
#pageHint {
    background: transparent;
    color: #64748b;
    font-size: 14px;
    line-height: 1.4;
}
#card {
    background: #ffffff;
    border: 1px solid #e4e9f2;
    border-radius: 12px;
}
#subCard {
    background: #f8fafc;
    border: 1px solid #e6eaf2;
    border-radius: 9px;
}
#fieldLabel {
    background: transparent;
    color: #334155;
    font-weight: 600;
    font-size: 14px;
}
#mutedLabel {
    background: transparent;
    color: #64748b;
    font-size: 13px;
    font-weight: 500;
}

/* ===== INPUT CONTROLS ===== */
QLineEdit, QPlainTextEdit, QComboBox, QSpinBox {
    background: #ffffff;
    color: #0f172a;
    border: 1px solid #d5dce6;
    border-radius: 8px;
    padding: 6px 10px;
    selection-background-color: #2563eb;
    selection-color: #ffffff;
}
QLineEdit:hover, QPlainTextEdit:hover, QComboBox:hover, QSpinBox:hover {
    border-color: #94a3b8;
}
QLineEdit:focus, QPlainTextEdit:focus, QComboBox:focus, QSpinBox:focus {
    border: 1.5px solid #2563eb;
    background: #ffffff;
}
QComboBox {
    padding-right: 30px;
}
QComboBox::drop-down {
    subcontrol-origin: padding;
    subcontrol-position: top right;
    width: 28px;
    border: none;
    border-left: 1px solid #e2e8f0;
    border-top-right-radius: 8px;
    border-bottom-right-radius: 8px;
    background: transparent;
}
QComboBox::down-arrow {
    image: url("__ARROW_DOWN__");
    width: 12px;
    height: 12px;
}
QComboBox QAbstractItemView {
    background: #ffffff;
    color: #0f172a;
    border: 1.5px solid #cbd5e1;
    border-radius: 8px;
    padding: 4px;
    outline: none;
    selection-background-color: #2563eb;
    selection-color: #ffffff;
}
QMenu {
    background: #ffffff;
    color: #0f172a;
    border: 1.5px solid #cbd5e1;
    border-radius: 10px;
    padding: 6px;
}
QMenu::item {
    background: transparent;
    color: #0f172a;
    padding: 8px 16px;
    border-radius: 6px;
    font-size: 13.5px;
    font-weight: 500;
}
QMenu::item:selected {
    background: #eff6ff;
    color: #1d4ed8;
}
QMenu::separator {
    height: 1px;
    background: #e2e8f0;
    margin: 5px 10px;
}
QToolTip {
    background: #ffffff;
    color: #0f172a;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    padding: 5px 8px;
}

/* ===== BUTTONS (3D ELEVATED STYLE MATCHING RIBBON) ===== */
QPushButton {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #ffffff, stop:1 #f1f5f9);
    color: #0f172a;
    border: 1px solid #cbd5e1;
    border-bottom: 3px solid #94a3b8;
    border-radius: 8px;
    padding: 6px 13px;
    font-weight: 600;
    font-size: 13.5px;
}
QPushButton:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #ffffff, stop:1 #e2e8f0);
    border-color: #64748b;
}
QPushButton:pressed {
    background: #e2e8f0;
    border-bottom: 1px solid #94a3b8;
}
QPushButton:disabled {
    color: #94a3b8;
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-bottom: 2px solid #e2e8f0;
}
#primaryButton {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #3b82f6, stop:1 #2563eb);
    color: #ffffff;
    border: 1px solid #60a5fa;
    border-bottom: 3px solid #1e40af;
    font-weight: 700;
    padding: 6px 15px;
}
#primaryButton:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #2563eb, stop:1 #1d4ed8);
}
#successButton {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #10b981, stop:1 #059669);
    color: #ffffff;
    border: 1px solid #34d399;
    border-bottom: 3px solid #065f46;
    font-weight: 700;
    padding: 6px 15px;
}
#successButton:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #059669, stop:1 #047857);
}
#dangerButton {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #f43f5e, stop:1 #e11d48);
    color: #ffffff;
    border: 1px solid #fb7185;
    border-bottom: 3px solid #9f1239;
    font-weight: 700;
    padding: 6px 14px;
}
#dangerButton:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #e11d48, stop:1 #be123c);
}
#softButton {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #6366f1, stop:1 #4f46e5);
    color: #ffffff;
    border: 1px solid #818cf8;
    border-bottom: 3px solid #3730a3;
    font-weight: 700;
    padding: 6px 13px;
}
#softButton:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #4f46e5, stop:1 #4338ca);
}
#paneHeaderTex {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #1e293b, stop:1 #334155);
    color: #f8fafc;
    border-top-left-radius: 10px;
    border-top-right-radius: 10px;
    padding: 6px 12px;
    font-weight: 700;
    font-size: 12.5px;
    letter-spacing: 0.4px;
}
#paneHeaderPreview {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #1d4ed8, stop:1 #2563eb);
    color: #ffffff;
    border-top-left-radius: 10px;
    border-top-right-radius: 10px;
    padding: 6px 12px;
    font-weight: 700;
    font-size: 12.5px;
    letter-spacing: 0.4px;
}
#liveRunBanner {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #fffbeb, stop:1 #fef3c7);
    border: 1.5px solid #f59e0b;
    border-radius: 9px;
}
#liveRunText {
    background: transparent;
    color: #92400e;
    font-weight: 700;
    font-size: 12.5px;
}
QMenu {
    background: #ffffff;
    color: #0f172a;
    border: 1px solid #cbd5e1;
    border-radius: 8px;
    padding: 5px;
}
QMenu::item {
    padding: 7px 14px;
    border-radius: 6px;
    font-weight: 600;
}
QMenu::item:selected {
    background: #eff6ff;
    color: #1d4ed8;
}
#ghostButton {
    background: transparent;
    border: none;
    color: #475569;
    font-weight: 600;
    padding: 4px 9px;
}
#ghostButton:hover { background: #eef2f6; color: #0f172a; border-radius: 6px; }
#stopButton {
    background: #ef4444;
    color: #ffffff;
    border: none;
    font-weight: 600;
    padding: 5px 12px;
}
#stopButton:hover { background: #dc2626; }
#stopButton:disabled { background: #fee2e2; color: #fca5a5; }

/* ===== SPLITTER & SCROLLBARS ===== */
QSplitter::handle { background: transparent; width: 8px; }
QSplitter::handle:hover { background: #dbeafe; border-radius: 4px; }
QScrollBar:vertical { background: transparent; width: 8px; margin: 2px; }
QScrollBar::handle:vertical { background: #cbd5e1; border-radius: 4px; min-height: 28px; }
QScrollBar::handle:vertical:hover { background: #94a3b8; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0px; }
QScrollBar:horizontal { background: transparent; height: 8px; margin: 2px; }
QScrollBar::handle:horizontal { background: #cbd5e1; border-radius: 4px; min-width: 28px; }
QScrollBar::handle:horizontal:hover { background: #94a3b8; }
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal { width: 0px; }

/* ===== TOP PROMINENT LIVE PROGRESS BANNER ===== */
#topProgressBanner {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #1d4ed8, stop:0.5 #2563eb, stop:1 #0284c7);
    border-bottom: 2px solid #93c5fd;
}
#topProgressBanner[state="done"] {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #047857, stop:1 #059669);
    border-bottom: 2px solid #6ee7b7;
}
#topProgressBanner[state="error"] {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #b91c1c, stop:1 #dc2626);
    border-bottom: 2px solid #fca5a5;
}
#topProgTitle { background: transparent; color: #ffffff; font-size: 13.5px; font-weight: 800; }
#topProgBar {
    border: 1px solid rgba(255, 255, 255, 0.45);
    border-radius: 9px;
    background: rgba(15, 23, 42, 0.35);
    color: #ffffff;
    font-size: 11.5px;
    font-weight: 800;
    text-align: center;
    height: 20px;
}
#topProgBar::chunk {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #fde047, stop:1 #f59e0b);
    border-radius: 8px;
}
#topProgBtn {
    background: rgba(255, 255, 255, 0.18);
    color: #ffffff;
    border: 1px solid rgba(255, 255, 255, 0.45);
    border-radius: 7px;
    padding: 4px 11px;
    font-size: 12px;
    font-weight: 700;
}
#topProgBtn:hover { background: rgba(255, 255, 255, 0.30); }
#topProgBtn:disabled { color: rgba(255, 255, 255, 0.45); border-color: rgba(255, 255, 255, 0.2); }

/* ===== BOTTOM SESSION & GLOBAL AI CHAT DOCK ===== */
#logPanel { background: #f8fbff; border-top: 2px solid #2563eb; }
#sessionHeader {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #0f172a, stop:1 #1e3a5f);
    border-bottom: 1px solid #334155;
}
#sessionBadgeIdle { background: #334155; color: #e2e8f0; border: 1px solid #475569; border-radius: 11px; padding: 3px 12px; font-size: 13px; font-weight: 700; }
#sessionBadgeRun { background: #1d4ed8; color: #ffffff; border: 1px solid #60a5fa; border-radius: 11px; padding: 3px 12px; font-size: 13px; font-weight: 700; }
#sessionBadgeActive { background: #047857; color: #ecfdf5; border: 1px solid #34d399; border-radius: 11px; padding: 3px 12px; font-size: 13px; font-weight: 700; }
#sessionBadgeErr { background: #991b1b; color: #fef2f2; border: 1px solid #f87171; border-radius: 11px; padding: 3px 12px; font-size: 13px; font-weight: 700; }
#logStatus { background: transparent; color: #cbd5e1; font-size: 13.5px; font-weight: 500; }
#sessionMiniBtn { background: #1e293b; color: #f1f5f9; border: 1px solid #475569; border-radius: 7px; padding: 4px 10px; font-size: 12.5px; font-weight: 600; }
#sessionMiniBtn:hover { background: #334155; border-color: #60a5fa; }
#sessionMiniBtn:disabled { color: #64748b; border-color: #334155; }
#chatToggleBtn {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #3b82f6, stop:1 #2563eb);
    color: #ffffff;
    border: 1px solid #60a5fa;
    border-radius: 7px;
    padding: 3px 11px;
    font-size: 11.5px;
    font-weight: 700;
}
#chatToggleBtn:hover { background: #1d4ed8; }
#chatBody { background: #f1f6fd; }
#chatHistory { background: #ffffff; border: 1.5px solid #bfdbfe; border-radius: 10px; padding: 6px; }
#chatAttachBar { background: #e0f2fe; border: 1px solid #93c5fd; border-radius: 8px; }
#chatAttachBtn { background: #ffffff; color: #1e3a8a; border: 1.5px solid #93c5fd; border-radius: 9px; padding: 4px 10px; font-size: 12px; font-weight: 700; }
#chatAttachBtn:hover { background: #dbeafe; border-color: #2563eb; }
#chatAttachChip { background: #ffffff; color: #1d4ed8; border: 1px solid #60a5fa; border-radius: 10px; padding: 2px 9px; font-size: 11.5px; font-weight: 600; }
#chatAttachChip:hover { background: #fee2e2; color: #b91c1c; border-color: #f87171; }
#chatInput { background: #ffffff; color: #0f172a; border: 1.5px solid #60a5fa; border-radius: 10px; padding: 6px 12px; font-size: 14.5px; }
#chatInput:focus { border: 2px solid #2563eb; background: #ffffff; }
#chatSendBtn {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #2563eb, stop:1 #1d4ed8);
    color: #ffffff;
    border: 1px solid #1e40af;
    border-radius: 10px;
    font-size: 14px;
    font-weight: 700;
    padding: 6px 16px;
}
#chatSendBtn:hover { background: #1e40af; }
#chatSendBtn:disabled { background: #94a3b8; border-color: #94a3b8; }
#logView { background: #0f172a; color: #e2e8f0; border: none; border-radius: 8px; font-family: "Cascadia Code", Consolas, monospace; font-size: 12px; padding: 8px; }
QCheckBox {
    background: transparent;
    spacing: 8px;
}
QCheckBox::indicator {
    width: 18px;
    height: 18px;
    border-radius: 5px;
    border: 1.5px solid #94a3b8;
    background: #ffffff;
}
QCheckBox::indicator:hover {
    border-color: #2563eb;
}
QCheckBox::indicator:checked {
    background: #2563eb;
    border: 1.5px solid #1d4ed8;
    image: url("__CHECK_IMG__");
}
QProgressBar { border: none; border-radius: 6px; background: #e2e8f0; text-align: center; height: 14px; font-size: 10.5px; font-weight: 600; color: #334155; }
QProgressBar::chunk { background: #2563eb; border-radius: 6px; }
"""


_AURORA_GLASS_OVERRIDE = """
/* ===== THEME 2: AURORA GLASS (KÍNH MỜ PHA LÊ — PHONG CÁCH ẢNH MẪU) ===== */
QWidget {
    color: #1e1b4b;
    background: transparent;
}
QMainWindow, QDialog {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #f5efff, stop:0.45 #e8f7fb, stop:0.8 #f3e8ff, stop:1 #e0f2fe);
}
#topHeader {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 rgba(255,255,255,0.82), stop:0.5 rgba(238,242,255,0.86), stop:1 rgba(224,247,250,0.85));
    border-bottom: 1.5px solid rgba(167, 139, 250, 0.35);
}
#brand { color: #1e1b4b; }
#brandBadge {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #8b5cf6, stop:1 #06b6d4);
    border-radius: 10px;
}
#statusPillOk {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #14b8a6, stop:1 #06b6d4);
    color: #ffffff;
    border: 1.5px solid rgba(255,255,255,0.75);
    border-radius: 14px;
}
#statusPillWait {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #a855f7, stop:1 #6366f1);
    color: #ffffff;
    border: 1.5px solid rgba(255,255,255,0.75);
    border-radius: 14px;
}
#navRibbon {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 rgba(243,232,255,0.82), stop:0.5 rgba(232,247,251,0.85), stop:1 rgba(245,239,255,0.82));
    border-bottom: 1.5px solid rgba(139, 92, 246, 0.28);
}
#ribbonTab {
    background: rgba(255, 255, 255, 0.72);
    color: #312e81;
    border: 1.5px solid rgba(255, 255, 255, 0.92);
    border-bottom: 2.5px solid rgba(139, 92, 246, 0.25);
    border-radius: 14px;
}
#ribbonTab:hover {
    background: rgba(255, 255, 255, 0.94);
    color: #5b21b6;
    border-color: #a78bfa;
}
#ribbonTab:checked {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #8b5cf6, stop:0.55 #7c3aed, stop:1 #06b6d4);
    color: #ffffff;
    border: 1.5px solid #e9d5ff;
    border-bottom: 3px solid #5b21b6;
}
#pageTitle { color: #1e1b4b; }
#pageHint { color: #4c1d95; }
#card {
    background: rgba(255, 255, 255, 0.78);
    border: 1.5px solid rgba(255, 255, 255, 0.95);
    border-radius: 18px;
}
#subCard {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 rgba(255,255,255,0.88), stop:1 rgba(243,238,255,0.72));
    border: 1.5px solid rgba(196, 181, 253, 0.58);
    border-radius: 16px;
}
QCheckBox::indicator {
    width: 19px;
    height: 19px;
    border-radius: 6px;
    border: 1.5px solid #a78bfa;
    background: rgba(255, 255, 255, 0.92);
}
QCheckBox::indicator:checked {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #8b5cf6, stop:1 #06b6d4);
    border: 1.5px solid #7c3aed;
    image: url("__CHECK_IMG__");
}
QLineEdit, QPlainTextEdit, QComboBox, QSpinBox {
    background: rgba(255, 255, 255, 0.88);
    color: #1e1b4b;
    border: 1.5px solid rgba(167, 139, 250, 0.42);
    border-radius: 12px;
}
QLineEdit:focus, QPlainTextEdit:focus, QComboBox:focus, QSpinBox:focus {
    border: 2px solid #8b5cf6;
    background: #ffffff;
}
QMenu {
    background: #ffffff;
    color: #1e1b4b;
    border: 1.5px solid #c4b5fd;
    border-radius: 12px;
    padding: 6px;
}
QMenu::item {
    background: transparent;
    color: #1e1b4b;
    padding: 8px 16px;
    border-radius: 8px;
    font-size: 13.5px;
    font-weight: 600;
}
QMenu::item:selected {
    background: #ede9fe;
    color: #5b21b6;
}
QMenu::separator {
    height: 1px;
    background: #e9d5ff;
    margin: 5px 10px;
}
QComboBox::drop-down {
    border-left: 1px solid rgba(167, 139, 250, 0.35);
    background: rgba(243, 238, 255, 0.55);
    border-top-right-radius: 10px;
    border-bottom-right-radius: 10px;
}
QComboBox::down-arrow {
    image: url("__ARROW_DOWN__");
    width: 12px;
    height: 12px;
}
QComboBoxPrivateContainer {
    background: #ffffff;
    border: 1.5px solid #c4b5fd;
    border-radius: 10px;
}
QComboBox QAbstractItemView {
    background: #ffffff;
    color: #1e1b4b;
    border: 1px solid #c4b5fd;
    border-radius: 8px;
    padding: 4px;
    outline: none;
    selection-background-color: #7c3aed;
    selection-color: #ffffff;
}
QToolTip {
    background: #ffffff;
    color: #1e1b4b;
    border: 1.5px solid #c4b5fd;
    border-radius: 8px;
    padding: 6px 10px;
}
QPushButton {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 rgba(255,255,255,0.92), stop:1 rgba(238,242,255,0.88));
    color: #312e81;
    border: 1.5px solid rgba(196, 181, 253, 0.65);
    border-bottom: 3px solid rgba(139, 92, 246, 0.35);
    border-radius: 13px;
}
QPushButton:hover {
    background: #ffffff;
    border-color: #8b5cf6;
}
#primaryButton {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #8b5cf6, stop:0.6 #6366f1, stop:1 #22d3ee);
    color: #ffffff;
    border: 1.5px solid #e9d5ff;
    border-bottom: 3px solid #5b21b6;
    border-radius: 14px;
}
#primaryButton:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #7c3aed, stop:0.6 #4f46e5, stop:1 #06b6d4);
}
#topProgressBanner {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #7c3aed, stop:0.5 #6366f1, stop:1 #06b6d4);
    border-bottom: 2px solid #cffafe;
}
#logPanel {
    background: rgba(255, 255, 255, 0.72);
    border-top: 2px solid #8b5cf6;
}
#sessionHeader {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #4c1d95, stop:0.55 #5b21b6, stop:1 #0e7490);
    border-bottom: 1px solid rgba(255,255,255,0.25);
}
#chatToggleBtn, #chatSendBtn {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #8b5cf6, stop:1 #06b6d4);
    border: 1px solid #ddd6fe;
    border-radius: 12px;
}
#chatBody { background: rgba(245, 239, 255, 0.65); }
#chatHistory { background: rgba(255, 255, 255, 0.88); border: 1.5px solid #c4b5fd; border-radius: 14px; }
#chatInput { background: rgba(255, 255, 255, 0.94); border: 1.5px solid #a78bfa; border-radius: 14px; }
#chatInput:focus { border: 2px solid #7c3aed; }
"""


_EMERALD_ACADEMIC_OVERRIDE = """
/* ===== THEME 3: NGỌC BÍCH SƯ PHẠM (XANH DỊU MẮT) ===== */
QWidget { background: #f2fbf8; color: #0f2922; }
QMainWindow, QDialog { background: #f2fbf8; }
#topHeader {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #064e3b, stop:1 #0f766e);
    border-bottom: 1px solid #115e59;
}
#navRibbon {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #0f766e, stop:1 #064e3b);
    border-bottom: 2px solid #14b8a6;
}
#ribbonTab {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #115e59, stop:1 #0d4a44);
    color: #ccfbf1;
    border: 1px solid #14b8a6;
    border-bottom: 3px solid #042f2e;
}
#ribbonTab:checked {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #10b981, stop:1 #0d9488);
    color: #ffffff;
    border: 1px solid #99f6e4;
    border-bottom: 3px solid #065f46;
}
#card { background: #ffffff; border: 1px solid #cceee3; border-radius: 12px; }
#primaryButton, #chatToggleBtn, #chatSendBtn {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #10b981, stop:1 #059669);
    border: 1px solid #34d399;
    border-bottom: 3px solid #065f46;
}
#primaryButton:hover, #chatSendBtn:hover { background: #047857; }
#topProgressBanner {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #047857, stop:1 #0d9488);
    border-bottom: 2px solid #99f6e4;
}
#logPanel { background: #f0fdf9; border-top: 2px solid #0d9488; }
#sessionHeader { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #064e3b, stop:1 #0f766e); }
#chatBody { background: #ecfdf5; }
#chatHistory { border: 1.5px solid #99f6e4; }
#chatInput { border: 1.5px solid #2dd4bf; }
#chatInput:focus { border: 2px solid #0d9488; }
"""


_WARM_PAPER_OVERRIDE = """
/* ===== THEME 4: GIẤY KEM CỔ ĐIỂN (ĐỌC LÂU ĐỠ MỎI MẮT) ===== */
QWidget { background: #faf6ef; color: #292018; }
QMainWindow, QDialog { background: #faf6ef; }
#topHeader {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #3b2820, stop:1 #5c3d2e);
    border-bottom: 1px solid #78523d;
}
#navRibbon {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #4e3428, stop:1 #36231b);
    border-bottom: 2px solid #d97706;
}
#ribbonTab {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #634334, stop:1 #4a3126);
    color: #fef3c7;
    border: 1px solid #8c624c;
    border-bottom: 3px solid #291a14;
}
#ribbonTab:checked {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #f59e0b, stop:1 #d97706);
    color: #ffffff;
    border: 1px solid #fde68a;
    border-bottom: 3px solid #92400e;
}
#card { background: #fffdf9; border: 1px solid #e7dccb; border-radius: 12px; }
QLineEdit, QPlainTextEdit, QComboBox, QSpinBox { background: #fffdf9; border: 1px solid #d6c7b2; color: #292018; }
QLineEdit:focus, QPlainTextEdit:focus, QComboBox:focus { border: 1.5px solid #d97706; }
#primaryButton, #chatToggleBtn, #chatSendBtn {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #f59e0b, stop:1 #d97706);
    border: 1px solid #fcd34d;
    border-bottom: 3px solid #92400e;
}
#primaryButton:hover, #chatSendBtn:hover { background: #b45309; }
#topProgressBanner {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #b45309, stop:1 #d97706);
    border-bottom: 2px solid #fde68a;
}
#logPanel { background: #fdf8f0; border-top: 2px solid #d97706; }
#sessionHeader { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #3b2820, stop:1 #5c3d2e); }
#chatBody { background: #f8f1e5; }
#chatHistory { background: #fffdf9; border: 1.5px solid #e5d2b5; }
#chatInput { background: #fffdf9; border: 1.5px solid #d97706; }
"""


_MIDNIGHT_PRO_OVERRIDE = """
/* ===== THEME 5: MIDNIGHT DARK (CHẾ ĐỘ TỐI HIỆN ĐẠI) ===== */
QWidget { background: #0b1120; color: #e2e8f0; }
QMainWindow, QDialog { background: #0b1120; }
#topHeader {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #020617, stop:1 #0f172a);
    border-bottom: 1px solid #1e293b;
}
#navRibbon {
    background: #0f172a;
    border-bottom: 2px solid #38bdf8;
}
#ribbonTab {
    background: #1e293b;
    color: #cbd5e1;
    border: 1px solid #334155;
    border-bottom: 3px solid #020617;
}
#ribbonTab:hover { background: #334155; color: #ffffff; border-color: #38bdf8; }
#ribbonTab:checked {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #0284c7, stop:1 #6366f1);
    color: #ffffff;
    border: 1px solid #7dd3fc;
    border-bottom: 3px solid #0369a1;
}
#pageTitle { color: #f8fafc; }
#pageHint, #mutedLabel { color: #94a3b8; }
#fieldLabel { color: #e2e8f0; }
#card { background: #111827; border: 1px solid #1f2937; border-radius: 12px; }
#subCard { background: #1e293b; border: 1px solid #334155; border-radius: 9px; }
QLineEdit, QPlainTextEdit, QComboBox, QSpinBox {
    background: #1e293b;
    color: #f8fafc;
    border: 1px solid #334155;
}
QLineEdit:focus, QPlainTextEdit:focus, QComboBox:focus {
    border: 1.5px solid #38bdf8;
    background: #1e293b;
}
QComboBox::drop-down {
    border-left: 1px solid #334155;
    background: #0f172a;
}
QComboBox::down-arrow {
    image: url("__ARROW_DOWN_LIGHT__");
    width: 12px;
    height: 12px;
}
QComboBox QAbstractItemView, QMenu {
    background: #1e293b;
    color: #f8fafc;
    border: 1px solid #475569;
}
QMenu::item {
    background: transparent;
    color: #f8fafc;
    padding: 8px 16px;
    border-radius: 6px;
}
QMenu::item:selected {
    background: #334155;
    color: #38bdf8;
}
QMenu::separator {
    height: 1px;
    background: #334155;
    margin: 5px 10px;
}
QToolTip {
    background: #1e293b;
    color: #f8fafc;
    border: 1px solid #475569;
}
QPushButton {
    background: #1e293b;
    color: #f1f5f9;
    border: 1px solid #334155;
    border-bottom: 3px solid #0f172a;
}
QPushButton:hover { background: #334155; border-color: #38bdf8; }
#primaryButton, #chatToggleBtn, #chatSendBtn {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #0284c7, stop:1 #6366f1);
    color: #ffffff;
    border: 1px solid #7dd3fc;
    border-bottom: 3px solid #1e3a8a;
}
#logPanel { background: #0f172a; border-top: 2px solid #38bdf8; }
#sessionHeader { background: #020617; border-bottom: 1px solid #1e293b; }
#chatBody { background: #0f172a; }
#chatHistory { background: #111827; color: #f1f5f9; border: 1.5px solid #334155; }
#chatInput { background: #1e293b; color: #f8fafc; border: 1.5px solid #38bdf8; }
#chatAttachBar { background: #1e293b; border: 1px solid #334155; }
#chatAttachBtn, #chatAttachChip { background: #1e293b; color: #7dd3fc; border: 1px solid #38bdf8; }
"""


_OVERRIDES: dict[str, str] = {
    "navy_default": "",
    "aurora_glass": _AURORA_GLASS_OVERRIDE,
    "emerald_academic": _EMERALD_ACADEMIC_OVERRIDE,
    "warm_paper": _WARM_PAPER_OVERRIDE,
    "midnight_pro": _MIDNIGHT_PRO_OVERRIDE,
}


def get_theme_qss(theme_id: str) -> str:
    extra = _OVERRIDES.get((theme_id or "navy_default").strip(), "")
    qss = BASE_NAVY_STYLE + "\n" + extra
    return (
        qss.replace("__CHECK_IMG__", _CHECK_IMG)
        .replace("__ARROW_DOWN__", _ARROW_DOWN_IMG)
        .replace("__ARROW_DOWN_LIGHT__", _ARROW_DOWN_LIGHT_IMG)
    )
