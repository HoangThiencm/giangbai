"""Điểm khởi chạy ứng dụng Desktop XepTK_HT (giangbai/TKB)."""

from __future__ import annotations

import ctypes
import sys
from pathlib import Path

# Đảm bảo import nội bộ trong thư mục TKB luôn hoạt động dù chạy từ bất kỳ thư mục nào
APP_DIR = Path(__file__).resolve().parent
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

from core.storage import APP_ROOT, BUNDLE_DIR
from ui.main_window import MainWindow


def _resolve_app_icon() -> QIcon:
    for base in (BUNDLE_DIR, APP_ROOT):
        for rel in ("assets/app_icon.ico", "assets/app_icon.png"):
            p = base / rel
            if p.is_file():
                ico = QIcon(str(p))
                if not ico.isNull():
                    return ico
    return QIcon()


def main() -> int:
    # Đặt AppUserModelID riêng cho Windows Taskbar để hiển thị đúng icon XepTK_HT
    if sys.platform == "win32":
        try:
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("HoangThien.XepTK_HT.v1")
        except Exception:
            pass

    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )
    app = QApplication(sys.argv)
    app.setApplicationName("XepTK_HT")
    app.setApplicationDisplayName("XepTK_HT")

    icon = _resolve_app_icon()
    if not icon.isNull():
        app.setWindowIcon(icon)

    win = MainWindow()
    if not icon.isNull():
        win.setWindowIcon(icon)
    win.showMaximized()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
