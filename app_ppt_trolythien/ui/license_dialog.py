# -*- coding: utf-8 -*-
"""Hộp thoại kích hoạt bản quyền online đồng bộ hoangthiencm.id.vn."""

from __future__ import annotations

from PySide6.QtWidgets import (
    QApplication,
    QDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
)

from core.license import (
    get_machine_id,
    is_licensed,
    license_message,
    save_activation,
    verify_license_online,
)


class LicenseDialog(QDialog):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Kích hoạt bản quyền — Trợ lý PPTX Hoàng Thiên")
        self.setMinimumWidth(560)
        self.device_id = get_machine_id()
        licensed, email = is_licensed()

        root = QVBoxLayout(self)
        root.setSpacing(10)

        intro = QLabel(
            "Ứng dụng dùng chung hệ thống kích hoạt bản quyền trực tuyến tại hoangthiencm.id.vn.\n"
            "Nhập Email đã đăng ký với Thầy Thiên và bấm Kích hoạt bản quyền."
        )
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
        copy_btn = QPushButton("Copy Mã máy & Email")
        copy_btn.clicked.connect(self._copy)
        id_row.addWidget(self.device, 1)
        id_row.addWidget(copy_btn)
        root.addLayout(id_row)

        self.status = QLabel("Trạng thái: Đã kích hoạt." if licensed else "Trạng thái: Chưa kích hoạt.")
        self.status.setWordWrap(True)
        self.status.setStyleSheet("font-weight: 600; color: #1d4ed8;" if licensed else "font-weight: 600; color: #b45309;")
        root.addWidget(self.status)

        row = QHBoxLayout()
        activate = QPushButton("Kích hoạt bản quyền")
        activate.setObjectName("primaryButton")
        close = QPushButton("Đóng")
        activate.clicked.connect(self._activate)
        close.clicked.connect(self.reject)
        row.addWidget(activate)
        row.addWidget(close)
        root.addLayout(row)

    def _copy(self) -> None:
        text = f"Email: {self.email.text().strip()}\nMã máy: {self.device_id}"
        QApplication.clipboard().setText(text)
        self.status.setText("Đã copy Mã máy và Email vào bộ nhớ tạm.")

    def _activate(self) -> None:
        email = self.email.text().strip()
        if "@" not in email or email.startswith("@") or email.endswith("@"):
            QMessageBox.warning(self, "Thiếu Email", "Vui lòng nhập Email đăng ký hợp lệ.")
            return
        self.status.setText("Đang kiểm tra kích hoạt trên hoangthiencm.id.vn...")
        self.status.repaint()
        if not verify_license_online(email, self.device_id):
            self.status.setStyleSheet("font-weight: 600; color: #b91c1c;")
            self.status.setText(
                license_message()
                or "Tác giả đã ghi nhận. Thầy/cô liên hệ thầy Thiên qua số ĐT/Zalo: 0984410912. Chờ thầy Thiên duyệt"
            )
            return
        save_activation(email, "online")
        self.status.setStyleSheet("font-weight: 600; color: #15803d;")
        self.status.setText("Đã kích hoạt thành công trên hoangthiencm.id.vn!")
        self.accept()
