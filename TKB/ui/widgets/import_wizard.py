"""Hộp thoại Wizard nạp Phân công chuyên môn thông minh từ Excel (.xlsx/.csv) và Word (.docx)."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QFileDialog,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMessageBox,
    QPushButton,
    QRadioButton,
    QTableWidget,
    QTableWidgetItem,
    QTextEdit,
    QVBoxLayout,
)

from core.importer import (
    ImportPreviewResult,
    apply_import_to_project,
    create_sample_docx_template,
    create_sample_excel_template,
    parse_files_for_preview,
)
from core.models import TkbProject

FORMAT_OPTIONS = [
    ("dept_matrix", "Mẫu 1: Ma trận Tổ CM (Phụ lục 2 — cột môn ghi danh sách lớp)"),
    ("detail_rows", "Mẫu 2: Bảng danh sách chi tiết (GV | Môn | Lớp | Số tiết)"),
    ("class_subject_matrix", "Mẫu 3: Ma trận Lớp × Môn (VNEDU / SMAS)"),
]


class ImportWizardDialog(QDialog):
    def __init__(self, project: TkbProject, parent=None) -> None:
        super().__init__(parent)
        self.project = project
        self.selected_files: list[str] = []
        self.format_overrides: dict[int, str] = {}
        self.preview: ImportPreviewResult | None = None
        self.applied_stats: dict[str, int] | None = None

        self.setWindowTitle("Nạp Phân công chuyên môn từ Excel / Word")
        self.resize(1020, 680)
        self._build_ui()

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setSpacing(10)

        # Thanh chọn tệp & tải mẫu
        top_box = QGroupBox("1. Chọn tệp Excel (.xlsx, .csv) hoặc Word (.docx) — có thể chọn cùng lúc nhiều file Tổ CM")
        top_lay = QHBoxLayout(top_box)
        self.lbl_files = QLabel("Chưa chọn tệp nào.")
        self.lbl_files.setWordWrap(True)
        top_lay.addWidget(self.lbl_files, 1)

        btn_pick = QPushButton("📂 Chọn tệp Excel / Word...")
        btn_pick.setProperty("class", "primary")
        btn_pick.clicked.connect(self._pick_files)
        top_lay.addWidget(btn_pick)

        btn_tpl_xlsx = QPushButton("⬇ Tải mẫu Excel")
        btn_tpl_xlsx.clicked.connect(self._download_excel_template)
        top_lay.addWidget(btn_tpl_xlsx)

        btn_tpl_docx = QPushButton("⬇ Tải mẫu Word")
        btn_tpl_docx.clicked.connect(self._download_docx_template)
        top_lay.addWidget(btn_tpl_docx)
        root.addWidget(top_box)

        # Danh sách bảng phát hiện được + cho phép đổi mẫu nhận diện
        tbl_box = QGroupBox("2. Các bảng dữ liệu đã đọc & mẫu nhận diện tự động")
        tbl_lay = QVBoxLayout(tbl_box)
        self.tables_list = QTableWidget(0, 4)
        self.tables_list.setHorizontalHeaderLabels(["Nguồn (File / Sheet / Bảng)", "Tiêu đề nhận diện", "Số dòng", "Mẫu cấu trúc"])
        self.tables_list.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.tables_list.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.tables_list.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.tables_list.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        self.tables_list.setMaximumHeight(130)
        tbl_lay.addWidget(self.tables_list)
        root.addWidget(tbl_box)

        # Xem trước phân công trích xuất được
        prev_box = QGroupBox("3. Xem trước dữ liệu Phân công chuyên môn trích xuất")
        prev_lay = QVBoxLayout(prev_box)
        self.lbl_summary = QLabel("Chọn tệp để xem trước dữ liệu.")
        self.lbl_summary.setStyleSheet("font-weight: 700; color: #0F6B5C;")
        prev_lay.addWidget(self.lbl_summary)

        self.preview_table = QTableWidget(0, 8)
        self.preview_table.setHorizontalHeaderLabels(["Giáo viên", "Tổ CM", "Môn", "Lớp", "Khối", "Tiết/tuần", "Phân hiệu", "Phòng BM / Ghi chú"])
        self.preview_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.preview_table.setAlternatingRowColors(True)
        prev_lay.addWidget(self.preview_table, 1)

        self.warn_box = QTextEdit()
        self.warn_box.setReadOnly(True)
        self.warn_box.setMaximumHeight(88)
        self.warn_box.setPlaceholderText("Cảnh báo & kiểm tra tự động sau khi đọc tệp sẽ hiển thị tại đây...")
        prev_lay.addWidget(self.warn_box)
        root.addWidget(prev_box, 1)

        # Tùy chọn nạp (mặc định Nạp MỚI nếu đang mở dự án Demo để tránh trộn lẫn GV Demo)
        bot = QHBoxLayout()
        is_demo = "demo" in (self.project.school.school_name or "").lower()
        self.rb_replace = QRadioButton("Nạp MỚI (thay thế danh sách GV/Lớp/Phân công cũ)")
        self.rb_merge = QRadioButton("Nạp GỘP vào dữ liệu hiện tại (dùng khi nạp thêm file Tổ khác)")
        self.rb_replace.setChecked(is_demo or not self.project.assignments)
        self.rb_merge.setChecked(not self.rb_replace.isChecked())
        bot.addWidget(self.rb_replace)
        bot.addWidget(self.rb_merge)
        bot.addStretch(1)

        btn_cancel = QPushButton("Đóng")
        btn_cancel.clicked.connect(self.reject)
        bot.addWidget(btn_cancel)

        self.btn_apply = QPushButton("✓ Xác nhận Nạp vào Dự án")
        self.btn_apply.setProperty("class", "primary")
        self.btn_apply.setEnabled(False)
        self.btn_apply.clicked.connect(self._apply)
        bot.addWidget(self.btn_apply)
        root.addLayout(bot)

    def _pick_files(self) -> None:
        files, _ = QFileDialog.getOpenFileNames(
            self,
            "Chọn tệp Phân công chuyên môn (Excel / Word / CSV)",
            "",
            "Excel & Word (*.xlsx *.docx *.csv);;Excel (*.xlsx);;Word (*.docx);;CSV (*.csv)",
        )
        if not files:
            return
        self.selected_files = files
        self.format_overrides = {}
        self.lbl_files.setText(f"Đã chọn {len(files)} tệp: " + ", ".join(Path(f).name for f in files))
        self._reparse()

    def _reparse(self) -> None:
        if not self.selected_files:
            return
        self.preview = parse_files_for_preview(self.selected_files, self.project, self.format_overrides)
        self._render_preview()

    def _render_preview(self) -> None:
        prev = self.preview
        if not prev:
            return

        # Bảng danh sách table phát hiện
        self.tables_list.setRowCount(len(prev.tables))
        for idx, tbl in enumerate(prev.tables):
            self.tables_list.setItem(idx, 0, QTableWidgetItem(tbl.source_name))
            self.tables_list.setItem(idx, 1, QTableWidgetItem(tbl.title))
            self.tables_list.setItem(idx, 2, QTableWidgetItem(str(len(tbl.rows))))
            cb = QComboBox()
            for code, label in FORMAT_OPTIONS:
                cb.addItem(label, code)
            sel_i = cb.findData(tbl.detected_format)
            if sel_i >= 0:
                cb.setCurrentIndex(sel_i)
            cb.currentIndexChanged.connect(lambda _i, ti=idx, combo=cb: self._on_format_changed(ti, combo.currentData()))
            self.tables_list.setCellWidget(idx, 3, cb)

        # Bảng phân công trích xuất
        self.preview_table.setRowCount(len(prev.rows))
        teachers = {r.teacher_name for r in prev.rows}
        classes = {r.class_name for r in prev.rows}
        total_p = sum(r.periods for r in prev.rows)
        self.lbl_summary.setText(
            f"Trích xuất được: {len(prev.rows)} dòng phân công · {len(teachers)} giáo viên · "
            f"{len(classes)} lớp · {len(prev.homeroom_map)} GVCN · Tổng {total_p} tiết/tuần."
        )
        for ri, row in enumerate(prev.rows):
            vals = [
                row.teacher_name,
                row.department_name,
                row.subject,
                row.class_name,
                row.grade,
                str(row.periods),
                row.campus_name,
                " | ".join(x for x in (row.room_need, row.unavailable_text, row.note) if x),
            ]
            for ci, v in enumerate(vals):
                item = QTableWidgetItem(v)
                if ci in (4, 5):
                    item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.preview_table.setItem(ri, ci, item)

        logs: list[str] = []
        for e in prev.errors:
            logs.append(f"❌ LỖI: {e}")
        for w in prev.warnings:
            logs.append(f"⚠️ CẢNH BÁO: {w}")
        if not logs and prev.rows:
            logs.append("✅ Dữ liệu sạch, không phát hiện lỗi định dạng. Bấm 'Xác nhận Nạp vào Dự án' để hoàn tất.")
        self.warn_box.setPlainText("\n".join(logs))
        self.btn_apply.setEnabled(len(prev.rows) > 0)

    def _on_format_changed(self, table_idx: int, fmt_code: str) -> None:
        self.format_overrides[table_idx] = fmt_code
        self._reparse()

    def _download_excel_template(self) -> None:
        path, _ = QFileDialog.getSaveFileName(self, "Lưu tệp mẫu Excel", "Mau_PhanCongChuyenMon.xlsx", "Excel (*.xlsx)")
        if not path:
            return
        create_sample_excel_template(path)
        QMessageBox.information(self, "Đã tạo mẫu Excel", f"Đã lưu tệp mẫu 3 định dạng tại:\n{path}")

    def _download_docx_template(self) -> None:
        path, _ = QFileDialog.getSaveFileName(self, "Lưu tệp mẫu Word", "Mau_PhanCong_PhuLuc2.docx", "Word (*.docx)")
        if not path:
            return
        create_sample_docx_template(path)
        QMessageBox.information(self, "Đã tạo mẫu Word", f"Đã lưu tệp mẫu Phụ lục 2 tại:\n{path}")

    def _apply(self) -> None:
        if not self.preview or not self.preview.rows:
            return
        mode = "replace" if self.rb_replace.isChecked() else "merge"
        self.applied_stats = apply_import_to_project(self.project, self.preview, mode=mode)
        self.accept()
