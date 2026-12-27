# -*- coding: utf-8 -*-
"""Hộp thoại kích hoạt bản quyền online (hoangthiencm.id.vn) + tự động chuyển Offline (Ed25519) khi lỗi mạng."""

from __future__ import annotations

from PySide6.QtCore import QThread, Qt, Signal
from PySide6.QtWidgets import (
    QApplication,
    QDialog,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QVBoxLayout,
)

from core.license import (
    OFFLINE_CODE_PREFIX,
    current_license,
    get_machine_id,
    is_licensed,
    save_activation,
    verify_license_online_detail,
    verify_offline_code,
)

_DETACHED_LIC_THREADS: list[QThread] = []


class OnlineVerifyThread(QThread):
    finished_verify = Signal(str, str)  # state, message

    def __init__(self, email: str, device_id: str, parent=None) -> None:
        super().__init__(parent)
        self._email = email
        self._device_id = device_id

    def run(self) -> None:
        state, message = verify_license_online_detail(self._email, self._device_id)
        self.finished_verify.emit(state, message)


class LicenseDialog(QDialog):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Kích hoạt bản quyền — Xếp Thời Khóa Biểu Nhà Trường")
        self.setMinimumWidth(600)
        self.device_id = get_machine_id()
        licensed, email = is_licensed()
        cur = current_license() or {}
        mode_label = "Offline" if cur.get("mode") == "offline" else "Online"
        self._verify_thread: OnlineVerifyThread | None = None

        root = QVBoxLayout(self)
        root.setSpacing(10)

        intro = QLabel("Liên hệ thầy Hoàng Tấn Thiên qua số ĐT/Zalo 0984410912 để kích hoạt sử dụng")
        intro.setStyleSheet("font-weight: 700; color: #1e3a8a;")
        intro.setWordWrap(True)
        root.addWidget(intro)

        root.addWidget(QLabel("Email đăng ký:"))
        self.email = QLineEdit(email)
        self.email.setPlaceholderText("ten@gmail.com")
        root.addWidget(self.email)

        root.addWidget(QLabel("Mã máy (Device ID):"))
        id_row = QHBoxLayout()
        self.device = QLineEdit(self.device_id)
        self.device.setReadOnly(True)
        copy_btn = QPushButton("📋 Copy Mã máy && Email")
        copy_btn.clicked.connect(self._copy)
        id_row.addWidget(self.device, 1)
        id_row.addWidget(copy_btn)
        root.addLayout(id_row)

        self.status = QLabel(
            f"Trạng thái: Đã kích hoạt ({mode_label})." if licensed else "Trạng thái: Chưa kích hoạt."
        )
        self.status.setWordWrap(True)
        self.status.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self.status.setStyleSheet(
            "font-weight: 600; color: #15803d;" if licensed else "font-weight: 600; color: #b45309;"
        )
        root.addWidget(self.status)

        row = QHBoxLayout()
        self.btn_activate = QPushButton("🌐 Kích hoạt Online")
        self.btn_activate.setProperty("class", "primary")
        self.btn_activate.clicked.connect(self._activate_online)

        self.btn_toggle_offline = QPushButton("🔑 Kích hoạt Offline")
        self.btn_toggle_offline.clicked.connect(self._toggle_offline_box)

        self.btn_close = QPushButton("Đóng")
        self.btn_close.clicked.connect(self.reject)

        row.addWidget(self.btn_activate)
        row.addWidget(self.btn_toggle_offline)
        row.addStretch(1)
        row.addWidget(self.btn_close)
        root.addLayout(row)

        # Khung kích hoạt Offline (mặc định ẩn; tự hiện khi Online lỗi kết nối)
        self.offline_group = QGroupBox("Kích hoạt Offline dự phòng (khi không kết nối được web)")
        off_l = QVBoxLayout(self.offline_group)
        off_l.setSpacing(8)

        off_guide = QLabel(
            "1. Bấm <b>Copy Mã máy &amp; Email</b> ở trên và gửi Zalo <b>0984410912</b> cho thầy Thiên.<br>"
            f"2. Dán <b>Mã kích hoạt Offline</b> (bắt đầu bằng <code>{OFFLINE_CODE_PREFIX}</code>) nhận được từ web vào ô bên dưới:"
        )
        off_guide.setWordWrap(True)
        off_l.addWidget(off_guide)

        self.txt_offline_code = QPlainTextEdit()
        self.txt_offline_code.setMaximumHeight(68)
        self.txt_offline_code.setPlaceholderText(f"Dán mã kích hoạt Offline ({OFFLINE_CODE_PREFIX}...) vào đây...")
        off_l.addWidget(self.txt_offline_code)

        off_btn_row = QHBoxLayout()
        btn_paste = QPushButton("📋 Dán từ Clipboard")
        btn_paste.clicked.connect(self._paste_offline_code)
        self.btn_activate_offline = QPushButton("✅ Xác nhận kích hoạt Offline")
        self.btn_activate_offline.setProperty("class", "accent")
        self.btn_activate_offline.clicked.connect(self._activate_offline)
        off_btn_row.addWidget(btn_paste)
        off_btn_row.addStretch(1)
        off_btn_row.addWidget(self.btn_activate_offline)
        off_l.addLayout(off_btn_row)

        self.offline_group.setVisible(False)
        root.addWidget(self.offline_group)

    def _copy(self) -> None:
        text = f"Email: {self.email.text().strip()}\nMã máy: {self.device_id}"
        QApplication.clipboard().setText(text)
        self.status.setStyleSheet("font-weight: 600; color: #1d4ed8;")
        self.status.setText("Đã copy Mã máy và Email vào bộ nhớ tạm.")

    def _show_offline_box(self) -> None:
        if not self.offline_group.isVisible():
            self.offline_group.setVisible(True)
            self.adjustSize()

    def _toggle_offline_box(self) -> None:
        visible = not self.offline_group.isVisible()
        self.offline_group.setVisible(visible)
        self.adjustSize()
        if visible:
            self.txt_offline_code.setFocus()

    def _paste_offline_code(self) -> None:
        text = QApplication.clipboard().text().strip()
        if text:
            self.txt_offline_code.setPlainText(text)

    def _set_busy(self, busy: bool) -> None:
        self.btn_activate.setEnabled(not busy)
        self.btn_toggle_offline.setEnabled(not busy)
        self.btn_activate_offline.setEnabled(not busy)
        self.email.setEnabled(not busy)

    def _validate_email(self) -> str | None:
        email = self.email.text().strip()
        if "@" not in email or email.startswith("@") or email.endswith("@"):
            QMessageBox.warning(self, "Thiếu Email", "Vui lòng nhập Email đăng ký hợp lệ.")
            return None
        return email

    def _activate_online(self) -> None:
        email = self._validate_email()
        if not email:
            return
        if self._verify_thread is not None and self._verify_thread.isRunning():
            return

        self._set_busy(True)
        self.status.setStyleSheet("font-weight: 600; color: #1d4ed8;")
        self.status.setText("Đang kiểm tra kích hoạt trên hoangthiencm.id.vn (vui lòng đợi)...")

        self._verify_thread = OnlineVerifyThread(email, self.device_id, self)
        self._verify_thread.finished_verify.connect(
            lambda state, msg, em=email: self._on_online_verify_done(em, state, msg)
        )
        self._verify_thread.start()

    def _on_online_verify_done(self, email: str, state: str, message: str) -> None:
        self._set_busy(False)
        if state == "active":
            ok_save, save_msg = save_activation(email, "online")
            if not ok_save:
                self.status.setStyleSheet("font-weight: 600; color: #b91c1c;")
                self.status.setText(save_msg)
                return
            self.status.setStyleSheet("font-weight: 600; color: #15803d;")
            self.status.setText("Đã kích hoạt thành công trên hoangthiencm.id.vn!")
            self.accept()
            return

        self.status.setStyleSheet("font-weight: 600; color: #b91c1c;")
        self.status.setText(
            message
            or "Tác giả đã ghi nhận. Thầy/cô liên hệ thầy Thiên qua số ĐT/Zalo: 0984410912. Chờ thầy Thiên duyệt"
        )
        if state == "network_error":
            self._show_offline_box()
            self.txt_offline_code.setFocus()

    def _activate_offline(self) -> None:
        email = self._validate_email()
        if not email:
            return
        code = self.txt_offline_code.toPlainText().strip()
        ok, msg = verify_offline_code(email, self.device_id, code)
        if not ok:
            self.status.setStyleSheet("font-weight: 600; color: #b91c1c;")
            self.status.setText(msg)
            return

        ok_save, save_msg = save_activation(email, "offline", offline_code=code)
        if not ok_save:
            self.status.setStyleSheet("font-weight: 600; color: #b91c1c;")
            self.status.setText(save_msg)
            return

        self.status.setStyleSheet("font-weight: 600; color: #15803d;")
        self.status.setText("Đã kích hoạt bản quyền Offline thành công!")
        self.accept()

    def closeEvent(self, event) -> None:
        if self._verify_thread is not None and self._verify_thread.isRunning():
            w = self._verify_thread
            try:
                w.finished_verify.disconnect()
            except Exception:
                pass
            w.setParent(None)
            _DETACHED_LIC_THREADS.append(w)
            w.finished.connect(lambda _w=w: _DETACHED_LIC_THREADS.remove(_w) if _w in _DETACHED_LIC_THREADS else None)
            self._verify_thread = None
        super().closeEvent(event)
