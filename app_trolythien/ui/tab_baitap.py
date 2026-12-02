"""Phân hệ tạo bài tập, phiếu bài tập Word phong cách LaTeX và đề thi."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtWidgets import QComboBox, QHBoxLayout, QLabel, QSpinBox, QVBoxLayout, QWidget

from core.prompt_builder import build_baitap_prompt, build_phieu_bai_tap_prompt
from ui.kit import WorkTab, field_label

MODE_PHIEU = "1. Tạo phiếu bài tập (Word phong cách LaTeX – Bài tập tại lớp & Song sinh)"
MODE_DE = "2. Tạo bài tập và đề thi (Trắc nghiệm, Tự luận, Công văn 7991)"
MODE_PHIEU_NOTE = (
    "Đọc toàn bộ trang PDF (kể cả ảnh), phân dạng liên tục, biên soạn bài tập song sinh ngang hàng, "
    "xuất file Word .docx dùng Equation gốc phong cách xanh ngọc – hồng cánh sen."
)


class BaiTapTab(WorkTab):
    def __init__(self, parent=None) -> None:
        super().__init__(
            "Tạo bài tập và phiếu bài tập",
            "Tạo phiếu bài tập Word phong cách chuyên đề LaTeX (tại lớp & song sinh) hoặc tạo đề trắc nghiệm, tự luận, CV 7991.",
            "Bai_tap",
            "Tạo phiếu bài tập",
            "Đính kèm file PDF (có thể kèm thêm ảnh mẫu) hoặc dán yêu cầu bổ sung. Ctrl+V cũng được.",
            "Nguồn (*.pdf *.png *.jpg *.jpeg *.docx *.txt *.md);;Mọi tệp (*.*)",
            parent,
        )

    def populate(self, layout: QVBoxLayout) -> None:
        self.mode = QComboBox()
        self.mode.addItems([MODE_PHIEU, MODE_DE])
        self.mode.currentIndexChanged.connect(self._sync_mode)
        layout.addWidget(field_label("Chức năng"))
        layout.addWidget(self.mode)

        self.mode_note = QLabel("")
        self.mode_note.setObjectName("pageHint")
        self.mode_note.setWordWrap(True)
        layout.addWidget(self.mode_note)

        # Khối cấu hình cho chức năng Tạo phiếu bài tập
        self.phieu_box = QWidget()
        phieu_row = QHBoxLayout(self.phieu_box)
        phieu_row.setContentsMargins(0, 0, 0, 0)
        self.tieu_de_header = QComboBox()
        self.tieu_de_header.setEditable(True)
        self.tieu_de_header.addItems(
            [
                "TOÁN 6 - THẦY THIÊN",
                "TOÁN 7 - THẦY THIÊN",
                "TOÁN 8 - THẦY THIÊN",
                "TOÁN 9 - THẦY THIÊN",
            ]
        )
        self.kem_dap_an = QComboBox()
        self.kem_dap_an.addItems(
            [
                "Chỉ đề bài (không kèm đáp án hoặc lời giải)",
                "Kèm đáp án và hướng dẫn giải riêng cuối phiếu",
            ]
        )
        for label, widget in (
            ("Tiêu đề đầu trang", self.tieu_de_header),
            ("Đáp án / Lời giải", self.kem_dap_an),
        ):
            column = QVBoxLayout()
            column.addWidget(field_label(label))
            column.addWidget(widget)
            phieu_row.addLayout(column)
        layout.addWidget(self.phieu_box)

        # Khối cấu hình cho chức năng Tạo bài tập / Đề thi
        self.de_box = QWidget()
        de_row = QHBoxLayout(self.de_box)
        de_row.setContentsMargins(0, 0, 0, 0)
        self.hinh_thuc = QComboBox()
        self.hinh_thuc.addItems(["Trắc nghiệm", "Tự luận", "Công văn 7991"])
        self.muc_do = QComboBox()
        self.muc_do.addItems(["Nhận biết", "Thông hiểu", "Vận dụng", "Vận dụng cao", "Trộn bốn mức"])
        self.so_cau = QSpinBox()
        self.so_cau.setRange(1, 50)
        self.so_cau.setValue(10)
        for label, widget in (
            ("Hình thức", self.hinh_thuc),
            ("Mức độ", self.muc_do),
            ("Số câu", self.so_cau),
        ):
            column = QVBoxLayout()
            column.addWidget(field_label(label))
            column.addWidget(widget)
            de_row.addLayout(column)
        layout.addWidget(self.de_box)
        self.de_box.setVisible(False)

    def finish(self) -> None:
        self._sync_mode()

    def set_mode(self, mode_key: str) -> None:
        key = (mode_key or "").strip().lower()
        if "phiếu" in key or "phieu" in key:
            self.mode.setCurrentIndex(0)
        else:
            self.mode.setCurrentIndex(1)
        self._sync_mode()

    def _sync_mode(self) -> None:
        is_phieu = self.mode.currentIndex() == 0
        self.phieu_box.setVisible(is_phieu)
        self.de_box.setVisible(not is_phieu)
        if is_phieu:
            self.run_button.setText("Tạo phiếu bài tập")
            self.mode_note.setText(MODE_PHIEU_NOTE)
            self.mode_note.setVisible(True)
            self.dual.editor.setPlaceholderText(
                "Chọn file PDF bài học/bài tập (có thể đính kèm thêm ảnh mẫu). "
                "Dán yêu cầu bổ sung nếu cần (không bắt buộc)."
            )
            return
        self.run_button.setText("Tạo đề")
        self.mode_note.clear()
        self.mode_note.setVisible(False)
        self.dual.editor.setPlaceholderText(
            "Dán bài học, mạch kiến thức, hoặc đề mẫu. Ctrl+V cũng được."
        )

    def build_prompt(self, output_dir: Path) -> str:
        if self.mode.currentIndex() == 0:
            return build_phieu_bai_tap_prompt(
                self.tieu_de_header.currentText(),
                self.kem_dap_an.currentText(),
                self.dual.text(),
                self.dual.files(),
                output_dir,
            )
        return build_baitap_prompt(
            self.so_cau.value(),
            self.hinh_thuc.currentText(),
            self.muc_do.currentText(),
            self.dual.text(),
            self.dual.files(),
            output_dir,
        )
