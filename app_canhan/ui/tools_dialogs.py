"""Các hộp thoại Tiện ích Tổ chuyên môn & Giáo viên THCS:
1. Duyệt Hồ sơ Kiểm tra định kỳ (Đề cương + Ma trận & Đặc tả + Đề thi Chính thức / Dự phòng / Hòa nhập).
2. Lập Phiếu dự giờ 12 tiêu chí CV 5512.
3. Xây dựng Phụ lục 1, 2, 3 đầu năm học (tích hợp NLS / AI theo % hoặc số tiết — tương tự bản web).
4. Soi lỗi nhanh tệp Word (.docx) cục bộ (0 quota AI).
"""

from __future__ import annotations

from datetime import date, timedelta
import json
from pathlib import Path

from PySide6.QtCore import QDate, Qt, QUrl
from PySide6.QtGui import QColor, QDesktopServices
from PySide6.QtWebEngineCore import QWebEnginePage, QWebEngineProfile
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QDateEdit,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QFormLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from core.config import RUNTIME_DIR, TROLYTHIEN_DIR
from core.lich_bao_giang import (
    build_bao_giang_email_html,
    build_bao_giang_ics,
    export_bao_giang_csv,
    export_bao_giang_docx,
    generate_bao_giang_rows,
    import_table_file_to_pipe_text,
    load_lbg_config,
    parse_holidays_text,
    parse_ppct_text,
    parse_tkb_text,
    save_lbg_config,
    send_bao_giang_email,
)
from core.verifier import verify_output


def _path_row(
    parent: QWidget,
    initial: str,
    placeholder: str,
    allow_file: bool = True,
    allow_folder: bool = True,
    file_filter: str = "Tài liệu (*.docx *.pdf *.xlsx *.txt *.md);;Tất cả (*.*)",
) -> tuple[QWidget, QLineEdit]:
    wrap = QWidget(parent)
    hl = QHBoxLayout(wrap)
    hl.setContentsMargins(0, 0, 0, 0)
    hl.setSpacing(6)
    ed = QLineEdit(initial)
    ed.setPlaceholderText(placeholder)
    hl.addWidget(ed, 1)
    if allow_file:
        bf = QPushButton("File")
        bf.clicked.connect(lambda: _pick_file(parent, ed, file_filter))
        hl.addWidget(bf)
    if allow_folder:
        bd = QPushButton("Thư mục")
        bd.clicked.connect(lambda: _pick_dir(parent, ed))
        hl.addWidget(bd)
    return wrap, ed


def _pick_file(parent: QWidget, ed: QLineEdit, flt: str) -> None:
    p, _ = QFileDialog.getOpenFileName(parent, "Chọn tệp", ed.text().strip() or str(Path.home()), flt)
    if p:
        ed.setText(p)


def _pick_dir(parent: QWidget, ed: QLineEdit) -> None:
    d = QFileDialog.getExistingDirectory(parent, "Chọn thư mục", ed.text().strip() or str(Path.home()))
    if d:
        ed.setText(d)


