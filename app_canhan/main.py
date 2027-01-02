"""Điểm khởi chạy App Cá Nhân — Trợ Lý Giáo Viên (PySide6 + ACLI)."""

from __future__ import annotations

import ctypes
import sys
from pathlib import Path

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont, QIcon
from PySide6.QtWidgets import QApplication

if not getattr(sys, "frozen", False):
    _src_dir = Path(__file__).resolve().parent
    if str(_src_dir) not in sys.path:
        sys.path.insert(0, str(_src_dir))

from core.config import APP_DIR, APP_NAME, APP_VERSION, load_settings  # noqa: E402
from ui.main_window import MainWindow  # noqa: E402
from ui.themes import get_theme_qss  # noqa: E402

APP_STYLE = """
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
QComboBox::drop-down {
    border: none;
    width: 24px;
}
QComboBox QAbstractItemView {
    background: #ffffff;
    color: #0f172a;
    border: 1px solid #cbd5e1;
    border-radius: 8px;
    padding: 4px;
    selection-background-color: #2563eb;
    selection-color: #ffffff;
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
QSplitter::handle {
    background: transparent;
    width: 8px;
}
QSplitter::handle:hover {
    background: #dbeafe;
    border-radius: 4px;
}
QScrollBar:vertical {
    background: transparent;
    width: 8px;
    margin: 2px;
}
QScrollBar::handle:vertical {
    background: #cbd5e1;
    border-radius: 4px;
    min-height: 28px;
}
QScrollBar::handle:vertical:hover { background: #94a3b8; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0px; }

QScrollBar:horizontal {
    background: transparent;
    height: 8px;
    margin: 2px;
}
QScrollBar::handle:horizontal {
    background: #cbd5e1;
    border-radius: 4px;
    min-width: 28px;
}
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
#topProgTitle {
    background: transparent;
    color: #ffffff;
    font-size: 13.5px;
    font-weight: 800;
}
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
#topProgBtn:hover {
    background: rgba(255, 255, 255, 0.30);
}
#topProgBtn:disabled {
    color: rgba(255, 255, 255, 0.45);
    border-color: rgba(255, 255, 255, 0.2);
}

/* ===== BOTTOM SESSION & GLOBAL AI CHAT DOCK ===== */
#logPanel {
    background: #f8fbff;
    border-top: 2px solid #2563eb;
}
#sessionHeader {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #0f172a, stop:1 #1e3a5f);
    border-bottom: 1px solid #334155;
}
#sessionBadgeIdle {
    background: #334155;
    color: #e2e8f0;
    border: 1px solid #475569;
    border-radius: 11px;
    padding: 3px 12px;
    font-size: 13px;
    font-weight: 700;
}
#sessionBadgeRun {
    background: #1d4ed8;
    color: #ffffff;
    border: 1px solid #60a5fa;
    border-radius: 11px;
    padding: 3px 12px;
    font-size: 13px;
    font-weight: 700;
}
#sessionBadgeActive {
    background: #047857;
    color: #ecfdf5;
    border: 1px solid #34d399;
    border-radius: 11px;
    padding: 3px 12px;
    font-size: 13px;
    font-weight: 700;
}
#sessionBadgeErr {
    background: #991b1b;
    color: #fef2f2;
    border: 1px solid #f87171;
    border-radius: 11px;
    padding: 3px 12px;
    font-size: 13px;
    font-weight: 700;
}
#logStatus {
    background: transparent;
    color: #cbd5e1;
    font-size: 13.5px;
    font-weight: 500;
}
#sessionMiniBtn {
    background: #1e293b;
    color: #f1f5f9;
    border: 1px solid #475569;
    border-radius: 7px;
    padding: 4px 10px;
    font-size: 12.5px;
    font-weight: 600;
}
#sessionMiniBtn:hover {
    background: #334155;
    border-color: #60a5fa;
}
#sessionMiniBtn:disabled {
    color: #64748b;
    border-color: #334155;
}
#chatToggleBtn {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #3b82f6, stop:1 #2563eb);
    color: #ffffff;
    border: 1px solid #60a5fa;
    border-radius: 7px;
    padding: 3px 11px;
    font-size: 11.5px;
    font-weight: 700;
}
#chatToggleBtn:hover {
    background: #1d4ed8;
}
#chatBody {
    background: #f1f6fd;
}
#chatHistory {
    background: #ffffff;
    border: 1.5px solid #bfdbfe;
    border-radius: 10px;
    padding: 6px;
}
#chatAttachBar {
    background: #e0f2fe;
    border: 1px solid #93c5fd;
    border-radius: 8px;
}
#chatAttachBtn {
    background: #ffffff;
    color: #1e3a8a;
    border: 1.5px solid #93c5fd;
    border-radius: 9px;
    padding: 4px 10px;
    font-size: 12px;
    font-weight: 700;
}
#chatAttachBtn:hover {
    background: #dbeafe;
    border-color: #2563eb;
}
#chatAttachChip {
    background: #ffffff;
    color: #1d4ed8;
    border: 1px solid #60a5fa;
    border-radius: 10px;
    padding: 2px 9px;
    font-size: 11.5px;
    font-weight: 600;
}
#chatAttachChip:hover {
    background: #fee2e2;
    color: #b91c1c;
    border-color: #f87171;
}
#chatInput {
    background: #ffffff;
    color: #0f172a;
    border: 1.5px solid #60a5fa;
    border-radius: 10px;
    padding: 6px 12px;
    font-size: 14.5px;
}
#chatInput:focus {
    border: 2px solid #2563eb;
    background: #ffffff;
}
#chatSendBtn {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #2563eb, stop:1 #1d4ed8);
    color: #ffffff;
    border: 1px solid #1e40af;
    border-radius: 10px;
    font-size: 14px;
    font-weight: 700;
    padding: 6px 16px;
}
#chatSendBtn:hover {
    background: #1e40af;
}
#chatSendBtn:disabled {
    background: #94a3b8;
    border-color: #94a3b8;
}
#logView {
    background: #0f172a;
    color: #e2e8f0;
    border: none;
    border-radius: 8px;
    font-family: "Cascadia Code", Consolas, monospace;
    font-size: 12px;
    padding: 8px;
}
QProgressBar {
    border: none;
    border-radius: 6px;
    background: #e2e8f0;
    text-align: center;
    height: 14px;
    font-size: 10.5px;
    font-weight: 600;
    color: #334155;
}
QProgressBar::chunk {
    background: #2563eb;
    border-radius: 6px;
}
"""


