"""Hộp thoại Quản lý Đợt xếp TKB: Thêm đợt, Sửa đợt, Khóa/Mở khóa đợt, Xóa đợt & Chọn đợt áp dụng."""

from __future__ import annotations

from copy import deepcopy

from PySide6.QtCore import Qt
from PySide6.QtGui import QBrush, QColor
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QFormLayout,
    QHBoxLayout,
    QHeaderView,
    QInputDialog,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
)

from core.database import (
    DB_PATH,
    BatchSummary,
    clone_batch,
    delete_batch,
    ensure_year,
    list_batches,
    list_years,
    load_batch,
    save_batch,
    set_active_batch,
    set_batch_locked,
    update_batch_meta,
)
from core.models import TkbProject


class BatchManagerDialog(QDialog):
    """Quản lý Năm học -> Nhiều Đợt xếp (Thêm, Sửa, Khóa/Mở khóa, Xóa, Nhân bản)."""

    def __init__(self, current_project: TkbProject, parent=None) -> None:
        super().__init__(parent)
        self.current_project = current_project
        self.selected_project: TkbProject | None = None
        self._batches: list[BatchSummary] = []

        self.setWindowTitle("Quản lý Đợt xếp Thời khóa biểu (CSDL SQLite)")
        self.resize(1020, 560)
        self._build_ui()
        self._reload()

    def _build_ui(self) -> None:
        lay = QVBoxLayout(self)
        lay.setContentsMargins(16, 14, 16, 14)
        lay.setSpacing(10)

        hdr = QLabel(f"🗂 CSDL nội bộ: {DB_PATH}")
        hdr.setProperty("class", "muted")
        lay.addWidget(hdr)

        top = QHBoxLayout()
        top.addWidget(QLabel("Lọc Năm học:"))
        self.cb_year = QComboBox()
        self.cb_year.setMinimumWidth(160)
        self.cb_year.currentIndexChanged.connect(self._render_table)
        top.addWidget(self.cb_year)

        btn_add_year = QPushButton("+ Năm học")
        btn_add_year.clicked.connect(self._add_year)
        top.addWidget(btn_add_year)

        top.addStretch(1)

        btn_add = QPushButton("➕ Thêm đợt mới")
        btn_add.setProperty("class", "primary")
        btn_add.clicked.connect(self._add_new_batch)
        top.addWidget(btn_add)

        btn_save_cur = QPushButton("💾 Lưu đợt hiện tại")
        btn_save_cur.clicked.connect(self._save_current)
        top.addWidget(btn_save_cur)
        lay.addLayout(top)

        self.tbl = QTableWidget(0, 8)
        self.tbl.setHorizontalHeaderLabels([
            "Năm học", "Học kỳ", "Đợt xếp", "Ngày áp dụng", "Trạng thái", "Khóa đợt", "Kết quả xếp", "Cập nhật"
        ])
        for c in (0, 1, 3, 4, 5, 6, 7):
            self.tbl.horizontalHeader().setSectionResizeMode(c, QHeaderView.ResizeMode.ResizeToContents)
        self.tbl.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.tbl.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.tbl.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.tbl.cellDoubleClicked.connect(lambda _r, _c: self._open_selected())
        lay.addWidget(self.tbl, 1)

        bot = QHBoxLayout()
        btn_open = QPushButton("📂 Mở đợt")
        btn_open.setProperty("class", "primary")
        btn_open.clicked.connect(self._open_selected)
        bot.addWidget(btn_open)

        btn_edit = QPushButton("✏️ Sửa đợt")
        btn_edit.clicked.connect(self._edit_selected)
        bot.addWidget(btn_edit)

        btn_lock = QPushButton("🔒 Khóa / Mở khóa đợt")
        btn_lock.clicked.connect(self._toggle_lock_selected)
        bot.addWidget(btn_lock)

        btn_active = QPushButton("✅ Đặt Đang áp dụng")
        btn_active.clicked.connect(self._set_active_selected)
        bot.addWidget(btn_active)

        btn_del = QPushButton("🗑 Xóa đợt")
        btn_del.setProperty("class", "danger")
        btn_del.clicked.connect(self._delete_selected)
        bot.addWidget(btn_del)

        bot.addStretch(1)
        btn_close = QPushButton("Đóng")
        btn_close.clicked.connect(self.reject)
        bot.addWidget(btn_close)
        lay.addLayout(bot)

    def _reload(self) -> None:
        prev_y = str(self.cb_year.currentData() or "")
        self.cb_year.blockSignals(True)
        self.cb_year.clear()
        self.cb_year.addItem("Tất cả năm học", "")
        for y in list_years():
            self.cb_year.addItem(y, y)
        idx = self.cb_year.findData(prev_y)
        self.cb_year.setCurrentIndex(max(0, idx))
        self.cb_year.blockSignals(False)
        self._render_table()

    def _render_table(self) -> None:
        y = str(self.cb_year.currentData() or "")
        self._batches = list_batches(y)
        self.tbl.setRowCount(len(self._batches))
        for r, b in enumerate(self._batches):
            st_txt = "✅ Đang áp dụng" if b.status == "active" else "📝 Nháp"
            lk_txt = "🔒 Đã khóa" if b.is_locked else "🔓 Mở"
            res_txt = f"{b.placed_periods}/{b.total_periods}t · {b.beauty_score:.1f}đ" if b.total_periods else "Chưa xếp"
            if b.hard_violations > 0:
                res_txt += f" ({b.hard_violations} lỗi)"
            vals = [
                b.year_name,
                b.semester,
                b.batch_name,
                b.effective_date,
                st_txt,
                lk_txt,
                res_txt,
                b.updated_at.replace("T", " "),
            ]
            for c, v in enumerate(vals):
                it = QTableWidgetItem(v)
                if c != 2:
                    it.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                if c == 4 and b.status == "active":
                    it.setBackground(QBrush(QColor("#DCFCE7")))
                    it.setForeground(QBrush(QColor("#166534")))
                if c == 5 and b.is_locked:
                    it.setBackground(QBrush(QColor("#FEE2E2")))
                    it.setForeground(QBrush(QColor("#991B1B")))
                self.tbl.setItem(r, c, it)

    def _selected_batch(self) -> BatchSummary | None:
        r = self.tbl.currentRow()
        if 0 <= r < len(self._batches):
            return self._batches[r]
        return None

    def _add_year(self) -> None:
        text, ok = QInputDialog.getText(self, "Thêm năm học mới", "Nhập năm học (VD: 2027 - 2028):", text="2027 - 2028")
        if ok and text.strip():
            ensure_year(text.strip())
            self._reload()

    def _save_current(self) -> None:
        save_batch(self.current_project)
        self._reload()
        QMessageBox.information(
            self,
            "Đã lưu CSDL",
            f"Đã lưu đợt «{self.current_project.school.batch_name}» ({self.current_project.school.school_year}) vào CSDL SQLite.",
        )

    def _open_selected(self) -> None:
        b = self._selected_batch()
        if not b:
            QMessageBox.information(self, "Chọn đợt", "Vui lòng chọn một đợt xếp trong danh sách.")
            return
        self.selected_project = load_batch(b.id)
        self.accept()

    def _add_new_batch(self) -> None:
        src = self._selected_batch()
        dlg = QDialog(self)
        dlg.setWindowTitle("Thêm đợt xếp TKB mới")
        fl = QFormLayout(dlg)
        ed_year = QLineEdit(src.year_name if src else self.current_project.school.school_year)
        cb_sem = QComboBox()
        cb_sem.addItems(["Học kỳ I", "Học kỳ II", "Cả năm", "Hè / Bồi dưỡng"])
        if src and cb_sem.findText(src.semester) >= 0:
            cb_sem.setCurrentText(src.semester)
        ed_batch = QLineEdit("Học kỳ I - Số 17")
        ed_date = QLineEdit(src.effective_date if src else self.current_project.school.effective_date)
        cb_mode = QComboBox()
        cb_mode.addItem("📋 Nhân bản từ đợt đang chọn / hiện tại (giữ 2 điểm, lớp, GV, PCCM, ràng buộc)", "clone")
        cb_mode.addItem("✨ Tạo đợt trống hoàn toàn mới", "blank")
        chk_keep = QCheckBox("Giữ nguyên bảng TKB đã xếp để chỉnh tiếp")
        chk_keep.setChecked(True)
        fl.addRow("Năm học:", ed_year)
        fl.addRow("Học kỳ:", cb_sem)
        fl.addRow("Tên đợt mới:", ed_batch)
        fl.addRow("Áp dụng từ ngày:", ed_date)
        fl.addRow("Nguồn dữ liệu:", cb_mode)
        fl.addRow(chk_keep)
        btns = QHBoxLayout()
        b_ok = QPushButton("Tạo & Mở đợt mới")
        b_ok.setProperty("class", "primary")
        b_ok.clicked.connect(dlg.accept)
        b_no = QPushButton("Hủy")
        b_no.clicked.connect(dlg.reject)
        btns.addStretch(1)
        btns.addWidget(b_ok)
        btns.addWidget(b_no)
        fl.addRow(btns)

        if dlg.exec() == QDialog.DialogCode.Accepted and ed_batch.text().strip():
            mode = str(cb_mode.currentData())
            if mode == "clone" and src is not None:
                _nid, proj = clone_batch(
                    src.id,
                    new_year=ed_year.text().strip(),
                    new_batch_name=ed_batch.text().strip(),
                    effective_date=ed_date.text().strip(),
                    keep_result=chk_keep.isChecked(),
                    semester=cb_sem.currentText(),
                )
            elif mode == "clone":
                proj = deepcopy(self.current_project)
                proj.school.school_year = ed_year.text().strip()
                proj.school.semester = cb_sem.currentText()
                proj.school.batch_name = ed_batch.text().strip()
                proj.school.effective_date = ed_date.text().strip()
                if not chk_keep.isChecked():
                    proj.result = None
                    proj.portfolio = []
                save_batch(proj, status="draft")
            else:
                proj = TkbProject()
                proj.school.school_name = self.current_project.school.school_name
                proj.school.school_year = ed_year.text().strip()
                proj.school.semester = cb_sem.currentText()
                proj.school.batch_name = ed_batch.text().strip()
                proj.school.effective_date = ed_date.text().strip()
                save_batch(proj, status="draft")
            self.selected_project = proj
            self.accept()

    def _edit_selected(self) -> None:
        b = self._selected_batch()
        if not b:
            QMessageBox.information(self, "Chọn đợt", "Vui lòng chọn một đợt để sửa.")
            return
        if b.is_locked:
            QMessageBox.warning(self, "Đợt đang khóa", "Đợt này đang bị KHÓA. Hãy bấm 'Khóa / Mở khóa đợt' để mở khóa trước khi sửa.")
            return
        dlg = QDialog(self)
        dlg.setWindowTitle(f"Sửa thông tin đợt: {b.batch_name}")
        fl = QFormLayout(dlg)
        ed_year = QLineEdit(b.year_name)
        cb_sem = QComboBox()
        cb_sem.addItems(["Học kỳ I", "Học kỳ II", "Cả năm", "Hè / Bồi dưỡng"])
        if cb_sem.findText(b.semester) >= 0:
            cb_sem.setCurrentText(b.semester)
        ed_batch = QLineEdit(b.batch_name)
        ed_date = QLineEdit(b.effective_date)
        fl.addRow("Năm học:", ed_year)
        fl.addRow("Học kỳ:", cb_sem)
        fl.addRow("Tên đợt:", ed_batch)
        fl.addRow("Áp dụng từ ngày:", ed_date)
        btns = QHBoxLayout()
        b_ok = QPushButton("💾 Lưu thay đổi")
        b_ok.setProperty("class", "primary")
        b_ok.clicked.connect(dlg.accept)
        b_no = QPushButton("Hủy")
        b_no.clicked.connect(dlg.reject)
        btns.addStretch(1)
        btns.addWidget(b_ok)
        btns.addWidget(b_no)
        fl.addRow(btns)
        if dlg.exec() == QDialog.DialogCode.Accepted and ed_batch.text().strip():
            try:
                updated = update_batch_meta(
                    b.id,
                    year_name=ed_year.text().strip(),
                    semester=cb_sem.currentText(),
                    batch_name=ed_batch.text().strip(),
                    effective_date=ed_date.text().strip(),
                )
                self._reload()
                if b.year_name == self.current_project.school.school_year and b.batch_name == self.current_project.school.batch_name:
                    self.selected_project = updated
            except Exception as exc:
                QMessageBox.warning(self, "Lỗi sửa đợt", str(exc))

    def _toggle_lock_selected(self) -> None:
        b = self._selected_batch()
        if not b:
            return
        set_batch_locked(b.id, not b.is_locked)
        self._reload()

    def _set_active_selected(self) -> None:
        b = self._selected_batch()
        if not b:
            return
        set_active_batch(b.id)
        self._reload()

    def _delete_selected(self) -> None:
        b = self._selected_batch()
        if not b:
            return
        if b.is_locked:
            QMessageBox.warning(self, "Đợt đang khóa", "Đợt này đang bị KHÓA để bảo vệ. Hãy bấm 'Khóa / Mở khóa đợt' trước khi xóa.")
            return
        ans = QMessageBox.question(self, "Xác nhận xóa đợt", f"Xóa đợt «{b.batch_name}» ({b.year_name}) khỏi CSDL?")
        if ans == QMessageBox.StandardButton.Yes:
            try:
                delete_batch(b.id)
                self._reload()
            except Exception as exc:
                QMessageBox.warning(self, "Không thể xóa", str(exc))