class DuyetDeDialog(QDialog):
    """Duyệt Đề cương, Ma trận & Đặc tả, Đề thi (Chính thức / Dự phòng / Hòa nhập) đối chiếu PPCT."""

    def __init__(self, default_out: str, default_ppct: str = "", parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Duyệt Hồ sơ Kiểm tra định kỳ (Đề cương • Ma trận & Đặc tả • Đề thi)")
        self.setMinimumWidth(680)
        lay = QVBoxLayout(self)
        lay.setSpacing(10)

        hint = QLabel(
            "Thẩm định Đề cương, Ma trận & Bảng đặc tả và Bộ đề kiểm tra (Chính thức, Dự phòng, Hòa nhập): "
            "đối chiếu phạm vi kiến thức theo Phụ lục/PPCT và tự giải kiểm chứng 100% đáp án bằng Python."
        )
        hint.setWordWrap(True)
        hint.setStyleSheet("color: #475569; font-size: 13px;")
        lay.addWidget(hint)

        form = QFormLayout()
        form.setSpacing(8)
        self.cb_ky = QComboBox()
        self.cb_ky.setEditable(True)
        self.cb_ky.addItems([
            "Kiểm tra Giữa học kỳ I",
            "Kiểm tra Cuối học kỳ I",
            "Kiểm tra Giữa học kỳ II",
            "Kiểm tra Cuối học kỳ II",
        ])
        self.cb_scope = QComboBox()
        self.cb_scope.setEditable(True)
        self.cb_scope.addItems([
            "Trọn bộ (Đề cương + Ma trận & Đặc tả + Đề thi Chính thức / Dự phòng / Hòa nhập)",
            "Duyệt Đề cương ôn tập (đối chiếu PPCT & nội dung)",
            "Kiểm tra Ma trận & Bảng đặc tả (đối chiếu PPCT & CV 7991)",
            "Duyệt Bộ Đề thi (Chính thức, Dự phòng, Hòa nhập)",
        ])
        self.ed_mon = QLineEdit("Toán 8")
        w_in, self.ed_in = _path_row(self, "", "Chọn file hoặc thư mục chứa Đề cương / Ma trận / Đề thi...")
        w_ppct, self.ed_ppct = _path_row(
            self,
            default_ppct or str(TROLYTHIEN_DIR / "3_DUYET_GIAO_AN" / "Dau_vao"),
            "Chọn thư mục Phụ lục / PPCT đối chiếu phạm vi kiến thức...",
        )
        w_out, self.ed_out = _path_row(self, default_out, "Thư mục xuất Biên bản & Phiếu góp ý...", allow_file=False)
        self.ed_notes = QPlainTextEdit()
        self.ed_notes.setPlaceholderText("Ghi chú thêm (VD: Kiểm tra đến hết tuần 16, chú ý câu hình học...)...")
        self.ed_notes.setMaximumHeight(76)

        form.addRow("Kỳ kiểm tra:", self.cb_ky)
        form.addRow("Hạng mục cần duyệt:", self.cb_scope)
        form.addRow("Môn & Khối:", self.ed_mon)
        form.addRow("Hồ sơ kiểm tra đầu vào:", w_in)
        form.addRow("Thư mục Phụ lục / PPCT:", w_ppct)
        form.addRow("Thư mục xuất kết quả:", w_out)
        form.addRow("Ghi chú bổ sung:", self.ed_notes)
        lay.addLayout(form)

        btns = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        btns.button(QDialogButtonBox.StandardButton.Ok).setText("✓ Xác nhận & Duyệt")
        btns.button(QDialogButtonBox.StandardButton.Cancel).setText("Hủy")
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        lay.addWidget(btns)

    def values(self) -> dict:
        return {
            "ky_kiem_tra": self.cb_ky.currentText().strip(),
            "pham_vi_duyet": self.cb_scope.currentText().strip(),
            "mon_khoi": self.ed_mon.text().strip(),
            "input_path": self.ed_in.text().strip(),
            "ppct_dir": self.ed_ppct.text().strip(),
            "output_dir": self.ed_out.text().strip(),
            "notes": self.ed_notes.toPlainText().strip(),
        }


class PhieuDuGioDialog(QDialog):
    """Lập Phiếu dự giờ & Đánh giá tiết dạy theo 12 tiêu chí CV 5512."""

    def __init__(self, default_out: str, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Lập Phiếu dự giờ & Đánh giá tiết dạy (12 tiêu chí CV 5512)")
        self.setMinimumWidth(640)
        lay = QVBoxLayout(self)
        lay.setSpacing(10)

        hint = QLabel(
            "Nạp ghi chép dự giờ / file giáo án / bản bóc ghi âm tiết dạy → AI xuất Phiếu dự giờ hoàn chỉnh "
            "đủ 12 tiêu chí Công văn 5512 kèm phân tích hoạt động học sinh và xếp loại (.docx)."
        )
        hint.setWordWrap(True)
        hint.setStyleSheet("color: #475569; font-size: 13px;")
        lay.addWidget(hint)

        form = QFormLayout()
        form.setSpacing(8)
        self.ed_gv = QLineEdit()
        self.ed_gv.setPlaceholderText("VD: Cô Lê Thị Bình")
        self.ed_mon_lop = QLineEdit("Toán 8")
        self.ed_bai = QLineEdit()
        self.ed_bai.setPlaceholderText("VD: Bài 15. Định lí Thalès trong tam giác")
        self.ed_ngay = QLineEdit()
        self.ed_ngay.setPlaceholderText("VD: 26/12/2026 (Tiết 2)")
        w_in, self.ed_in = _path_row(self, "", "Tệp giáo án / ghi chép / bản bóc ghi âm (tùy chọn)...")
        w_out, self.ed_out = _path_row(self, default_out, "Thư mục lưu Phiếu dự giờ...", allow_file=False)
        self.ed_notes = QPlainTextEdit()
        self.ed_notes.setPlaceholderText("Dán nhanh ghi chép diễn biến giờ dạy, ưu điểm, điểm cần góp ý...")
        self.ed_notes.setMaximumHeight(96)

        form.addRow("Giáo viên dạy:", self.ed_gv)
        form.addRow("Môn & Lớp:", self.ed_mon_lop)
        form.addRow("Tên bài dạy:", self.ed_bai)
        form.addRow("Ngày dự giờ:", self.ed_ngay)
        form.addRow("Tài liệu đính kèm:", w_in)
        form.addRow("Thư mục xuất:", w_out)
        form.addRow("Ghi chép dự giờ:", self.ed_notes)
        lay.addLayout(form)

        btns = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        btns.button(QDialogButtonBox.StandardButton.Ok).setText("✓ Xác nhận & Tạo phiếu")
        btns.button(QDialogButtonBox.StandardButton.Cancel).setText("Hủy")
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        lay.addWidget(btns)

    def values(self) -> dict:
        return {
            "giao_vien_day": self.ed_gv.text().strip(),
            "mon_lop": self.ed_mon_lop.text().strip(),
            "ten_bai": self.ed_bai.text().strip(),
            "ngay_du": self.ed_ngay.text().strip(),
            "input_path": self.ed_in.text().strip(),
            "output_dir": self.ed_out.text().strip(),
            "notes": self.ed_notes.toPlainText().strip(),
        }


class PhuLuc123Dialog(QDialog):
    """Xây dựng Phụ lục 1, 2, 3 đầu năm học (tích hợp NLS / AI theo % hoặc số tiết — tương tự bản web)."""

    def __init__(self, default_out: str, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Xây dựng Phụ lục 1, 2, 3 đầu năm học (CV 5512 — tương tự bản Web)")
        self.setMinimumWidth(700)
        lay = QVBoxLayout(self)
        lay.setSpacing(10)

        hint = QLabel(
            "Xây dựng Phụ lục Kế hoạch giáo dục theo CV 5512 (bộ sách Kết nối tri thức với cuộc sống). "
            "Tùy chọn tích hợp Khung Năng lực số (NLS) và Khung Trí tuệ nhân tạo (AI) theo tỉ lệ % hoặc số tiết cụ thể."
        )
        hint.setWordWrap(True)
        hint.setStyleSheet("color: #475569; font-size: 13px;")
        lay.addWidget(hint)

        form = QFormLayout()
        form.setSpacing(8)
        self.cb_loai = QComboBox()
        self.cb_loai.addItems([
            "Trọn bộ Phụ lục 1, 2, 3 (CV 5512)",
            "Phụ lục 1 — Kế hoạch dạy học của Tổ chuyên môn",
            "Phụ lục 2 — Kế hoạch tổ chức các hoạt động giáo dục",
            "Phụ lục 3 — Kế hoạch giáo dục của giáo viên",
        ])
        self.ed_mon_lop = QLineEdit("Toán 8")
        self.ed_nam = QLineEdit("2026 - 2027")
        w_in, self.ed_in = _path_row(self, "", "Tệp PPCT gốc (.docx/.xlsx/.pdf) nếu có (để trống: lập theo CTGDPT 2018)...")
        w_out, self.ed_out = _path_row(self, default_out, "Thư mục lưu Phụ lục...", allow_file=False)

        # Hàng cấu hình NLS (Checkbox + Chế độ % / Số tiết + Giá trị)
        nls_w = QWidget()
        nl = QHBoxLayout(nls_w)
        nl.setContentsMargins(0, 0, 0, 0)
        nl.setSpacing(8)
        self.chk_nls = QCheckBox("Tích hợp Năng lực số (NLS)")
        self.chk_nls.setChecked(True)
        self.cb_nls_mode = QComboBox()
        self.cb_nls_mode.addItem("Theo tỉ lệ (%)", "pct")
        self.cb_nls_mode.addItem("Theo số tiết", "periods")
        self.sp_nls_val = QSpinBox()
        self.sp_nls_val.setRange(1, 200)
        self.sp_nls_val.setValue(30)
        self.sp_nls_val.setSuffix(" %")
        self.cb_nls_mode.currentIndexChanged.connect(self._sync_nls_unit)
        self.chk_nls.toggled.connect(self.cb_nls_mode.setEnabled)
        self.chk_nls.toggled.connect(self.sp_nls_val.setEnabled)
        nl.addWidget(self.chk_nls)
        nl.addWidget(self.cb_nls_mode)
        nl.addWidget(self.sp_nls_val)
        nl.addStretch(1)

        # Hàng cấu hình AI (Checkbox + Chế độ % / Số tiết + Giá trị)
        ai_w = QWidget()
        al = QHBoxLayout(ai_w)
        al.setContentsMargins(0, 0, 0, 0)
        al.setSpacing(8)
        self.chk_ai = QCheckBox("Tích hợp Trí tuệ nhân tạo (AI)")
        self.chk_ai.setChecked(False)
        self.cb_ai_mode = QComboBox()
        self.cb_ai_mode.addItem("Theo tỉ lệ (%)", "pct")
        self.cb_ai_mode.addItem("Theo số tiết", "periods")
        self.cb_ai_mode.setEnabled(False)
        self.sp_ai_val = QSpinBox()
        self.sp_ai_val.setRange(1, 200)
        self.sp_ai_val.setValue(15)
        self.sp_ai_val.setSuffix(" %")
        self.sp_ai_val.setEnabled(False)
        self.cb_ai_mode.currentIndexChanged.connect(self._sync_ai_unit)
        self.chk_ai.toggled.connect(self.cb_ai_mode.setEnabled)
        self.chk_ai.toggled.connect(self.sp_ai_val.setEnabled)
        al.addWidget(self.chk_ai)
        al.addWidget(self.cb_ai_mode)
        al.addWidget(self.sp_ai_val)
        al.addStretch(1)

        # Tùy chọn thêm
        opt_w = QWidget()
        ol = QHBoxLayout(opt_w)
        ol.setContentsMargins(0, 0, 0, 0)
        ol.setSpacing(14)
        self.chk_inc = QCheckBox("Lưu ý giáo dục hòa nhập (HS khuyết tật)")
        self.chk_clil = QCheckBox("Thuật ngữ Tiếng Anh (CLIL)")
        ol.addWidget(self.chk_inc)
        ol.addWidget(self.chk_clil)
        ol.addStretch(1)

        self.ed_notes = QPlainTextEdit()
        self.ed_notes.setPlaceholderText("Yêu cầu bổ sung (VD: Phân bổ NLS tập trung vào các bài Thực hành, Dự án...)...")
        self.ed_notes.setMaximumHeight(72)

        form.addRow("Loại phụ lục:", self.cb_loai)
        form.addRow("Môn && Khối lớp:", self.ed_mon_lop)
        form.addRow("Năm học:", self.ed_nam)
        form.addRow("Khung Năng lực số:", nls_w)
        form.addRow("Khung Trí tuệ nhân tạo:", ai_w)
        form.addRow("Tùy chọn bổ sung:", opt_w)
        form.addRow("File PPCT nguồn (tùy chọn):", w_in)
        form.addRow("Thư mục xuất:", w_out)
        form.addRow("Ghi chú thêm:", self.ed_notes)
        lay.addLayout(form)

        btns = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        btns.button(QDialogButtonBox.StandardButton.Ok).setText("✓ Xác nhận && Xây dựng")
        btns.button(QDialogButtonBox.StandardButton.Cancel).setText("Hủy")
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        lay.addWidget(btns)

    def _sync_nls_unit(self) -> None:
        is_pct = self.cb_nls_mode.currentData() == "pct"
        self.sp_nls_val.setRange(1, 100 if is_pct else 200)
        self.sp_nls_val.setSuffix(" %" if is_pct else " tiết")

    def _sync_ai_unit(self) -> None:
        is_pct = self.cb_ai_mode.currentData() == "pct"
        self.sp_ai_val.setRange(1, 100 if is_pct else 200)
        self.sp_ai_val.setSuffix(" %" if is_pct else " tiết")

    def values(self) -> dict:
        return {
            "loai_phu_luc": self.cb_loai.currentText().strip(),
            "mon_lop": self.ed_mon_lop.text().strip(),
            "nam_hoc": self.ed_nam.text().strip(),
            "nls_enabled": self.chk_nls.isChecked(),
            "nls_mode": self.cb_nls_mode.currentData() or "pct",
            "nls_value": self.sp_nls_val.value(),
            "ai_enabled": self.chk_ai.isChecked(),
            "ai_mode": self.cb_ai_mode.currentData() or "pct",
            "ai_value": self.sp_ai_val.value(),
            "inclusive": self.chk_inc.isChecked(),
            "clil": self.chk_clil.isChecked(),
            "input_path": self.ed_in.text().strip(),
            "output_dir": self.ed_out.text().strip(),
            "notes": self.ed_notes.toPlainText().strip(),
        }


class SoiLoiDocxDialog(QDialog):
    """Soi lỗi nhanh tệp Word (.docx) cục bộ (0 quota AI, kiểm tra Hard Gate tức thì)."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Soi lỗi nhanh tệp Word (.docx) cục bộ — 0 quota AI")
        self.setMinimumSize(640, 440)
        lay = QVBoxLayout(self)
        lay.setSpacing(10)

        hint = QLabel(
            "Chọn 1 tệp Word (.docx) bất kỳ (KHBD, Báo cáo KTNB, Biên bản họp tổ...) để quét lỗi kỹ thuật tức thì: "
            "công thức gõ tay chưa chuyển OMML, lọt Markdown (**/***), ký hiệu cung/góc, chính quyền 2 cấp, hình ảnh nhúng..."
        )
        hint.setWordWrap(True)
        hint.setStyleSheet("color: #475569; font-size: 13px;")
        lay.addWidget(hint)

        r1 = QHBoxLayout()
        w_in, self.ed_in = _path_row(
            self, "", "Chọn tệp .docx cần soi lỗi...", allow_file=True, allow_folder=False, file_filter="Microsoft Word (*.docx)"
        )
        self.cb_kind = QComboBox()
        self.cb_kind.addItem("Kế hoạch bài dạy (KHBD)", "khbd")
        self.cb_kind.addItem("Báo cáo / KTNB (NĐ 30)", "ktnb")
        self.cb_kind.addItem("Biên bản họp tổ", "bienban")
        btn_scan = QPushButton("🔍 Soi lỗi ngay")
        btn_scan.setObjectName("primaryButton")
        btn_scan.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_scan.clicked.connect(self._scan)
        r1.addWidget(w_in, 1)
        r1.addWidget(self.cb_kind)
        r1.addWidget(btn_scan)
        lay.addLayout(r1)

        self.out_view = QPlainTextEdit()
        self.out_view.setReadOnly(True)
        self.out_view.setPlaceholderText("Kết quả quét lỗi sẽ hiển thị tại đây...")
        lay.addWidget(self.out_view, 1)

        btn_close = QPushButton("Đóng")
        btn_close.clicked.connect(self.accept)
        row_b = QHBoxLayout()
        row_b.addStretch(1)
        row_b.addWidget(btn_close)
        lay.addLayout(row_b)

    def _scan(self) -> None:
        p = Path(self.ed_in.text().strip())
        if not p.is_file():
            self.out_view.setPlainText("❌ Vui lòng chọn một tệp .docx hợp lệ.")
            return
        kind = self.cb_kind.currentData() or "khbd"
        rep = verify_output(str(p), kind)
        lines = [
            f"Tệp kiểm tra: {p.name}",
            f"Kết luận: {'✅ ĐẠT CHUẨN' if rep.passed else '❌ CẦN CHỈNH SỬA'} — {rep.summary}",
            "",
        ]
        if rep.errors:
            lines.append(f"🔴 LỖI BẮT BUỘC SỬA ({len(rep.errors)}):")
            for e in rep.errors:
                lines.append(f"  - {e}")
            lines.append("")
        if rep.warnings:
            lines.append(f"🟡 LƯU Ý / CẢNH BÁO ({len(rep.warnings)}):")
            for w in rep.warnings:
                lines.append(f"  - {w}")
        if not rep.errors and not rep.warnings:
            lines.append("✨ Không phát hiện lỗi kỹ thuật nào!")
        self.out_view.setPlainText("\n".join(lines))


class LichBaoGiangDialog(QDialog):
    """Lịch báo giảng cá nhân (TKB + PPCT + Ngày nghỉ tự dồn tiết) & Gửi Email trực tiếp (0 quota AI)."""

    def __init__(self, default_out_dir: str, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Lịch báo giảng & Gửi Email (Chế độ Offline)")
        self.setMinimumSize(1020, 640)
        self.resize(1120, 700)
        self.cfg = load_lbg_config()
        self.default_out_dir = default_out_dir
        self._current_rows: list[dict] = []
        self._last_docx: Path | None = None

        lay = QVBoxLayout(self)
        lay.setContentsMargins(14, 12, 14, 12)
        lay.setSpacing(10)

        hint = QLabel(
            "Tự ghép Thời khóa biểu (TKB) với Phân phối chương trình (PPCT) — ngày nghỉ lễ KHÔNG tiêu thụ tiết PPCT, "
            "lịch tự động dồn sang tiết dạy thực tế kế tiếp. Hỗ trợ xuất Word (.docx), Excel (.csv), Google Calendar (.ics) và gửi trực tiếp qua Gmail."
        )
        hint.setWordWrap(True)
        hint.setStyleSheet("color: #475569; font-size: 13px;")
        lay.addWidget(hint)

        self.tabs = QTabWidget()
        lay.addWidget(self.tabs, 1)

        # ---- TAB 1: XEM LỊCH & XUẤT / GỬI EMAIL ----
        tab_view = QWidget()
        vl = QVBoxLayout(tab_view)
        vl.setSpacing(8)

        bar = QHBoxLayout()
        bar.setSpacing(8)

        bar.addWidget(QLabel("Từ ngày:"))
        self.dt_from = QDateEdit()
        self.dt_from.setCalendarPopup(True)
        self.dt_from.setDisplayFormat("dd/MM/yyyy")
        today = date.today()
        mon = today - timedelta(days=today.weekday())
        sun = mon + timedelta(days=6)
        self.dt_from.setDate(QDate(mon.year, mon.month, mon.day))
        bar.addWidget(self.dt_from)

        bar.addWidget(QLabel("Đến ngày:"))
        self.dt_to = QDateEdit()
        self.dt_to.setCalendarPopup(True)
        self.dt_to.setDisplayFormat("dd/MM/yyyy")
        self.dt_to.setDate(QDate(sun.year, sun.month, sun.day))
        bar.addWidget(self.dt_to)

        btn_this_week = QPushButton("Tuần này")
        btn_this_week.clicked.connect(lambda: self._set_range_week(0))
        btn_next_week = QPushButton("Tuần tới")
        btn_next_week.clicked.connect(lambda: self._set_range_week(1))
        btn_this_month = QPushButton("Cả tháng này")
        btn_this_month.clicked.connect(self._set_range_month)
        btn_gen = QPushButton("🔄 Tạo bảng lịch")
        btn_gen.setObjectName("primaryButton")
        btn_gen.clicked.connect(self._refresh_table)

        bar.addWidget(btn_this_week)
        bar.addWidget(btn_next_week)
        bar.addWidget(btn_this_month)
        bar.addStretch(1)
        bar.addWidget(btn_gen)
        vl.addLayout(bar)

        self.tbl = QTableWidget(0, 9)
        self.tbl.setHorizontalHeaderLabels(
            ["Tuần", "Thứ", "Ngày", "Buổi", "Tiết", "Lớp", "Môn", "Tiết PPCT", "Tên bài dạy / Ghi chú"]
        )
        self.tbl.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        self.tbl.horizontalHeader().setSectionResizeMode(8, QHeaderView.ResizeMode.Stretch)
        self.tbl.setAlternatingRowColors(True)
        self.tbl.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        vl.addWidget(self.tbl, 1)

        out_row = QHBoxLayout()
        out_row.addWidget(QLabel("Thư mục xuất:"))
        w_out, self.ed_out = _path_row(self, default_out_dir, "Chọn thư mục lưu file...", allow_file=False, allow_folder=True)
        out_row.addWidget(w_out, 1)

        out_row.addWidget(QLabel("Lịch .ics:"))
        self.cb_ics_mode = QComboBox()
        self.cb_ics_mode.addItem("Cả ngày (không gán giờ)", "allday")
        self.cb_ics_mode.addItem("Kèm khung giờ tiết học", "timed")
        idx_m = self.cb_ics_mode.findData(self.cfg.get("ics_mode", "allday"))
        if idx_m >= 0:
            self.cb_ics_mode.setCurrentIndex(idx_m)
        out_row.addWidget(self.cb_ics_mode)
        vl.addLayout(out_row)

        act_row = QHBoxLayout()
        btn_export = QPushButton("💾 Xuất Word (.docx) + Excel (.csv) + Lịch (.ics)")
        btn_export.setObjectName("successButton")
        btn_export.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_export.clicked.connect(self._on_export_all)

        btn_send_mail = QPushButton("📧 Gửi Email Lịch báo giảng ngay")
        btn_send_mail.setObjectName("primaryButton")
        btn_send_mail.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_send_mail.clicked.connect(self._on_send_email)

        self.btn_open_docx = QPushButton("Mở file Word")
        self.btn_open_docx.setEnabled(False)
        self.btn_open_docx.clicked.connect(
            lambda: self._last_docx and QDesktopServices.openUrl(QUrl.fromLocalFile(str(self._last_docx)))
        )

        act_row.addWidget(btn_export)
        act_row.addWidget(btn_send_mail)
        act_row.addWidget(self.btn_open_docx)
        act_row.addStretch(1)
        vl.addLayout(act_row)

        self.lbl_status = QLabel("")
        self.lbl_status.setWordWrap(True)
        self.lbl_status.setStyleSheet("font-size: 13px; font-weight: 600; color: #047857;")
        vl.addWidget(self.lbl_status)

        self.tabs.addTab(tab_view, "📅 Xem && Xuất / Gửi Email")

        # ---- TAB 2: CÀI ĐẶT TKB, PPCT, NGÀY NGHỈ & GMAIL SMTP ----
        tab_cfg = QWidget()
        cl = QVBoxLayout(tab_cfg)
        cl.setSpacing(8)

        top_cfg = QHBoxLayout()
        top_cfg.addWidget(QLabel("Giáo viên:"))
        self.ed_gv = QLineEdit(self.cfg.get("teacher_name", ""))
        top_cfg.addWidget(self.ed_gv, 1)

        top_cfg.addWidget(QLabel("Ngày bắt đầu Tuần 1:"))
        self.dt_start = QDateEdit()
        self.dt_start.setCalendarPopup(True)
        self.dt_start.setDisplayFormat("dd/MM/yyyy")
        try:
            sd = date.fromisoformat(str(self.cfg.get("start_date", "")))
        except ValueError:
            sd = date(date.today().year, 9, 7)
        self.dt_start.setDate(QDate(sd.year, sd.month, sd.day))
        top_cfg.addWidget(self.dt_start)
        cl.addLayout(top_cfg)

        editors_row = QHBoxLayout()
        editors_row.setSpacing(10)

        # Cột TKB
        col_tkb = QVBoxLayout()
        r_tkb = QHBoxLayout()
        r_tkb.addWidget(QLabel("1. Thời khóa biểu (Thứ | Buổi | Tiết | Lớp | Môn):"))
        btn_imp_tkb = QPushButton("Nạp file...")
        btn_imp_tkb.clicked.connect(lambda: self._import_into(self.ed_tkb, "Chọn file TKB (.xlsx/.csv/.docx/.txt)"))
        r_tkb.addWidget(btn_imp_tkb)
        col_tkb.addLayout(r_tkb)
        self.ed_tkb = QPlainTextEdit(self.cfg.get("tkb_text", ""))
        col_tkb.addWidget(self.ed_tkb, 1)
        editors_row.addLayout(col_tkb, 1)

        # Cột PPCT
        col_ppct = QVBoxLayout()
        r_ppct = QHBoxLayout()
        r_ppct.addWidget(QLabel("2. PPCT (Lớp/Khối | Môn | Tiết | Tên bài):"))
        btn_imp_ppct = QPushButton("Nạp file...")
        btn_imp_ppct.clicked.connect(lambda: self._import_into(self.ed_ppct, "Chọn file PPCT (.xlsx/.csv/.docx/.txt)"))
        r_ppct.addWidget(btn_imp_ppct)
        col_ppct.addLayout(r_ppct)
        self.ed_ppct = QPlainTextEdit(self.cfg.get("ppct_text", ""))
        col_ppct.addWidget(self.ed_ppct, 1)
        editors_row.addLayout(col_ppct, 1)

        cl.addLayout(editors_row, 2)

        # Ngày nghỉ + Cấu hình Gmail SMTP
        bot_row = QHBoxLayout()
        bot_row.setSpacing(10)

        col_hol = QVBoxLayout()
        col_hol.addWidget(QLabel("3. Ngày nghỉ lễ / ngoại lệ (YYYY-MM-DD | Lý do — tự dồn tiết):"))
        self.ed_hol = QPlainTextEdit(self.cfg.get("holidays_text", ""))
        self.ed_hol.setMaximumHeight(115)
        col_hol.addWidget(self.ed_hol)
        bot_row.addLayout(col_hol, 1)

        col_mail = QFormLayout()
        self.ed_gmail_from = QLineEdit(self.cfg.get("gmail_from", ""))
        self.ed_gmail_from.setPlaceholderText("VD: hoangthiencm@gmail.com")
        self.ed_gmail_pw = QLineEdit(self.cfg.get("gmail_app_password", ""))
        self.ed_gmail_pw.setEchoMode(QLineEdit.EchoMode.Password)
        self.ed_gmail_pw.setPlaceholderText("App Password 16 ký tự của Google")
        self.ed_recipients = QLineEdit(self.cfg.get("recipients", ""))
        self.ed_recipients.setPlaceholderText("Để trống = gửi về chính Gmail gửi; nhiều email cách nhau dấu phẩy")
        col_mail.addRow("4. Gmail gửi:", self.ed_gmail_from)
        col_mail.addRow("App Password:", self.ed_gmail_pw)
        col_mail.addRow("Email nhận:", self.ed_recipients)
        bot_row.addLayout(col_mail, 1)

        cl.addLayout(bot_row)

        save_row = QHBoxLayout()
        btn_save_cfg = QPushButton("💾 Lưu cài đặt && Cập nhật bảng lịch")
        btn_save_cfg.setObjectName("primaryButton")
        btn_save_cfg.clicked.connect(self._on_save_cfg)
        save_row.addStretch(1)
        save_row.addWidget(btn_save_cfg)
        cl.addLayout(save_row)

        self.tabs.addTab(tab_cfg, "⚙ Cài đặt TKB • PPCT • Ngày nghỉ • Gmail")

        # Nút đóng chung
        foot = QHBoxLayout()
        foot.addStretch(1)
        btn_close = QPushButton("Đóng")
        btn_close.clicked.connect(self.accept)
        foot.addWidget(btn_close)
        lay.addLayout(foot)

        self._refresh_table()

    def _qdate_to_date(self, qd: QDate) -> date:
        return date(qd.year(), qd.month(), qd.day())

    def _set_range_week(self, offset_weeks: int) -> None:
        today = date.today() + timedelta(days=7 * offset_weeks)
        mon = today - timedelta(days=today.weekday())
        sun = mon + timedelta(days=6)
        self.dt_from.setDate(QDate(mon.year, mon.month, mon.day))
        self.dt_to.setDate(QDate(sun.year, sun.month, sun.day))
        self._refresh_table()

    def _set_range_month(self) -> None:
        today = date.today()
        first = date(today.year, today.month, 1)
        nxt = date(today.year + (1 if today.month == 12 else 0), (today.month % 12) + 1, 1)
        last = nxt - timedelta(days=1)
        self.dt_from.setDate(QDate(first.year, first.month, first.day))
        self.dt_to.setDate(QDate(last.year, last.month, last.day))
        self._refresh_table()

    def _import_into(self, editor: QPlainTextEdit, title: str) -> None:
        p, _ = QFileDialog.getOpenFileName(
            self, title, "", "Bảng & Tài liệu (*.xlsx *.csv *.docx *.txt);;Tất cả (*.*)"
        )
        if not p:
            return
        ok, content = import_table_file_to_pipe_text(Path(p))
        if ok:
            editor.setPlainText(content)
            QMessageBox.information(self, "Đã nạp tệp", f"Đã nạp nội dung từ:\n{Path(p).name}\n\nThầy kiểm tra nhanh rồi bấm «Lưu cài đặt».")
        else:
            QMessageBox.warning(self, "Lỗi đọc tệp", content)

    def _collect_cfg(self) -> dict:
        cfg = dict(self.cfg)
        cfg["teacher_name"] = self.ed_gv.text().strip() or cfg.get("teacher_name", "")
        cfg["start_date"] = self._qdate_to_date(self.dt_start.date()).isoformat()
        cfg["ics_mode"] = self.cb_ics_mode.currentData() or "allday"
        cfg["tkb_text"] = self.ed_tkb.toPlainText()
        cfg["ppct_text"] = self.ed_ppct.toPlainText()
        cfg["holidays_text"] = self.ed_hol.toPlainText()
        cfg["gmail_from"] = self.ed_gmail_from.text().strip()
        cfg["gmail_app_password"] = self.ed_gmail_pw.text().strip()
        cfg["recipients"] = self.ed_recipients.text().strip()
        return cfg

    def _on_save_cfg(self) -> None:
        self.cfg = self._collect_cfg()
        save_lbg_config(self.cfg)
        self._refresh_table()
        self.tabs.setCurrentIndex(0)
        self.lbl_status.setText("✓ Đã lưu cấu hình TKB, PPCT, Ngày nghỉ & Gmail và cập nhật lại Lịch báo giảng.")

    def _refresh_table(self) -> None:
        cfg = self._collect_cfg()
        sd = self._qdate_to_date(self.dt_start.date())
        d1 = self._qdate_to_date(self.dt_from.date())
        d2 = self._qdate_to_date(self.dt_to.date())
        tkb = parse_tkb_text(cfg["tkb_text"])
        ppct = parse_ppct_text(cfg["ppct_text"])
        hols = parse_holidays_text(cfg["holidays_text"])
        rows = generate_bao_giang_rows(sd, d1, d2, tkb, ppct, hols)
        self._current_rows = rows

        self.tbl.setRowCount(len(rows))
        for i, r in enumerate(rows):
            vals = [
                f"T{r['week']}", r["thu_label"], r["date_str"], r["buoi"],
                str(r["tiet"]), r["lop"], r["mon"], str(r["tiet_ppct"]),
                r["ten_bai"] + (f" ({r['ghi_chu']})" if r["ghi_chu"] else ""),
            ]
            for j, v in enumerate(vals):
                item = QTableWidgetItem(v)
                if j < 8:
                    item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                if r.get("is_holiday"):
                    item.setBackground(QColor("#fef2f2"))
                    item.setForeground(QColor("#b91c1c"))
                self.tbl.setItem(i, j, item)

        self.lbl_status.setText(
            f"Hiển thị {len(rows)} tiết báo giảng từ {d1.strftime('%d/%m/%Y')} đến {d2.strftime('%d/%m/%Y')}."
            if rows
            else "Chưa có tiết nào trong khoảng ngày đã chọn (kiểm tra lại TKB và Ngày bắt đầu Tuần 1 ở tab Cài đặt)."
        )

    def _on_export_all(self) -> tuple[Path, Path, Path] | None:
        self._refresh_table()
        if not self._current_rows:
            QMessageBox.warning(self, "Chưa có dữ liệu", "Không có tiết báo giảng nào trong khoảng ngày đã chọn.")
            return None
        out_dir = Path(self.ed_out.text().strip() or self.default_out_dir)
        d1 = self._qdate_to_date(self.dt_from.date())
        d2 = self._qdate_to_date(self.dt_to.date())
        stem = f"Lich_Bao_Giang_{d1.strftime('%Y%m%d')}_{d2.strftime('%Y%m%d')}"
        cfg = self._collect_cfg()
        save_lbg_config(cfg)

        p_docx = export_bao_giang_docx(self._current_rows, out_dir / f"{stem}.docx", cfg, d1, d2)
        p_csv = export_bao_giang_csv(self._current_rows, out_dir / f"{stem}.csv")
        ics_txt = build_bao_giang_ics(self._current_rows, cfg, cfg.get("ics_mode", "allday"))
        p_ics = out_dir / f"{stem}.ics"
        p_ics.write_text(ics_txt, encoding="utf-8")

        self._last_docx = p_docx
        self.btn_open_docx.setEnabled(True)
        self.lbl_status.setText(f"✓ Đã xuất đủ 3 tệp tại {out_dir}: {p_docx.name}, {p_csv.name}, {p_ics.name}")
        return p_docx, p_csv, p_ics

    def _on_send_email(self) -> None:
        exported = self._on_export_all()
        if not exported:
            return
        p_docx, _p_csv, p_ics = exported
        cfg = self._collect_cfg()
        if not cfg.get("gmail_from") or len(cfg.get("gmail_app_password", "").replace(" ", "")) < 16:
            QMessageBox.information(
                self,
                "Cần cấu hình Gmail SMTP",
                "Thầy vui lòng sang tab «⚙ Cài đặt TKB • PPCT • Ngày nghỉ • Gmail» nhập Gmail gửi và App Password (16 ký tự) rồi bấm gửi lại.",
            )
            self.tabs.setCurrentIndex(1)
            return

        d1 = self._qdate_to_date(self.dt_from.date())
        d2 = self._qdate_to_date(self.dt_to.date())
        subject = f"Lịch báo giảng ({d1.strftime('%d/%m/%Y')} - {d2.strftime('%d/%m/%Y')}) — {cfg.get('teacher_name', '')}"
        plain = "\n".join(
            f"T{r['week']} | {r['thu_label']} {r['date_str']} | {r['buoi']} T{r['tiet']} | {r['lop']} {r['mon']} | PPCT {r['tiet_ppct']}: {r['ten_bai']}"
            for r in self._current_rows
        )
        html_body = build_bao_giang_email_html(self._current_rows, cfg, d1, d2)
        ics_txt = p_ics.read_text(encoding="utf-8")

        ok, msg = send_bao_giang_email(
            gmail_from=cfg["gmail_from"],
            gmail_app_password=cfg["gmail_app_password"],
            recipients_raw=cfg.get("recipients") or cfg["gmail_from"],
            subject=subject,
            plain_body=plain,
            html_body=html_body,
            docx_path=p_docx,
            ics_text=ics_txt,
        )
        if ok:
            self.lbl_status.setText(f"✓ {msg}")
            QMessageBox.information(self, "Gửi Email thành công", msg)
        else:
            self.lbl_status.setText(f"❌ {msg}")
            QMessageBox.warning(self, "Không gửi được Email", msg)


_SHARED_WEB_PROFILE: QWebEngineProfile | None = None
_WEB_CRED_PATH = RUNTIME_DIR / "web_account.json"


def _get_shared_web_profile() -> QWebEngineProfile:
    """Dùng chung 1 QWebEngineProfile bền vững suốt phiên App để giữ cookie & localStorage."""
    global _SHARED_WEB_PROFILE
    if _SHARED_WEB_PROFILE is None:
        prof_dir = RUNTIME_DIR / "web_profile"
        cache_dir = RUNTIME_DIR / "web_cache"
        prof_dir.mkdir(parents=True, exist_ok=True)
        cache_dir.mkdir(parents=True, exist_ok=True)
        app = QApplication.instance()
        prof = QWebEngineProfile("TroLyHoangThienWeb", app)
        prof.setPersistentStoragePath(str(prof_dir))
        prof.setCachePath(str(cache_dir))
        prof.setPersistentCookiesPolicy(QWebEngineProfile.PersistentCookiesPolicy.ForcePersistentCookies)
        _SHARED_WEB_PROFILE = prof
    return _SHARED_WEB_PROFILE


def _load_web_cred() -> dict:
    if _WEB_CRED_PATH.is_file():
        try:
            d = json.loads(_WEB_CRED_PATH.read_text(encoding="utf-8"))
            if isinstance(d, dict):
                return d
        except (OSError, json.JSONDecodeError):
            pass
    return {"username": "", "password": "", "auto_login": True}


def _save_web_cred(username: str, password: str, auto_login: bool = True) -> None:
    RUNTIME_DIR.mkdir(parents=True, exist_ok=True)
    _WEB_CRED_PATH.write_text(
        json.dumps({"username": username, "password": password, "auto_login": bool(auto_login)}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


class PhanCongWebDialog(QDialog):
    """Nhúng trực tiếp trang Phân công chuyên môn & Lịch báo giảng (hoangthiencm.id.vn) vào App — đồng bộ 2 chiều tức thì."""

    WEB_PAGES: list[tuple[str, str]] = [
        ("📅 Phân công CM && Lịch báo giảng", "https://hoangthiencm.id.vn/phancongtochuyenmon.html"),
        ("🏠 Trang chủ Web", "https://hoangthiencm.id.vn/"),
    ]

    def __init__(self, default_out_dir: str, initial_url: str = "", parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Phân công Chuyên môn & Lịch báo giảng — Đồng bộ Web 2 chiều (hoangthiencm.id.vn)")
        self.setWindowFlags(
            self.windowFlags()
            | Qt.WindowType.WindowMinMaxButtonsHint
            | Qt.WindowType.WindowSystemMenuHint
        )
        # Nền đục hoàn toàn để chống nháy khi kết hợp theme Aurora Glass (trong suốt) + QWebEngineView
        self.setStyleSheet("QDialog { background: #f8fafc; }")
        self.setMinimumSize(1080, 680)
        self.resize(1320, 840)
        self.default_out_dir = default_out_dir or str(Path.home() / "Downloads")
        self._last_download_path = ""
        self._auto_login_attempted = False

        lay = QVBoxLayout(self)
        lay.setContentsMargins(8, 8, 8, 8)
        lay.setSpacing(6)

        # Thanh điều hướng gọn phía trên
        nav = QHBoxLayout()
        nav.setSpacing(6)

        btn_back = QPushButton("◀ Quay lại")
        btn_back.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_reload = QPushButton("🔄 Tải lại")
        btn_reload.setCursor(Qt.CursorShape.PointingHandCursor)
        nav.addWidget(btn_back)
        nav.addWidget(btn_reload)

        for label, url in self.WEB_PAGES:
            b = QPushButton(label)
            b.setObjectName("softButton")
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.clicked.connect(lambda _chk=False, u=url: self.web.setUrl(QUrl(u)))
            nav.addWidget(b)

        btn_cred = QPushButton("🔑 Lưu tài khoản Web")
        btn_cred.setObjectName("softButton")
        btn_cred.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_cred.setToolTip("Lưu Username & Mật khẩu web hoangthiencm.id.vn để tự động điền và đăng nhập")
        btn_cred.clicked.connect(self._open_cred_dialog)
        nav.addWidget(btn_cred)

        nav.addStretch(1)

        self.lbl_state = QLabel("Đang kết nối hoangthiencm.id.vn…")
        self.lbl_state.setStyleSheet("color: #0369a1; font-size: 12.5px; font-weight: 600; background: transparent;")
        nav.addWidget(self.lbl_state)

        self.btn_open_dl = QPushButton("📂 Mở tệp vừa tải")
        self.btn_open_dl.setVisible(False)
        self.btn_open_dl.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_open_dl.clicked.connect(
            lambda: self._last_download_path and QDesktopServices.openUrl(QUrl.fromLocalFile(self._last_download_path))
        )
        nav.addWidget(self.btn_open_dl)

        btn_ext = QPushButton("🌐 Trình duyệt ngoài")
        btn_ext.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_ext.clicked.connect(lambda: QDesktopServices.openUrl(self.web.url()))
        nav.addWidget(btn_ext)

        lay.addLayout(nav)

        # Dùng chung QWebEngineProfile bền vững (giữ cookie & localStorage giữa các lần mở)
        self._profile = _get_shared_web_profile()
        self._profile.downloadRequested.connect(self._on_download_requested)

        self._page = QWebEnginePage(self._profile, self)
        self.web = QWebEngineView(self)
        self.web.setPage(self._page)
        self.web.loadStarted.connect(lambda: self.lbl_state.setText("⏳ Đang tải trang…"))
        self.web.loadFinished.connect(self._on_load_finished)
        lay.addWidget(self.web, 1)

        btn_back.clicked.connect(self.web.back)
        btn_reload.clicked.connect(self.web.reload)

        target_url = (initial_url or self.WEB_PAGES[0][1]).strip()
        self.web.setUrl(QUrl(target_url))

    def _open_cred_dialog(self) -> None:
        cur = _load_web_cred()
        dlg = QDialog(self)
        dlg.setWindowTitle("Lưu tài khoản Web hoangthiencm.id.vn")
        dlg.setMinimumWidth(420)
        fl = QVBoxLayout(dlg)
        fl.setSpacing(10)

        lbl = QLabel("Lưu tài khoản & mật khẩu cục bộ trên máy cá nhân để App tự động điền và đăng nhập khi hết phiên:")
        lbl.setWordWrap(True)
        lbl.setStyleSheet("color: #475569; font-size: 13px;")
        fl.addWidget(lbl)

        form = QFormLayout()
        ed_u = QLineEdit(cur.get("username", ""))
        ed_u.setPlaceholderText("Email hoặc tên đăng nhập web...")
        ed_p = QLineEdit(cur.get("password", ""))
        ed_p.setEchoMode(QLineEdit.EchoMode.Password)
        ed_p.setPlaceholderText("Mật khẩu đăng nhập web...")
        chk_auto = QCheckBox("Tự động bấm Đăng nhập khi mở trang login")
        chk_auto.setChecked(bool(cur.get("auto_login", True)))
        form.addRow("Tài khoản:", ed_u)
        form.addRow("Mật khẩu:", ed_p)
        form.addRow("", chk_auto)
        fl.addLayout(form)

        bb = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        bb.button(QDialogButtonBox.StandardButton.Ok).setText("💾 Lưu tài khoản")
        bb.button(QDialogButtonBox.StandardButton.Cancel).setText("Hủy")
        bb.accepted.connect(dlg.accept)
        bb.rejected.connect(dlg.reject)
        fl.addWidget(bb)

        if dlg.exec() == QDialog.DialogCode.Accepted:
            _save_web_cred(ed_u.text().strip(), ed_p.text(), chk_auto.isChecked())
            self._auto_login_attempted = False
            self.lbl_state.setText("✓ Đã lưu tài khoản Web để tự động đăng nhập.")
            if "login.html" in self.web.url().toString().lower():
                self._try_autofill_login()

    def _try_autofill_login(self) -> None:
        cred = _load_web_cred()
        u = (cred.get("username") or "").strip()
        p = cred.get("password") or ""
        if not u or not p:
            return
        auto_submit = bool(cred.get("auto_login", True)) and (not self._auto_login_attempted)
        if auto_submit:
            self._auto_login_attempted = True
        js = (
            "(function(){"
            f"var u={json.dumps(u)}, p={json.dumps(p)}, auto={json.dumps(auto_submit)};"
            "var eu=document.getElementById('email')||document.querySelector('input[type=email],input[name=username]');"
            "var ep=document.getElementById('password')||document.querySelector('input[type=password]');"
            "if(eu && ep){"
            "  eu.value=u; eu.dispatchEvent(new Event('input',{bubbles:true}));"
            "  ep.value=p; ep.dispatchEvent(new Event('input',{bubbles:true}));"
            "  if(auto){"
            "    var btn=document.getElementById('submitBtn')||document.querySelector('button[type=submit]');"
            "    if(btn){ setTimeout(function(){ btn.click(); }, 180); }"
            "  }"
            "}"
            "})();"
        )
        self._page.runJavaScript(js)

    def _inject_perf_css(self) -> None:
        """Tắt backdrop-filter blur nặng (nguyên nhân gây nháy & lag trên QWebEngineView) nhưng vẫn giữ tốc độ 60fps GPU."""
        js = (
            "(function(){"
            "if(document.getElementById('tlht-perf-style')) return;"
            "var st=document.createElement('style');"
            "st.id='tlht-perf-style';"
            "st.textContent='* { backdrop-filter: none !important; -webkit-backdrop-filter: none !important; }';"
            "(document.head||document.documentElement).appendChild(st);"
            "})();"
        )
        self._page.runJavaScript(js)

    def _on_load_finished(self, ok: bool) -> None:
        if ok:
            self.lbl_state.setStyleSheet("color: #047857; font-size: 12.5px; font-weight: 600; background: transparent;")
            self.lbl_state.setText("● Đã đồng bộ trực tiếp với hoangthiencm.id.vn (2 chiều)")
            self._inject_perf_css()
            cur_url = self.web.url().toString().lower()
            if "login.html" in cur_url:
                self._try_autofill_login()
            else:
                # Nếu vừa tự đăng nhập xong và trang nhảy về index.html, tự chuyển lại thẳng Phân công CM
                if self._auto_login_attempted and cur_url.rstrip("/").endswith(("hoangthiencm.id.vn", "index.html")):
                    self._auto_login_attempted = False
                    self.web.setUrl(QUrl(self.WEB_PAGES[0][1]))
        else:
            self.lbl_state.setStyleSheet("color: #b91c1c; font-size: 12.5px; font-weight: 600; background: transparent;")
            self.lbl_state.setText("⚠ Không tải được trang (kiểm tra kết nối Internet)")

    def _on_download_requested(self, download) -> None:
        suggested = download.downloadFileName() or "lich_bao_giang.xlsx"
        default_target = str(Path(self.default_out_dir) / suggested)
        chosen, _ = QFileDialog.getSaveFileName(
            self,
            "Lưu tệp tải xuống từ Web",
            default_target,
            "Tất cả (*.*)",
        )
        if not chosen:
            download.cancel()
            return
        p = Path(chosen)
        download.setDownloadDirectory(str(p.parent))
        download.setDownloadFileName(p.name)
        download.accept()
        self._last_download_path = str(p)
        self.lbl_state.setText(f"✓ Đang lưu tệp: {p.name}")
        self.btn_open_dl.setVisible(True)

    def closeEvent(self, event) -> None:
        try:
            self._profile.downloadRequested.disconnect(self._on_download_requested)
        except Exception:
            pass
        try:
            self.web.setPage(None)
            self._page.deleteLater()
        except Exception:
            pass
        super().closeEvent(event)
