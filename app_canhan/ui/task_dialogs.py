"""Hộp thoại hỏi thông tin cần thiết trước khi thực hiện cho các Mục 1, 2, 3, 4."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from core.config import TROLYTHIEN_DIR

from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPlainTextEdit,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)


class _BaseAskDialog(QDialog):
    def __init__(self, title: str, subtitle: str, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setMinimumWidth(520)

        root = QVBoxLayout(self)
        root.setSpacing(12)

        hdr = QLabel(subtitle)
        hdr.setWordWrap(True)
        hdr.setStyleSheet("color: #475569; font-size: 13px;")
        root.addWidget(hdr)

        self.form = QFormLayout()
        self.form.setSpacing(8)
        root.addLayout(self.form)

        self.buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        self.buttons.button(QDialogButtonBox.StandardButton.Ok).setText("✓ Xác nhận")
        self.buttons.button(QDialogButtonBox.StandardButton.Cancel).setText("Hủy")
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)
        root.addWidget(self.buttons)


class KhbdInfoDialog(_BaseAskDialog):
    def __init__(self, parent=None, input_path: str = "", merge_default: bool = True) -> None:
        p = Path(input_path) if (input_path or "").strip() else None
        is_folder = bool(p and p.is_dir())
        file_count = 0
        if is_folder and p is not None:
            file_count = sum(
                1 for f in p.rglob("*")
                if f.is_file() and f.suffix.lower() in {".pdf", ".docx", ".doc"} and not f.name.startswith("~$")
            )

        sub = (
            f"Phát hiện thư mục chứa {file_count} tệp PDF/Word → Chế độ SOẠN KHBD HÀNG LOẠT "
            "(ACLI sẽ tự đọc tên bài & số tiết từ từng file, bạn chỉ cần nhập thông tin chung)."
            if is_folder
            else "Nhập thông tin bài dạy để ACLI soạn đúng hợp đồng Công văn 5512."
        )
        super().__init__("Thông tin soạn KHBD (Mục 1)", sub, parent)

        self.chk_batch = QCheckBox("Soạn hàng loạt nhiều bài (tự đọc Tên bài & Số tiết từ từng file trong thư mục)")
        self.chk_batch.setChecked(is_folder)
        self.chk_batch.toggled.connect(self._toggle_batch_fields)

        self.chk_merge_all = QCheckBox(
            "Ghép thành 1 file hoàn chỉnh từ các file đã chọn & chèn biểu mẫu ký duyệt cuối file (TỔ CHUYÊN MÔN | GIÁO VIÊN | BAN GIÁM HIỆU)"
        )
        self.chk_merge_all.setChecked(bool(merge_default))

        self.mon = QComboBox()
        self.mon.setEditable(True)
        self.mon.addItems(["Toán", "Tin học", "Khoa học tự nhiên", "Ngữ văn", "Tiếng Anh"])
        self.mon.currentTextChanged.connect(self._toggle_math_branch)

        self.phan_mon = QComboBox()
        self.phan_mon.setEditable(True)
        self.phan_mon.addItems([
            "Tự nhận diện theo bài học / PPCT",
            "Đại số",
            "Hình học",
            "Số học",
            "Thống kê và Xác suất",
            "Hoạt động thực hành và trải nghiệm",
        ])

        self.lop = QComboBox()
        self.lop.setEditable(True)
        self.lop.addItems(["6", "7", "8", "9"])
        self.ten_bai = QLineEdit()
        self.ten_bai.setPlaceholderText("VD: Bài 15. Định lí Thalès trong tam giác")
        self.so_tiet = QSpinBox()
        self.so_tiet.setRange(1, 10)
        self.so_tiet.setValue(2)
        self.giao_vien = QLineEdit("Hoàng Tấn Thiên")
        self.don_vi = QLineEdit("Trường THCS Trần Phú")

        self.form.addRow(self.chk_batch)
        self.form.addRow(self.chk_merge_all)
        self.form.addRow("Môn học:", self.mon)
        self.lbl_phan_mon = QLabel("Phân môn (Toán):")
        self.form.addRow(self.lbl_phan_mon, self.phan_mon)
        self.form.addRow("Khối / Lớp:", self.lop)
        self.lbl_ten_bai = QLabel("Tên bài dạy:")
        self.lbl_so_tiet = QLabel("Số tiết:")
        self.form.addRow(self.lbl_ten_bai, self.ten_bai)
        self.form.addRow(self.lbl_so_tiet, self.so_tiet)
        self.form.addRow("Giáo viên:", self.giao_vien)
        self.form.addRow("Đơn vị:", self.don_vi)

        self._toggle_batch_fields(is_folder)
        self._toggle_math_branch(self.mon.currentText())

    def _toggle_math_branch(self, mon_text: str) -> None:
        is_math = "toán" in (mon_text or "").strip().lower()
        self.lbl_phan_mon.setVisible(is_math)
        self.phan_mon.setVisible(is_math)

    def _toggle_batch_fields(self, batch: bool) -> None:
        self.lbl_ten_bai.setVisible(not batch)
        self.ten_bai.setVisible(not batch)
        self.lbl_so_tiet.setVisible(not batch)
        self.so_tiet.setVisible(not batch)

    def values(self) -> dict:
        batch = self.chk_batch.isChecked()
        mon_txt = self.mon.currentText().strip()
        pm_raw = self.phan_mon.currentText().strip() if ("toán" in mon_txt.lower()) else ""
        if pm_raw.startswith("Tự nhận diện"):
            pm_raw = ""
        return {
            "hang_loat": batch,
            "noi_thanh_1_file": self.chk_merge_all.isChecked(),
            "mon": mon_txt,
            "phan_mon": pm_raw,
            "lop": self.lop.currentText().strip(),
            "ten_bai": "(Tự đọc từ từng file trong thư mục)" if batch else self.ten_bai.text().strip(),
            "so_tiet": "(Tự đối chiếu từng bài / PPCT)" if batch else self.so_tiet.value(),
            "bo_sach": "Kết nối tri thức với cuộc sống",
            "giao_vien": self.giao_vien.text().strip(),
            "don_vi": self.don_vi.text().strip(),
        }


class KtnbInfoDialog(_BaseAskDialog):
    def __init__(self, parent=None) -> None:
        super().__init__(
            "Thông tin Báo cáo Kiểm tra nội bộ (Mục 2)",
            "Nhập thông tin đợt kiểm tra để ACLI soạn đúng hợp đồng chuẩn Nghị định 30.",
            parent,
        )
        self.loai = QComboBox()
        self.loai.setEditable(True)
        self.loai.addItems([
            "Báo cáo kết quả kiểm tra nội bộ",
            "Biên bản kiểm tra chuyên đề hồ sơ giáo viên",
            "Báo cáo kiểm tra hoạt động sư phạm giáo viên",
        ])
        self.doi_tuong = QLineEdit()
        self.doi_tuong.setPlaceholderText("VD: Tổ Toán – Tin học / Cô Nguyễn Thị A")
        self.noi_dung = QLineEdit()
        self.noi_dung.setPlaceholderText("VD: Kiểm tra hồ sơ KHBD, sổ điểm, chuyên môn tháng 12")
        self.thoi_gian = QLineEdit()
        self.thoi_gian.setPlaceholderText("VD: Tháng 12/2026")
        self.don_vi = QLineEdit("Trường THCS Trần Phú — Tổ Toán – Tin học")
        self.nguoi_kt = QLineEdit("Hoàng Tấn Thiên")

        self.form.addRow("Loại văn bản:", self.loai)
        self.form.addRow("Đối tượng kiểm tra:", self.doi_tuong)
        self.form.addRow("Nội dung / Chuyên đề:", self.noi_dung)
        self.form.addRow("Thời gian:", self.thoi_gian)
        self.form.addRow("Đơn vị / Tổ:", self.don_vi)
        self.form.addRow("Người kiểm tra / Tổ trưởng:", self.nguoi_kt)

    def values(self) -> dict:
        return {
            "loai_van_ban": self.loai.currentText().strip(),
            "doi_tuong": self.doi_tuong.text().strip(),
            "noi_dung": self.noi_dung.text().strip(),
            "thoi_gian": self.thoi_gian.text().strip(),
            "don_vi": self.don_vi.text().strip(),
            "nguoi_kiem_tra": self.nguoi_kt.text().strip(),
        }


class BienBanInfoDialog(_BaseAskDialog):
    def __init__(self, parent=None) -> None:
        super().__init__(
            "Thông tin Biên bản họp tổ (Mục 3)",
            "Nhập thông tin kỳ họp tổ theo năm học (đảm bảo 3 phần & Kế hoạch gối đầu).",
            parent,
        )
        self.nam_hoc = QLineEdit("2026 - 2027")
        self.thang_dot = QLineEdit()
        self.thang_dot.setPlaceholderText("VD: Tháng 12/2026")
        self.lan_hop = QComboBox()
        self.lan_hop.setEditable(True)
        self.lan_hop.addItems(["Lần 1", "Lần 2", "Họp đột xuất", "Họp sơ kết / tổng kết"])
        self.thoi_gian = QLineEdit()
        self.thoi_gian.setPlaceholderText("VD: 14 giờ 00, ngày 23/12/2026 tại Văn phòng Trường THCS Trần Phú")
        self.chu_tri = QLineEdit("Hoàng Tấn Thiên – Tổ trưởng chuyên môn")
        self.thu_ky = QLineEdit("Lê Thị Bình")
        self.thanh_phan = QLineEdit("Toàn thể giáo viên Tổ Toán – Tin học")
        self.dinh_huong = QPlainTextEdit()
        self.dinh_huong.setPlaceholderText("Ghi nhanh định hướng công tác tới, phân công NCBH / STEM gối đầu tháng sau...")
        self.dinh_huong.setMaximumHeight(85)

        self.form.addRow("Năm học:", self.nam_hoc)
        self.form.addRow("Tháng / Đợt họp:", self.thang_dot)
        self.form.addRow("Lần họp:", self.lan_hop)
        self.form.addRow("Thời gian & địa điểm:", self.thoi_gian)
        self.form.addRow("Chủ trì:", self.chu_tri)
        self.form.addRow("Thư ký:", self.thu_ky)
        self.form.addRow("Thành phần:", self.thanh_phan)
        self.form.addRow("Định hướng công tác tới:", self.dinh_huong)

    def values(self) -> dict:
        return {
            "nam_hoc": self.nam_hoc.text().strip(),
            "thang_dot": self.thang_dot.text().strip(),
            "lan_hop": self.lan_hop.currentText().strip(),
            "thoi_gian": self.thoi_gian.text().strip(),
            "chu_tri": self.chu_tri.text().strip(),
            "thu_ky": self.thu_ky.text().strip(),
            "thanh_phan": self.thanh_phan.text().strip(),
            "dinh_huong": self.dinh_huong.toPlainText().strip(),
        }


class BaoCaoChungInfoDialog(_BaseAskDialog):
    def __init__(self, parent=None) -> None:
        super().__init__(
            "Thông tin Tạo Báo cáo / Văn bản (Mục 4)",
            "Chọn nhanh cấp ban hành (Trường hoặc Tổ). Các mục để trống sẽ để AI tự xác định từ văn bản đầu vào & ghi chú (xuất đồng bộ 2 tệp .docx và .tex).",
            parent,
        )
        self.cap_ban_hanh = QComboBox()
        self.cap_ban_hanh.addItem("Cấp Trường (UBND xã Xuân Đông — Trường THCS Trần Phú)", "truong")
        self.cap_ban_hanh.addItem("Cấp Tổ chuyên môn (Trường THCS Trần Phú — Tổ Toán – Tin học)", "to")
        self.cap_ban_hanh.currentIndexChanged.connect(self._on_scope_changed)

        self.chu_quan = QLineEdit("UBND XÃ XUÂN ĐÔNG")
        self.don_vi = QLineEdit("TRƯỜNG THCS TRẦN PHÚ")
        self.nguoi_ky = QLineEdit("HIỆU TRƯỞNG — Bùi Ngọc Nam")

        self.loai = QComboBox()
        self.loai.setEditable(True)
        self.loai.addItems([
            "Tự động xác định theo văn bản đầu vào & yêu cầu",
            "Kế hoạch triển khai (cấp Trường / cấp Tổ)",
            "Báo cáo chuyên môn / Báo cáo định kỳ / Sơ kết / Tổng kết",
            "Kế hoạch & Báo cáo hoạt động tổ theo tháng (Form THCS Trần Phú)",
            "Quy định / Nội quy / Tờ trình / Công văn / Thông báo",
        ])
        self.tieu_de = QLineEdit()
        self.tieu_de.setPlaceholderText("Để trống: AI tự đặt tên & trích yếu theo văn bản đầu vào")
        self.thoi_gian = QLineEdit()
        self.thoi_gian.setPlaceholderText("Để trống: AI tự lấy theo tài liệu (VD: Năm học 2026 - 2027)")

        # Tùy chọn đánh số trang (Vị trí trên/dưới + Bắt đầu từ trang 1/trang 2 + Kiểu hiển thị)
        pnum_wrap = QWidget()
        pl = QHBoxLayout(pnum_wrap)
        pl.setContentsMargins(0, 0, 0, 0)
        pl.setSpacing(6)
        self.cb_pnum_pos = QComboBox()
        self.cb_pnum_pos.addItem("Phía trên (giữa — chuẩn NĐ 30)", "top_center")
        self.cb_pnum_pos.addItem("Phía dưới (giữa)", "bottom_center")
        self.cb_pnum_pos.addItem("Phía dưới (góc phải)", "bottom_right")
        self.cb_pnum_pos.addItem("Không đánh số trang", "none")

        self.cb_pnum_start = QComboBox()
        self.cb_pnum_start.addItem("Từ trang 2 — hiện số 2, 3... (chuẩn NĐ 30)", "from2_num2")
        self.cb_pnum_start.addItem("Từ trang 2 — đánh từ số 1 (trang 1 là bìa)", "from2_num1")
        self.cb_pnum_start.addItem("Từ trang 1 — hiện số 1, 2, 3...", "from1_num1")

        self.cb_pnum_fmt = QComboBox()
        self.cb_pnum_fmt.addItem("Số (1, 2, 3)", "number")
        self.cb_pnum_fmt.addItem("Trang 1, Trang 2", "page_x")
        self.cb_pnum_fmt.addItem("Trang 1/N", "page_x_of_n")

        self.cb_pnum_pos.currentIndexChanged.connect(self._on_pnum_pos_changed)
        pl.addWidget(self.cb_pnum_pos, 2)
        pl.addWidget(self.cb_pnum_start, 2)
        pl.addWidget(self.cb_pnum_fmt, 1)

        self.form.addRow("Cấp ban hành:", self.cap_ban_hanh)
        self.form.addRow("Đơn vị chủ quản:", self.chu_quan)
        self.form.addRow("Cơ quan ban hành:", self.don_vi)
        self.form.addRow("Chức danh & Người ký:", self.nguoi_ky)
        self.form.addRow("Loại văn bản:", self.loai)
        self.form.addRow("Tên / Trích yếu (tùy chọn):", self.tieu_de)
        self.form.addRow("Thời gian / Năm học (tùy chọn):", self.thoi_gian)
        self.form.addRow("Đánh số trang:", pnum_wrap)

    def _on_pnum_pos_changed(self) -> None:
        enabled = self.cb_pnum_pos.currentData() != "none"
        self.cb_pnum_start.setEnabled(enabled)
        self.cb_pnum_fmt.setEnabled(enabled)

    def _on_scope_changed(self) -> None:
        if self.cap_ban_hanh.currentData() == "to":
            self.chu_quan.setText("TRƯỜNG THCS TRẦN PHÚ")
            self.don_vi.setText("TỔ TOÁN – TIN HỌC")
            self.nguoi_ky.setText("TỔ TRƯỞNG — Hoàng Tấn Thiên")
        else:
            self.chu_quan.setText("UBND XÃ XUÂN ĐÔNG")
            self.don_vi.setText("TRƯỜNG THCS TRẦN PHÚ")
            self.nguoi_ky.setText("HIỆU TRƯỞNG — Bùi Ngọc Nam")

    def values(self) -> dict:
        loai_txt = self.loai.currentText().strip()
        if loai_txt.startswith("Tự động xác định"):
            loai_txt = ""
        return {
            "cap_ban_hanh": self.cap_ban_hanh.currentText().strip(),
            "chu_quan": self.chu_quan.text().strip(),
            "don_vi": self.don_vi.text().strip(),
            "nguoi_lap": self.nguoi_ky.text().strip(),
            "loai_bao_cao": loai_txt,
            "tieu_de": self.tieu_de.text().strip(),
            "thoi_gian": self.thoi_gian.text().strip(),
            "trong_tam": "",
            "page_num_pos": self.cb_pnum_pos.currentData(),
            "page_num_pos_label": self.cb_pnum_pos.currentText().strip(),
            "page_num_start_mode": self.cb_pnum_start.currentData() or "from2_num2",
            "page_num_start_label": self.cb_pnum_start.currentText().strip(),
            "page_num_fmt": self.cb_pnum_fmt.currentData(),
            "page_num_fmt_label": self.cb_pnum_fmt.currentText().strip(),
        }


class BaiTapInfoDialog(_BaseAskDialog):
    def __init__(self, parent=None) -> None:
        super().__init__(
            "Thông tin Tạo Bài tập (Mục 4)",
            "Nhập thông tin phiếu bài tập / bộ đề để ACLI tạo đúng chuẩn trợ lý (100% Equation OMML).",
            parent,
        )
        self.loai = QComboBox()
        self.loai.setEditable(True)
        self.loai.addItems([
            "Phiếu bài tập tại lớp & song sinh (.docx)",
            "Bộ đề luyện tập theo Công văn 7991 (.docx)",
            "Bài tập phân hóa theo mức độ (.docx)",
        ])
        self.mon_lop = QLineEdit("Toán 8")
        self.chu_de = QLineEdit()
        self.chu_de.setPlaceholderText("VD: Phân thức đại số / Tam giác đồng dạng")
        self.cau_truc = QLineEdit("8 câu TN + 2 câu Đúng/Sai + 3 câu Tự luận")
        self.muc_do = QLineEdit("40% NB - 30% TH - 20% VD - 10% VDC")
        self.loi_giai = QComboBox()
        self.loi_giai.addItems(["Có kèm đáp án & lời giải chi tiết", "Chỉ đề bài + bảng đáp án"])

        self.form.addRow("Loại sản phẩm:", self.loai)
        self.form.addRow("Môn & Khối lớp:", self.mon_lop)
        self.form.addRow("Chủ đề / Bài học:", self.chu_de)
        self.form.addRow("Cấu trúc số câu:", self.cau_truc)
        self.form.addRow("Tỉ lệ mức độ:", self.muc_do)
        self.form.addRow("Lời giải:", self.loi_giai)

    def values(self) -> dict:
        return {
            "loai_san_pham": self.loai.currentText().strip(),
            "mon_lop": self.mon_lop.text().strip(),
            "chu_de": self.chu_de.text().strip(),
            "cau_truc": self.cau_truc.text().strip(),
            "muc_do": self.muc_do.text().strip(),
            "kem_loi_giai": self.loi_giai.currentText().strip(),
        }


def _suggest_week_range(month: int) -> tuple[int, int]:
    """Gợi ý nhanh khoảng tuần học theo tháng trong năm học 35 tuần."""
    mapping = {
        9: (1, 4),
        10: (5, 8),
        11: (9, 12),
        12: (13, 16),
        1: (17, 20),
        2: (21, 24),
        3: (25, 28),
        4: (29, 32),
        5: (33, 35),
    }
    return mapping.get(month, (1, 4))


class DuyetKhbdInfoDialog(_BaseAskDialog):
    def __init__(self, parent=None) -> None:
        super().__init__(
            "Thông tin Duyệt KHBD (Mục 8)",
            "Thẩm định KHBD theo hợp đồng (CV 5512, đối chiếu PPCT & các Phụ lục 1/2/3/4 ở Bước 2; Khung Năng lực số NLS là bắt buộc in đậm nghiêng, riêng AI dạy riêng không bắt buộc vào KHBD; tự khấu trừ bài nhiều tiết duyệt gối đầu, bắt lỗi font công thức & kiến thức Toán).",
            parent,
        )
        self.setMinimumWidth(620)
        now = datetime.now()
        self.thang_dot = QLineEdit(f"Tháng {now.month:02d}/{now.year}")
        self.nam_hoc = QLineEdit("2026 - 2027")

        # Khoảng tuần duyệt (tự gợi ý theo tháng hiện tại, có thể bỏ tick để AI tự tra từ Khung năm học)
        w_start, w_end = _suggest_week_range(now.month)
        week_wrap = QWidget()
        wl = QHBoxLayout(week_wrap)
        wl.setContentsMargins(0, 0, 0, 0)
        wl.setSpacing(8)
        self.chk_chi_dinh_tuan = QCheckBox("Chỉ định tuần:")
        self.chk_chi_dinh_tuan.setChecked(True)
        self.sp_tu_tuan = QSpinBox()
        self.sp_tu_tuan.setRange(1, 35)
        self.sp_tu_tuan.setPrefix("Từ tuần ")
        self.sp_tu_tuan.setValue(w_start)
        self.sp_den_tuan = QSpinBox()
        self.sp_den_tuan.setRange(1, 35)
        self.sp_den_tuan.setPrefix("Đến tuần ")
        self.sp_den_tuan.setValue(w_end)
        self.chk_chi_dinh_tuan.toggled.connect(self.sp_tu_tuan.setEnabled)
        self.chk_chi_dinh_tuan.toggled.connect(self.sp_den_tuan.setEnabled)
        wl.addWidget(self.chk_chi_dinh_tuan)
        wl.addWidget(self.sp_tu_tuan)
        wl.addWidget(self.sp_den_tuan)
        wl.addStretch(1)

        self.lich_ngoai_le = QLineEdit()
        self.lich_ngoai_le.setPlaceholderText("VD: Tuần 16 kiểm tra cuối HKI, nghỉ lễ 22/12... (để trống nếu không có)")

        # Biên bản / Sổ gối đầu đợt trước (tùy chọn)
        prev_wrap = QWidget()
        pl = QHBoxLayout(prev_wrap)
        pl.setContentsMargins(0, 0, 0, 0)
        pl.setSpacing(6)
        self.file_dot_truoc = QLineEdit()
        self.file_dot_truoc.setPlaceholderText("Tự động đọc so_theo_doi_goi_dau.json trong thư mục kết quả (hoặc chọn file đợt trước)")
        btn_prev = QPushButton("Chọn file...")
        btn_prev.clicked.connect(self._pick_prev_file)
        pl.addWidget(self.file_dot_truoc, 1)
        pl.addWidget(btn_prev)

        self.giao_vien = QLineEdit()
        self.giao_vien.setPlaceholderText("Để trống: tự duyệt tất cả giáo viên trong thư mục đầu vào")
        self.nguoi_duyet = QLineEdit("Hoàng Tấn Thiên")
        self.chk_dot_khoi_dau = QCheckBox(
            "Đợt khởi đầu (chưa có sổ tháng trước): bỏ qua lỗi thiếu tiết đầu đợt, chỉ ghi nhận để tính gối đầu từ tháng sau"
        )
        self.chk_dot_khoi_dau.setChecked(True)
        self.chk_3_nhom = QCheckBox("Xuất đủ 3 nhóm tệp (Biên bản tổ + Bản copy vnEdu/SMAS + Phiếu cá nhân từng GV)")
        self.chk_3_nhom.setChecked(True)

        self.form.addRow("Tháng / Đợt duyệt:", self.thang_dot)
        self.form.addRow("Năm học:", self.nam_hoc)
        self.form.addRow("Khoảng tuần duyệt:", week_wrap)
        self.form.addRow("Lịch thi / Nghỉ lễ:", self.lich_ngoai_le)
        self.form.addRow("Sổ gối đầu / BB đợt trước:", prev_wrap)
        self.form.addRow("Giáo viên (tùy chọn):", self.giao_vien)
        self.form.addRow("Tổ trưởng / Người duyệt:", self.nguoi_duyet)
        self.form.addRow("", self.chk_dot_khoi_dau)
        self.form.addRow("", self.chk_3_nhom)

    def _pick_prev_file(self) -> None:
        p, _ = QFileDialog.getOpenFileName(
            self,
            "Chọn Sổ theo dõi gối đầu (.json) hoặc Biên bản duyệt đợt trước (.docx / .md)",
            "",
            "Tài liệu đợt trước (*.json *.docx *.md *.pdf);;Tất cả (*.*)",
        )
        if p:
            self.file_dot_truoc.setText(p)

    def values(self) -> dict:
        tu_tuan = self.sp_tu_tuan.value()
        den_tuan = max(tu_tuan, self.sp_den_tuan.value())
        return {
            "thang_dot": self.thang_dot.text().strip(),
            "nam_hoc": self.nam_hoc.text().strip(),
            "chi_dinh_tuan": self.chk_chi_dinh_tuan.isChecked(),
            "tu_tuan": tu_tuan,
            "den_tuan": den_tuan,
            "lich_ngoai_le": self.lich_ngoai_le.text().strip(),
            "file_dot_truoc": self.file_dot_truoc.text().strip(),
            "dot_khoi_dau": self.chk_dot_khoi_dau.isChecked(),
            "giao_vien": self.giao_vien.text().strip(),
            "nguoi_duyet": self.nguoi_duyet.text().strip(),
            "xuat_3_nhom": self.chk_3_nhom.isChecked(),
        }
