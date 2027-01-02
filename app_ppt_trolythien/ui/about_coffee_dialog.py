# -*- coding: utf-8 -*-
"""Hộp thoại Giới thiệu (About) và Mời ly cà phê ủng hộ tác giả Hoàng Tấn Thiên."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication,
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
)


class AboutDialog(QDialog):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Giới thiệu — Tạo bài giảng bằng AI")
        self.setMinimumWidth(460)

        root = QVBoxLayout(self)
        root.setSpacing(12)
        root.setContentsMargins(22, 22, 22, 20)

        title = QLabel("⚡ Tạo bài giảng bằng AI")
        title.setStyleSheet("font-size: 20px; font-weight: 800; color: #0f172a; background: transparent;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(title)

        ver = QLabel("Phiên bản 1.0  •  Chuẩn PowerPoint 30pt & Equation OMML")
        ver.setStyleSheet("font-size: 12px; color: #475569; background: transparent;")
        ver.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(ver)

        card = QFrame()
        card.setStyleSheet(
            "QFrame { background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 10px; }"
        )
        cl = QVBoxLayout(card)
        cl.setSpacing(6)
        cl.setContentsMargins(16, 14, 16, 14)

        author = QLabel("👨‍🏫 Tác giả: <b>Hoàng Tấn Thiên</b>")
        author.setStyleSheet("font-size: 15px; color: #1e3a8a; border: none; background: transparent;")
        desc = QLabel(
            "Ứng dụng hỗ trợ giáo viên tạo bài giảng và bài giải đề PowerPoint tự động "
            "theo chuẩn sư phạm (cỡ chữ 30pt, công thức Equation gốc, hiệu ứng từng bước, "
            "hình vẽ Hình học 300 DPI).\n\n"
            "Hệ thống bản quyền & học liệu: hoangthiencm.id.vn"
        )
        desc.setWordWrap(True)
        desc.setStyleSheet("font-size: 13px; color: #334155; border: none; background: transparent;")
        cl.addWidget(author)
        cl.addWidget(desc)
        root.addWidget(card)

        btn_row = QHBoxLayout()
        btn_coffee = QPushButton("☕ Mời tác giả ly cà phê")
        btn_coffee.setObjectName("coffeeButton")
        btn_coffee.clicked.connect(self._open_coffee)
        btn_close = QPushButton("Đóng")
        btn_close.clicked.connect(self.accept)
        btn_row.addWidget(btn_coffee)
        btn_row.addStretch(1)
        btn_row.addWidget(btn_close)
        root.addLayout(btn_row)

    def _open_coffee(self) -> None:
        dlg = CoffeeDialog(self)
        dlg.exec()


class CoffeeDialog(QDialog):
    BANK_NAME = "Vietinbank"
    ACCOUNT_NO = "0984410912"
    ACCOUNT_OWNER = "Hoàng Tấn Thiên"

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Mời ly cà phê — Ủng hộ tác giả")
        self.setMinimumWidth(450)

        root = QVBoxLayout(self)
        root.setSpacing(12)
        root.setContentsMargins(22, 22, 22, 20)

        header = QLabel("☕ Mời tác giả một ly cà phê")
        header.setStyleSheet("font-size: 19px; font-weight: 800; color: #78350f; background: transparent;")
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(header)

        sub = QLabel(
            "Nếu ứng dụng giúp ích cho công việc giảng dạy của Thầy/Cô, "
            "Thầy/Cô có thể mời tác giả một ly cà phê qua thông tin bên dưới:"
        )
        sub.setWordWrap(True)
        sub.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sub.setStyleSheet("font-size: 13px; color: #475569; background: transparent;")
        root.addWidget(sub)

        bank_card = QFrame()
        bank_card.setStyleSheet(
            "QFrame { background: #fffbeb; border: 2px solid #f59e0b; border-radius: 12px; }"
        )
        bl = QVBoxLayout(bank_card)
        bl.setSpacing(8)
        bl.setContentsMargins(18, 16, 18, 16)

        lbl_bank = QLabel(f"🏦 Ngân hàng: <b>{self.BANK_NAME}</b>")
        lbl_bank.setStyleSheet("font-size: 15px; color: #1e293b; border: none; background: transparent;")

        lbl_acc = QLabel(f"💳 Số tài khoản: <b style='font-size:18px; color:#b45309;'>{self.ACCOUNT_NO}</b>")
        lbl_acc.setStyleSheet("font-size: 15px; color: #1e293b; border: none; background: transparent;")
        lbl_acc.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)

        lbl_owner = QLabel(f"👤 Chủ tài khoản: <b>{self.ACCOUNT_OWNER}</b>")
        lbl_owner.setStyleSheet("font-size: 14px; color: #334155; border: none; background: transparent;")

        bl.addWidget(lbl_bank)
        bl.addWidget(lbl_acc)
        bl.addWidget(lbl_owner)
        root.addWidget(bank_card)

        self.lbl_copied = QLabel("")
        self.lbl_copied.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_copied.setStyleSheet("font-size: 12px; font-weight: 600; color: #15803d; background: transparent;")
        root.addWidget(self.lbl_copied)

        btn_row = QHBoxLayout()
        btn_copy = QPushButton("📋 Copy số tài khoản")
        btn_copy.setObjectName("primaryButton")
        btn_copy.clicked.connect(self._copy_stk)
        btn_close = QPushButton("Đóng")
        btn_close.clicked.connect(self.accept)
        btn_row.addWidget(btn_copy, 1)
        btn_row.addWidget(btn_close)
        root.addLayout(btn_row)

    def _copy_stk(self) -> None:
        QApplication.clipboard().setText(self.ACCOUNT_NO)
        self.lbl_copied.setText(f"✅ Đã copy số tài khoản {self.ACCOUNT_NO} ({self.BANK_NAME})!")
