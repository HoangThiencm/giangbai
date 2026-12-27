"""Điểm khởi chạy ứng dụng Desktop Xếp Thời khóa biểu Nhà trường (giangbai/TKB)."""

from __future__ import annotations

import sys
from pathlib import Path

# Đảm bảo import nội bộ trong thư mục TKB luôn hoạt động dù chạy từ bất kỳ thư mục nào
APP_DIR = Path(__file__).resolve().parent
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication

from ui.main_window import MainWindow


def main() -> int:
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )
    app = QApplication(sys.argv)
    app.setApplicationName("XepThoiKhoaBieuPro")

    win = MainWindow()
    win.showMaximized()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
