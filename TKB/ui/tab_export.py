"""Trang Xuất ấn phẩm Thời khóa biểu ra Excel (.xlsx) và Word (.docx) chuẩn mẫu in ấn nhà trường."""

from __future__ import annotations

import os
from pathlib import Path

from PySide6.QtWidgets import (
    QFileDialog,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QRadioButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from core.exporter import export_excel, export_vnedu_smas_excel, export_word
from core.models import TkbProject


class TabExport(QWidget):
    def __init__(self, project: TkbProject, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.project = project
        self._last_exported: Path | None = None
        self._build_ui()

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(16, 14, 16, 14)
        root.setSpacing(12)

        lbl = QLabel("Xuất Thời khóa biểu & In ấn chuẩn mẫu")
        lbl.setProperty("class", "sectionTitle")
        root.addWidget(lbl)

        row = QHBoxLayout()
        row.setSpacing(14)

        # Card Excel
        ex_box = QGroupBox("Xuất Excel (.xlsx) — Chuẩn mẫu Sáng + Chiều (tự động A3) · Lớp · GV")
        ex_lay = QVBoxLayout(ex_box)
        ex_desc = QLabel(
            "Không hiển thị nhãn điểm chính/phụ, lịch GV ghi gọn dạng `Toán - 93`, tự động chọn khổ A3 ngang khi > 14 lớp:\n"
            "• Sheet 1: TKB Toàn trường — BUỔI SÁNG (vừa khít 1 trang A3 ngang, có tên GVCN dưới số lớp)\n"
            "• Sheet 2: TKB Toàn trường — BUỔI CHIỀU (vừa khít 1 trang A3 ngang)\n"
            "• Sheet 3: TKB từng Lớp (kèm GVCN)\n"
            "• Sheet 4: TKB từng Giáo viên (dạng `Môn - Lớp`, `SHL`)\n"
            "• Sheet 5: Báo cáo chất lượng TKB"
        )
        ex_desc.setWordWrap(True)
        ex_lay.addWidget(ex_desc)

        btn_excel = QPushButton("📊 Xuất tệp Excel Trọn bộ theo mẫu (.xlsx)...")
        btn_excel.setProperty("class", "primary")
        btn_excel.setMinimumHeight(42)
        btn_excel.clicked.connect(self._export_excel)
        ex_lay.addWidget(btn_excel)

        btn_vnedu = QPushButton("🔗 Xuất Excel bảng phẳng nhập VNEDU / SMAS...")
        btn_vnedu.setMinimumHeight(36)
        btn_vnedu.clicked.connect(self._export_vnedu)
        ex_lay.addWidget(btn_vnedu)
        ex_lay.addStretch(1)
        row.addWidget(ex_box, 1)

        # Card Word
        wd_box = QGroupBox("Xuất Word (.docx) — Mẫu in nhà trường (A3 / A4 ngang)")
        wd_lay = QVBoxLayout(wd_box)
        wd_hint = QLabel("Chọn loại ấn phẩm Word (tự động khổ A3 ngang cho TKB toàn trường > 14 lớp):")
        wd_hint.setWordWrap(True)
        wd_lay.addWidget(wd_hint)
        self.rb_master = QRadioButton("📋 TKB Toàn trường (2 trang Sáng + Chiều · A3 ngang)")
        self.rb_master.setChecked(True)
        self.rb_classes = QRadioButton("🏫 TKB từng Lớp (1 lớp / trang A4 ngang · kèm GVCN)")
        self.rb_teachers = QRadioButton("👩‍🏫 TKB từng Giáo viên (1 GV / trang A4 ngang · Toán - 93)")
        self.rb_all = QRadioButton("📦 Xuất gộp TRỌN BỘ (Toàn trường + Từng Lớp + Từng GV)")
        for rb in (self.rb_master, self.rb_classes, self.rb_teachers, self.rb_all):
            wd_lay.addWidget(rb)

        btn_word = QPushButton("📝 Xuất tệp Word theo mẫu đã chọn (.docx)...")
        btn_word.setProperty("class", "accent")
        btn_word.setMinimumHeight(42)
        btn_word.clicked.connect(self._export_word)
        wd_lay.addWidget(btn_word)
        wd_lay.addStretch(1)
        row.addWidget(wd_box, 1)
        root.addLayout(row)

        # Nhật ký xuất file & mở nhanh
        log_box = QGroupBox("Lịch sử xuất tệp trong phiên")
        llay = QVBoxLayout(log_box)
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setMaximumHeight(160)
        llay.addWidget(self.log_text)

        act_row = QHBoxLayout()
        self.btn_open_folder = QPushButton("📂 Mở thư mục chứa tệp vừa xuất")
        self.btn_open_folder.setEnabled(False)
        self.btn_open_folder.clicked.connect(self._open_last_folder)
        act_row.addWidget(self.btn_open_folder)
        act_row.addStretch(1)
        llay.addLayout(act_row)
        root.addWidget(log_box, 1)

    def load_from_project(self, project: TkbProject) -> None:
        self.project = project

    def _ensure_has_result(self) -> bool:
        if not self.project.result or not self.project.result.lessons:
            QMessageBox.warning(self, "Chưa có TKB", "Bạn cần chạy 'Xếp Thời khóa biểu' trước khi xuất tệp.")
            return False
        return True

    def _export_excel(self) -> None:
        if not self._ensure_has_result():
            return
        default_name = f"TKB_TronBo_{self.project.school.school_year.replace(' ', '')}.xlsx"
        path, _ = QFileDialog.getSaveFileName(self, "Xuất Thời khóa biểu Excel", default_name, "Excel (*.xlsx)")
        if not path:
            return
        try:
            out = export_excel(self.project, path)
            self._last_exported = out
            self.btn_open_folder.setEnabled(True)
            self.log_text.append(f"✅ Đã xuất Excel trọn bộ theo mẫu: {out}")
            QMessageBox.information(self, "Xuất Excel thành công", f"Đã lưu tệp Excel tại:\n{out}")
        except Exception as exc:
            QMessageBox.critical(self, "Lỗi xuất Excel", str(exc))

    def _export_vnedu(self) -> None:
        if not self._ensure_has_result():
            return
        default_name = f"TKB_VNEDU_SMAS_{self.project.school.school_year.replace(' ', '')}.xlsx"
        path, _ = QFileDialog.getSaveFileName(self, "Xuất Excel chuẩn VNEDU / SMAS", default_name, "Excel (*.xlsx)")
        if not path:
            return
        try:
            out = export_vnedu_smas_excel(self.project, path)
            self._last_exported = out
            self.btn_open_folder.setEnabled(True)
            self.log_text.append(f"✅ Đã xuất Excel liên thông VNEDU/SMAS: {out}")
            QMessageBox.information(self, "Xuất VNEDU/SMAS thành công", f"Đã lưu tệp Excel tại:\n{out}")
        except Exception as exc:
            QMessageBox.critical(self, "Lỗi xuất VNEDU/SMAS", str(exc))

    def _export_word(self) -> None:
        if not self._ensure_has_result():
            return
        mode = "master"
        suffix = "ToanTruong_A3"
        if self.rb_classes.isChecked():
            mode, suffix = "classes", "TheoLop"
        elif self.rb_teachers.isChecked():
            mode, suffix = "teachers", "TheoGiaoVien"
        elif self.rb_all.isChecked():
            mode, suffix = "all", "TronBo"

        default_name = f"TKB_{suffix}_{self.project.school.school_year.replace(' ', '')}.docx"
        path, _ = QFileDialog.getSaveFileName(self, "Xuất Thời khóa biểu Word", default_name, "Word (*.docx)")
        if not path:
            return
        try:
            out = export_word(self.project, path, mode=mode)
            self._last_exported = out
            self.btn_open_folder.setEnabled(True)
            self.log_text.append(f"✅ Đã xuất Word ({suffix}): {out}")
            QMessageBox.information(self, "Xuất Word thành công", f"Đã lưu tệp Word tại:\n{out}")
        except Exception as exc:
            QMessageBox.critical(self, "Lỗi xuất Word", str(exc))

    def _open_last_folder(self) -> None:
        if self._last_exported and self._last_exported.parent.exists():
            os.startfile(str(self._last_exported.parent))
