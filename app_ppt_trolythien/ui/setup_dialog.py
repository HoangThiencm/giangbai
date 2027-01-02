# -*- coding: utf-8 -*-
"""Hộp thoại tự động kiểm tra, tải/cài đặt Antigravity CLI và kiểm tra đăng nhập."""

from __future__ import annotations

from PySide6.QtCore import QThread, Signal
from PySide6.QtWidgets import (
    QDialog,
    QHBoxLayout,
    QLabel,
    QPlainTextEdit,
    QProgressBar,
    QPushButton,
    QVBoxLayout,
)

from core.agy_cli import (
    check_agy_installed,
    check_agy_login,
    install_agy_auto,
    open_agy_login,
)


class InstallAgyThread(QThread):
    line_out = Signal(str)
    finished_install = Signal(bool, str)

    def run(self) -> None:
        ok, msg = install_agy_auto(on_line=lambda ln: self.line_out.emit(ln))
        self.finished_install.emit(ok, msg)


class CheckLoginThread(QThread):
    done = Signal(bool, bool, str, object)  # installed, logged_in, detail, models

    def run(self) -> None:
        installed, info = check_agy_installed()
        if not installed:
            self.done.emit(False, False, info, [])
            return
        logged_in, detail, models = check_agy_login()
        self.done.emit(True, logged_in, detail, models)


class SetupDialog(QDialog):
    setup_completed = Signal(bool, bool, str, object)  # installed, logged_in, detail, models

    def __init__(self, parent=None, auto_install: bool = True) -> None:
        super().__init__(parent)
        self.setWindowTitle("Kiểm tra & Cài đặt Antigravity CLI")
        self.setMinimumSize(620, 420)
        self._install_thread: InstallAgyThread | None = None
        self._check_thread: CheckLoginThread | None = None

        root = QVBoxLayout(self)
        root.setSpacing(10)

        self.lbl_title = QLabel("Đang kiểm tra Antigravity CLI (agy.exe) và trạng thái đăng nhập...")
        self.lbl_title.setStyleSheet("font-size: 15px; font-weight: 700; color: #0f172a;")
        self.lbl_title.setWordWrap(True)
        root.addWidget(self.lbl_title)

        self.progress = QProgressBar()
        self.progress.setRange(0, 0)
        root.addWidget(self.progress)

        self.log_box = QPlainTextEdit()
        self.log_box.setReadOnly(True)
        self.log_box.setPlaceholderText("Nhật ký kiểm tra / cài đặt...")
        root.addWidget(self.log_box, 1)

        btn_row = QHBoxLayout()
        self.btn_install = QPushButton("Tự động tải & cài Antigravity CLI")
        self.btn_install.setObjectName("primaryButton")
        self.btn_install.clicked.connect(self.start_install)

        self.btn_login = QPushButton("Mở đăng nhập Google (agy)")
        self.btn_login.setObjectName("primaryButton")
        self.btn_login.clicked.connect(self._do_login)

        self.btn_recheck = QPushButton("Kiểm tra lại")
        self.btn_recheck.clicked.connect(self.start_check)

        self.btn_close = QPushButton("Đóng")
        self.btn_close.clicked.connect(self.reject)

        btn_row.addWidget(self.btn_install)
        btn_row.addWidget(self.btn_login)
        btn_row.addWidget(self.btn_recheck)
        btn_row.addStretch(1)
        btn_row.addWidget(self.btn_close)
        root.addLayout(btn_row)

        self._auto_install = auto_install
        self.start_check()

    def _log(self, text: str) -> None:
        self.log_box.appendPlainText(text)

    def start_check(self) -> None:
        self.btn_install.setEnabled(False)
        self.btn_login.setEnabled(False)
        self.btn_recheck.setEnabled(False)
        self.progress.setRange(0, 0)
        self.lbl_title.setText("Đang kiểm tra Antigravity CLI và tài khoản đăng nhập...")
        self._check_thread = CheckLoginThread(self)
        self._check_thread.done.connect(self._on_check_done)
        self._check_thread.start()

    def _on_check_done(self, installed: bool, logged_in: bool, detail: str, models: list) -> None:
        self.progress.setRange(0, 100)
        self.progress.setValue(100 if (installed and logged_in) else 50)
        self.btn_recheck.setEnabled(True)

        if not installed:
            self._log(f"[!] {detail}")
            self.btn_install.setEnabled(True)
            self.btn_login.setEnabled(False)
            if self._auto_install:
                self._auto_install = False
                self._log("-> Tự động tải và cài đặt Antigravity CLI...")
                self.start_install()
            else:
                self.lbl_title.setText("Chưa cài đặt Antigravity CLI. Bấm nút để tự động tải và cài đặt.")
            return

        self._log("[OK] Đã tìm thấy Antigravity CLI.")
        if not logged_in:
            self.lbl_title.setText("Đã cài Antigravity CLI nhưng chưa đăng nhập tài khoản Google.")
            self._log(f"[!] Trạng thái đăng nhập: {detail}")
            self._log("-> Bấm 'Mở đăng nhập Google (agy)', hoàn tất đăng nhập trên trình duyệt rồi bấm 'Kiểm tra lại'.")
            self.btn_install.setEnabled(False)
            self.btn_login.setEnabled(True)
            return

        self._log(f"[OK] Đã đăng nhập thành công! Phát hiện {len(models)} model khả dụng.")
        self.lbl_title.setText("Sẵn sàng! Đã cài Antigravity CLI và đăng nhập thành công.")
        self.setup_completed.emit(True, True, detail, models)
        self.accept()

    def start_install(self) -> None:
        self.btn_install.setEnabled(False)
        self.btn_login.setEnabled(False)
        self.btn_recheck.setEnabled(False)
        self.progress.setRange(0, 0)
        self.lbl_title.setText("Đang tải và cài đặt Antigravity CLI từ Google...")
        self._install_thread = InstallAgyThread(self)
        self._install_thread.line_out.connect(self._log)
        self._install_thread.finished_install.connect(self._on_install_done)
        self._install_thread.start()

    def _on_install_done(self, ok: bool, msg: str) -> None:
        self._log(msg)
        if ok:
            self.start_check()
        else:
            self.progress.setRange(0, 100)
            self.progress.setValue(0)
            self.lbl_title.setText("Cài đặt tự động chưa thành công. Vui lòng kiểm tra kết nối mạng và thử lại.")
            self.btn_install.setEnabled(True)
            self.btn_recheck.setEnabled(True)

    def _do_login(self) -> None:
        ok, msg = open_agy_login()
        self._log(msg)
        if not ok:
            self.lbl_title.setText(msg)