def _set_windows_app_id() -> None:
    """Bắt buộc gọi trước QApplication để Windows Taskbar hiển thị đúng Icon riêng của App."""
    if sys.platform != "win32":
        return
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("HoangThien.TroLyCaNhan.1.0")
    except (AttributeError, OSError):
        pass


def _load_app_icon() -> QIcon:
    ico = APP_DIR / "assets" / "app_icon.ico"
    png = APP_DIR / "assets" / "app_icon.png"
    if ico.is_file():
        return QIcon(str(ico))
    if png.is_file():
        return QIcon(str(png))
    return QIcon()


def main() -> int:
    _set_windows_app_id()
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(APP_VERSION)
    app.setOrganizationName("HoangThien")
    app.setStyle("Fusion")
    app.setFont(QFont("Segoe UI", 11))
    saved_theme = load_settings().get("ui_theme", "navy_default")
    app.setStyleSheet(get_theme_qss(saved_theme))

    icon = _load_app_icon()
    if not icon.isNull():
        app.setWindowIcon(icon)

    win = MainWindow()
    if not icon.isNull():
        win.setWindowIcon(icon)
    win.setWindowState(Qt.WindowState.WindowMaximized)
    win.showMaximized()
    QTimer.singleShot(0, win.showMaximized)
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
