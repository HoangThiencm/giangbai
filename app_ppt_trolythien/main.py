# -*- coding: utf-8 -*-
"""Điểm khởi chạy Ứng dụng Tạo bài giảng bằng AI."""

from __future__ import annotations

import ctypes
import sys
from pathlib import Path

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

APP_DIR = Path(__file__).resolve().parent
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

from core.agy_cli import app_dir  # noqa: E402
from ui.main_window import MainWindow  # noqa: E402

APP_STYLE = """
QWidget {
    color: #0f172a;
    font-family: "Segoe UI";
    font-size: 13px;
    background: #f1f5f9;
}
#statusHeader {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #0f172a, stop:1 #1e3a8a);
    border-radius: 12px;
}
#headerBtn {
    background: rgba(255, 255, 255, 0.14);
    color: #f8fafc;
    border: 1px solid rgba(255, 255, 255, 0.25);
    border-radius: 7px;
    padding: 6px 12px;
    font-weight: 600;
}
#headerBtn:hover {
    background: rgba(255, 255, 255, 0.25);
}
#coffeeButton {
    background: #f59e0b;
    color: #1e293b;
    border: none;
    border-radius: 7px;
    padding: 6px 13px;
    font-weight: 700;
}
#coffeeButton:hover {
    background: #fbbf24;
}
#badgeOk {
    background: #dcfce7;
    color: #166534;
    font-weight: 700;
    padding: 5px 10px;
    border-radius: 6px;
}
#badgeWarn {
    background: #fef3c7;
    color: #92400e;
    font-weight: 700;
    padding: 5px 10px;
    border-radius: 6px;
}
#badgeBad {
    background: #fee2e2;
    color: #991b1b;
    font-weight: 700;
    padding: 5px 10px;
    border-radius: 6px;
}
QScrollArea {
    border: none;
    background: transparent;
}
#leftPane {
    background: transparent;
}
QGroupBox {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    margin-top: 12px;
    padding: 16px 12px 12px 12px;
    font-weight: 700;
    color: #1e3a8a;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 14px;
    padding: 0 8px;
    background: #ffffff;
    border-radius: 4px;
}
QLineEdit, QPlainTextEdit, QComboBox, QListWidget {
    background: #f8fafc;
    border: 1px solid #cbd5e1;
    border-radius: 8px;
    padding: 6px 10px;
}
QLineEdit:focus, QPlainTextEdit:focus, QComboBox:focus {
    border-color: #2563eb;
    background: #ffffff;
}
#rightCard {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
}
#chatView {
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 10px;
    padding: 8px;
}
QProgressBar {
    border: none;
    background: #e2e8f0;
    border-radius: 5px;
    height: 10px;
    text-align: center;
    font-size: 10px;
}
QProgressBar::chunk {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #2563eb, stop:1 #0ea5e9);
    border-radius: 5px;
}
#resultBar {
    background: #dcfce7;
    border: 1px solid #22c55e;
    border-radius: 10px;
}
#lockBanner {
    background: #fef2f2;
    border: 1px solid #ef4444;
    border-radius: 10px;
}
QPushButton {
    background: #ffffff;
    border: 1px solid #cbd5e1;
    border-radius: 8px;
    padding: 7px 12px;
    font-weight: 600;
}
QPushButton:hover { background: #eff6ff; border-color: #3b82f6; }
#primaryButton {
    background-color: #1d4ed8;
    color: #ffffff;
    border: none;
    border-radius: 8px;
    font-size: 13px;
    font-weight: 700;
}
#primaryButton:hover { background-color: #1e40af; }
#primaryButton:disabled {
    background-color: #cbd5e1;
    color: #475569;
}
#goldButton {
    background: #d97706;
    color: #ffffff;
    border: none;
}
#goldButton:hover { background: #b45309; }
#successButton {
    background: #15803d;
    color: #ffffff;
    border: none;
}
#successButton:hover { background: #166534; }
"""


def main() -> int:
    if sys.platform == "win32":
        try:
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("HoangThien.TaoBaiGiangAI.1.0")
        except Exception:
            pass
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet(APP_STYLE)
    icon_file = app_dir() / "assets" / "app_icon.ico"
    app_icon = QIcon(str(icon_file)) if icon_file.is_file() else QIcon()
    if not app_icon.isNull():
        app.setWindowIcon(app_icon)
    win = MainWindow()
    if not app_icon.isNull():
        win.setWindowIcon(app_icon)
    win.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
