"""Phân hệ Soạn KHBD (Phụ lục 4), Xây dựng Phụ lục 1, 2, 3 và Soạn Bài giảng PowerPoint (.pptx)."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from core.prompt_builder import (
    build_baigiang_ppt_prompt,
    build_khbd_prompt,
    build_phuluc_prompt,
    default_output_dir,
)
from ui.kit import WorkTab, field_label

MODE_KHBD = "1. Soạn Kế hoạch bài dạy (Phụ lục 4 - CV 5512)"
MODE_PHULUC = "2. Xây dựng Phụ lục 1, 2, 3 (CV 5512 - Tích hợp NLS & AI)"
MODE_PPT = "3. Soạn Bài giảng PowerPoint (.pptx) chuẩn 5 giai đoạn"

PHULUC_SUBJECTS = [
    "Toán học",
    "Trí tuệ nhân tạo (AI)",
    "Ngữ văn",
    "Tiếng Anh (Ngoại ngữ 1)",
    "Khoa học tự nhiên",
    "Vật lí",
    "Hoá học",
    "Sinh học",
    "Lịch sử",
    "Địa lí",
    "Lịch sử và Địa lí",
    "Tin học",
    "Công nghệ",
    "Giáo dục công dân",
    "Giáo dục thể chất",
    "Âm nhạc",
    "Mĩ thuật",
    "Hoạt động trải nghiệm, hướng nghiệp",
    "Giáo dục địa phương",
]

PHULUC_CHOICES = [
    "Trọn bộ Phụ lục 1–2–3 (CV 5512)",
    "Phụ lục 1 – Kế hoạch dạy học của tổ chuyên môn",
    "Phụ lục 2 – Kế hoạch tổ chức các hoạt động giáo dục",
    "Phụ lục 3 – Kế hoạch giáo dục của giáo viên",
]

PHULUC_BOOKS = [
    "Sách giáo khoa dùng chung (từ 2026-2027)",
    "Kết nối tri thức với cuộc sống",
    "Cánh diều",
    "Chân trời sáng tạo",
    "Bộ sách khác",
]


class KhbdTab(WorkTab):
    def __init__(self, parent=None) -> None:
        super().__init__(
            "Soạn KHBD, Phụ lục 1-2-3 & Bài giảng PPT",
            "Soạn Kế hoạch bài dạy (CV 5512), xây dựng Phụ lục 1, 2, 3 (tích hợp NLS & AI), hoặc thiết kế Bài giảng PowerPoint 16:9 theo quy chuẩn 5 giai đoạn.",
            "KHBD",
            "Soạn bài",
            "Dán tên bài, yêu cầu cần đạt, hoặc ghi chú tiết dạy. Ctrl+V cũng được.",
            "Học liệu (*.pdf *.docx *.xlsx *.png *.jpg *.txt *.md);;Mọi tệp (*.*)",
            parent,
        )

    def populate(self, layout: QVBoxLayout) -> None:
        self.mode = QComboBox()
        self.mode.addItems([MODE_KHBD, MODE_PHULUC, MODE_PPT])
        self.mode.currentIndexChanged.connect(self._sync_mode)
        layout.addWidget(field_label("Chế độ làm việc"))
        layout.addWidget(self.mode)
        self.mode_note = QLabel("")
        self.mode_note.setObjectName("pageHint")
        self.mode_note.setWordWrap(True)
        layout.addWidget(self.mode_note)

        # --- Khối 1: Soạn KHBD (Phụ lục 4) ---
        self.khbd_box = QWidget()
        khbd_layout = QVBoxLayout(self.khbd_box)
        khbd_layout.setContentsMargins(0, 0, 0, 0)
        khbd_layout.setSpacing(8)
        row = QHBoxLayout()
        self.mon = QComboBox()
        self.mon.addItems(["Toán", "Trí tuệ nhân tạo (AI)", "Tin học", "Khoa học tự nhiên", "Ngữ văn", "Lịch sử và Địa lý"])
        self.lop = QComboBox()
        self.lop.addItems(["6", "7", "8", "9"])
        self.so_tiet = QSpinBox()
        self.so_tiet.setRange(1, 8)
        self.so_tiet.setValue(1)
        self.bo_sach = QComboBox()
        self.bo_sach.addItems(["Kết nối tri thức", "Cánh diều", "Chân trời sáng tạo"])
        for label, widget in (
            ("Môn", self.mon),
            ("Lớp", self.lop),
            ("Số tiết", self.so_tiet),
            ("Bộ sách", self.bo_sach),
        ):
            column = QVBoxLayout()
            column.addWidget(field_label(label))
            column.addWidget(widget)
            row.addLayout(column)
        khbd_layout.addLayout(row)
        self.ten_bai = QLineEdit()
        self.ten_bai.setPlaceholderText("Ví dụ: Phương trình tích")
        khbd_layout.addWidget(field_label("Tên bài"))
        khbd_layout.addWidget(self.ten_bai)
        layout.addWidget(self.khbd_box)

        # --- Khối 2: Xây dựng Phụ lục 1, 2, 3 ---
        self.phuluc_box = QWidget()
        pl_layout = QVBoxLayout(self.phuluc_box)
        pl_layout.setContentsMargins(0, 0, 0, 0)
        pl_layout.setSpacing(8)

        pl_row1 = QHBoxLayout()
        self.pl_loai = QComboBox()
        self.pl_loai.addItems(PHULUC_CHOICES)
        self.pl_mon = QComboBox()
        self.pl_mon.addItems(PHULUC_SUBJECTS)
        self.pl_lop = QComboBox()
        self.pl_lop.addItems(["6", "7", "8", "9", "6-9"])
        self.pl_bo_sach = QComboBox()
        self.pl_bo_sach.addItems(PHULUC_BOOKS)
        for label, widget in (
            ("Loại phụ lục", self.pl_loai),
            ("Môn học / HĐGD", self.pl_mon),
            ("Khối lớp", self.pl_lop),
            ("Bộ sách", self.pl_bo_sach),
        ):
            column = QVBoxLayout()
            column.addWidget(field_label(label))
            column.addWidget(widget)
            pl_row1.addLayout(column)
        pl_layout.addLayout(pl_row1)

        pl_row2 = QHBoxLayout()
        self.pl_nam_hoc = QLineEdit("2026-2027")
        self.pl_truong = QLineEdit("THCS Trần Phú")
        self.pl_to_cm = QLineEdit("Tổ Toán - Tin")
        self.pl_giao_vien = QLineEdit("Hoàng Tấn Thiên")
        for label, widget in (
            ("Năm học", self.pl_nam_hoc),
            ("Tên trường", self.pl_truong),
            ("Tổ chuyên môn", self.pl_to_cm),
            ("Giáo viên / Tổ trưởng", self.pl_giao_vien),
        ):
            column = QVBoxLayout()
            column.addWidget(field_label(label))
            column.addWidget(widget)
            pl_row2.addLayout(column)
        pl_layout.addLayout(pl_row2)

        pl_row3 = QHBoxLayout()
        self.pl_nls_enabled = QCheckBox("Tích hợp Năng lực số (CV 3456 / TT 02)")
        self.pl_nls_enabled.setChecked(True)
        self.pl_nls_rate = QSpinBox()
        self.pl_nls_rate.setRange(0, 100)
        self.pl_nls_rate.setValue(50)
        self.pl_nls_rate.setSuffix("%")
        self.pl_nls_enabled.toggled.connect(self.pl_nls_rate.setEnabled)

        self.pl_ai_enabled = QCheckBox("Tích hợp Trí tuệ nhân tạo (QĐ 2422)")
        self.pl_ai_enabled.setChecked(True)
        self.pl_ai_rate = QSpinBox()
        self.pl_ai_rate.setRange(0, 100)
        self.pl_ai_rate.setValue(30)
        self.pl_ai_rate.setSuffix("%")
        self.pl_ai_enabled.toggled.connect(self.pl_ai_rate.setEnabled)

        pl_row3.addWidget(self.pl_nls_enabled)
        pl_row3.addWidget(self.pl_nls_rate)
        pl_row3.addSpacing(16)
        pl_row3.addWidget(self.pl_ai_enabled)
        pl_row3.addWidget(self.pl_ai_rate)
        pl_row3.addStretch(1)
        pl_layout.addLayout(pl_row3)

        pl_row4 = QHBoxLayout()
        self.pl_clil = QCheckBox("Thêm thuật ngữ Tiếng Anh chuyên ngành / CLIL")
        self.pl_inclusive = QCheckBox("Giáo dục hòa nhập HS khuyết tật")
        pl_row4.addWidget(self.pl_clil)
        pl_row4.addSpacing(16)
        pl_row4.addWidget(self.pl_inclusive)
        pl_row4.addStretch(1)
        pl_layout.addLayout(pl_row4)

        layout.addWidget(self.phuluc_box)
        self.phuluc_box.setVisible(False)

        # --- Khối 3: Soạn Bài giảng PowerPoint (.pptx) ---
        self.ppt_box = QWidget()
        ppt_layout = QVBoxLayout(self.ppt_box)
        ppt_layout.setContentsMargins(0, 0, 0, 0)
        ppt_layout.setSpacing(8)

        ppt_row1 = QHBoxLayout()
        self.ppt_mon = QComboBox()
        self.ppt_mon.addItems(PHULUC_SUBJECTS)
        self.ppt_lop = QComboBox()
        self.ppt_lop.addItems(["6", "7", "8", "9"])
        self.ppt_so_tiet = QSpinBox()
        self.ppt_so_tiet.setRange(1, 6)
        self.ppt_so_tiet.setValue(1)
        for label, widget in (
            ("Môn học / HĐGD", self.ppt_mon),
            ("Khối lớp", self.ppt_lop),
            ("Thời lượng (tiết)", self.ppt_so_tiet),
        ):
            column = QVBoxLayout()
            column.addWidget(field_label(label))
            column.addWidget(widget)
            ppt_row1.addLayout(column)
        ppt_layout.addLayout(ppt_row1)

        self.ppt_ten_bai = QLineEdit()
        self.ppt_ten_bai.setPlaceholderText("Ví dụ: Tiết 1. Ai tạo ra và điều khiển AI?")
        ppt_layout.addWidget(field_label("Tên bài giảng"))
        ppt_layout.addWidget(self.ppt_ten_bai)

        ppt_row2 = QHBoxLayout()
        self.ppt_mcq = QCheckBox("Trắc nghiệm củng cố cuối mỗi hoạt động")
        self.ppt_mcq.setChecked(True)
        self.ppt_essay = QCheckBox("Tự luận ôn tập cuối toàn bài")
        self.ppt_essay.setChecked(True)
        ppt_row2.addWidget(self.ppt_mcq)
        ppt_row2.addSpacing(16)
        ppt_row2.addWidget(self.ppt_essay)
        ppt_row2.addStretch(1)
        ppt_layout.addLayout(ppt_row2)

        ppt_row3 = QHBoxLayout()
        self.ppt_badges = QCheckBox("Gắn nhãn ✎ GHI BÀI & ⚠ LƯU Ý rõ ràng")
        self.ppt_badges.setChecked(True)
        self.ppt_anim = QCheckBox("Hiệu ứng sư phạm & Đáp án ẩn bấm chuột")
        self.ppt_anim.setChecked(True)
        ppt_row3.addWidget(self.ppt_badges)
        ppt_row3.addSpacing(16)
        ppt_row3.addWidget(self.ppt_anim)
        ppt_row3.addStretch(1)
        ppt_layout.addLayout(ppt_row3)

        layout.addWidget(self.ppt_box)
        self.ppt_box.setVisible(False)

    def finish(self) -> None:
        self._sync_mode()

    def is_phuluc_mode(self) -> bool:
        return self.mode.currentIndex() == 1

    def is_ppt_mode(self) -> bool:
        return self.mode.currentIndex() == 2

    def set_mode(self, mode: str) -> None:
        lower = (mode or "").strip().lower()
        if "ppt" in lower or "powerpoint" in lower or "slide" in lower:
            self.mode.setCurrentIndex(2)
        elif "phụ lục" in lower or "phu luc" in lower or "phuluc" in lower:
            self.mode.setCurrentIndex(1)
        else:
            self.mode.setCurrentIndex(0)

    def _sync_mode(self) -> None:
        idx = self.mode.currentIndex()
        self.khbd_box.setVisible(idx == 0)
        self.phuluc_box.setVisible(idx == 1)
        self.ppt_box.setVisible(idx == 2)

        defaults = {
            0: str(default_output_dir("KHBD")),
            1: str(default_output_dir("Phu_luc")),
            2: str(default_output_dir("Bai_giang_PPT")),
        }
        current_out = self.output.path()
        if current_out in defaults.values():
            self.output.set_path(defaults[idx])

        if idx == 1:
            self.run_button.setText("Xây dựng Phụ lục")
            self.mode_note.setText(
                "Hỗ trợ đầy đủ môn THCS (Lớp 6–9). Ưu tiên giữ nguyên 100% PPCT bạn tải lên (.docx/.xlsx/.pdf); "
                "nếu chưa có tệp nguồn sẽ tự xây dựng theo chuẩn CTGDPT 2018."
            )
            self.mode_note.setVisible(True)
            self.dual.editor.setPlaceholderText(
                "Tùy chọn: dán bảng PPCT, mục lục SGK, hoặc chỉ đạo riêng. Có thể chọn tệp PPCT (.docx, .xlsx, .pdf) bên dưới."
            )
            return
        if idx == 2:
            self.run_button.setText("Soạn Bài giảng PPTX")
            self.mode_note.setText(
                "Quy chuẩn 5 giai đoạn: đọc sâu & trích xuất cấu trúc hoạt động, cỡ chữ 28–30pt, hình minh họa riêng, "
                "nhãn ✎ GHI BÀI / ⚠ LƯU Ý, Trắc nghiệm cuối mỗi hoạt động, Tự luận cuối bài, hiệu ứng & đáp án ẩn bấm chuột."
            )
            self.mode_note.setVisible(True)
            self.dual.editor.setPlaceholderText(
                "Chọn tệp Giáo án KHBD (.docx), Tài liệu/SGK (.pdf/.docx), Phiếu học tập hoặc dán nội dung bài dạy vào đây."
            )
            return
        self.run_button.setText("Soạn bài")
        self.mode_note.clear()
        self.mode_note.setVisible(False)
        self.dual.editor.setPlaceholderText(
            "Dán tên bài, yêu cầu cần đạt, hoặc ghi chú tiết dạy. Ctrl+V cũng được."
        )

    def validate(self) -> str | None:
        if not self.output.path():
            return "Chọn thư mục lưu kết quả."
        if self.is_phuluc_mode():
            return None
        if self.is_ppt_mode():
            if not self.ppt_ten_bai.text().strip() and not self.dual.text().strip() and not self.dual.files():
                return "Nhập tên bài giảng hoặc chọn tệp Giáo án/Tài liệu nguồn."
            return None
        if not self.ten_bai.text().strip() and not self.dual.text().strip() and not self.dual.files():
            return "Nhập tên bài, hoặc dán đề, hoặc chọn tệp học liệu."
        return None

    def build_prompt(self, output_dir: Path) -> str:
        if self.is_phuluc_mode():
            return build_phuluc_prompt(
                self.pl_loai.currentText(),
                self.pl_mon.currentText(),
                self.pl_lop.currentText(),
                self.pl_bo_sach.currentText(),
                self.pl_nam_hoc.text().strip(),
                self.pl_truong.text().strip(),
                self.pl_to_cm.text().strip(),
                self.pl_giao_vien.text().strip(),
                self.pl_nls_enabled.isChecked(),
                self.pl_nls_rate.value(),
                self.pl_ai_enabled.isChecked(),
                self.pl_ai_rate.value(),
                self.pl_clil.isChecked(),
                self.pl_inclusive.isChecked(),
                self.dual.text(),
                self.dual.files(),
                output_dir,
            )
        if self.is_ppt_mode():
            return build_baigiang_ppt_prompt(
                self.ppt_mon.currentText(),
                self.ppt_lop.currentText(),
                self.ppt_ten_bai.text().strip(),
                self.ppt_so_tiet.value(),
                self.ppt_mcq.isChecked(),
                self.ppt_essay.isChecked(),
                self.ppt_badges.isChecked(),
                self.ppt_anim.isChecked(),
                self.dual.text(),
                self.dual.files(),
                output_dir,
            )
        return build_khbd_prompt(
            self.mon.currentText(),
            self.lop.currentText(),
            self.ten_bai.text().strip(),
            self.so_tiet.value(),
            self.bo_sach.currentText(),
            self.dual.text(),
            self.dual.files(),
            output_dir,
        )
