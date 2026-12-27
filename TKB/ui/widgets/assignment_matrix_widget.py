"""Widget Ma trận Phân công 2 chiều (Lớp x Môn) kiểu TKB.vn / VietSchool."""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QBrush, QColor
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QFormLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QPushButton,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from core.curriculum import color_for_subject, lookup_periods_for_subject, norm_key
from core.models import (
    DISTRIBUTION_PATTERNS,
    Assignment,
    ClassInfo,
    TkbProject,
    new_id,
)


class _CellAssignDialog(QDialog):
    """Hộp thoại gán nhanh GV + số tiết + khuôn phân bổ tiết cho 1 ô (Lớp, Môn)."""

    def __init__(self, project: TkbProject, cls: ClassInfo, subject: str, existing: Assignment | None, parent=None) -> None:
        super().__init__(parent)
        self.project = project
        self.cls = cls
        self.subject = subject
        self.existing = existing
        self.deleted = False

        self.setWindowTitle(f"Phân công — Lớp {cls.name} · Môn {subject}")
        self.setMinimumWidth(420)
        lay = QVBoxLayout(self)
        form = QFormLayout()

        # Tính tải hiện tại của từng GV để hiển thị ngay trong dropdown
        load_map: dict[str, int] = {}
        for a in project.assignments:
            load_map[a.teacher_id] = load_map.get(a.teacher_id, 0) + a.periods

        self.cb_teacher = QComboBox()
        sub_k = norm_key(subject)
        teachers_sorted = sorted(
            project.teachers,
            key=lambda t: (
                0 if any(norm_key(s) == sub_k for s in t.subjects) else 1,
                load_map.get(t.id, 0),
                t.name,
            ),
        )
        for t in teachers_sorted:
            star = "★ " if any(norm_key(s) == sub_k for s in t.subjects) else ""
            self.cb_teacher.addItem(f"{star}{t.name} ({load_map.get(t.id, 0)}/{t.max_periods_week}t)", t.id)
        if existing:
            idx = self.cb_teacher.findData(existing.teacher_id)
            if idx >= 0:
                self.cb_teacher.setCurrentIndex(idx)

        self.sp_periods = QSpinBox()
        self.sp_periods.setRange(1, 20)
        default_p = existing.periods if existing else lookup_periods_for_subject(project.subjects, subject, cls.grade, project.school.education_level)
        self.sp_periods.setValue(max(1, default_p))

        self.cb_pattern = QComboBox()
        self.cb_pattern.addItem("Tự động theo môn", "")
        for pat in DISTRIBUTION_PATTERNS:
            if pat:
                self.cb_pattern.addItem(f"Khuôn {pat}", pat)
        if existing and existing.distribution_pattern:
            idx_p = self.cb_pattern.findData(existing.distribution_pattern)
            if idx_p >= 0:
                self.cb_pattern.setCurrentIndex(idx_p)

        self.ed_room = QLineEdit(existing.room_need if existing else "")
        self.ed_room.setPlaceholderText("VD: Tin học, GDTC (để trống nếu học phòng lớp)")

        form.addRow("Giáo viên giảng dạy:", self.cb_teacher)
        form.addRow("Số tiết / tuần:", self.sp_periods)
        form.addRow("Khuôn phân bổ tiết:", self.cb_pattern)
        form.addRow("Phòng bộ môn:", self.ed_room)
        lay.addLayout(form)

        btns = QHBoxLayout()
        if existing:
            btn_del = QPushButton("🗑 Xóa phân công này")
            btn_del.setProperty("class", "danger")
            btn_del.clicked.connect(self._on_delete)
            btns.addWidget(btn_del)
        btns.addStretch(1)
        btn_cancel = QPushButton("Hủy")
        btn_cancel.clicked.connect(self.reject)
        btn_ok = QPushButton("✓ Lưu phân công")
        btn_ok.setProperty("class", "primary")
        btn_ok.clicked.connect(self.accept)
        btns.addWidget(btn_cancel)
        btns.addWidget(btn_ok)
        lay.addLayout(btns)

    def _on_delete(self) -> None:
        self.deleted = True
        self.accept()


class AssignmentMatrixWidget(QWidget):
    """Bàn làm việc Ma trận Phân công Lớp × Môn trực quan."""

    changed = Signal()

    def __init__(self, project: TkbProject, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.project = project
        self._classes: list[ClassInfo] = []
        self._subjects: list[str] = []

        lay = QVBoxLayout(self)
        lay.setContentsMargins(6, 6, 6, 6)
        lay.setSpacing(6)

        top = QHBoxLayout()
        hint = QLabel("💡 Click bất kỳ ô (Lớp × Môn) để gán/đổi giáo viên & khuôn tiết đôi (2+1+1, 2+2...). Ô hồng nhạt = chưa phân công.")
        hint.setProperty("class", "muted")
        top.addWidget(hint, 1)
        self.lbl_stats = QLabel("")
        self.lbl_stats.setStyleSheet("font-weight: 700; color: #0F6B5C;")
        top.addWidget(self.lbl_stats)
        lay.addLayout(top)

        self.table = QTableWidget()
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        self.table.cellClicked.connect(self._on_cell_clicked)
        lay.addWidget(self.table, 1)

    def load_from_project(self, project: TkbProject) -> None:
        self.project = project
        self._classes = sorted(project.classes, key=lambda c: (int(c.grade) if c.grade.isdigit() else 99, c.name))
        # Lấy danh sách môn đang dùng trong phân công + các môn chính
        used_subs: list[str] = []
        seen: set[str] = set()
        for a in project.assignments:
            nk = norm_key(a.subject)
            if nk and nk not in seen:
                seen.add(nk)
                used_subs.append(a.subject)
        if not used_subs:
            for sc in project.subjects[:14]:
                used_subs.append(sc.name)
        self._subjects = used_subs

        t_map = project.teacher_map()
        # Map (class_id, norm_subject) -> list[Assignment]
        cell_map: dict[tuple[str, str], list[Assignment]] = {}
        cls_totals: dict[str, int] = {}
        for a in project.assignments:
            cell_map.setdefault((a.class_id, norm_key(a.subject)), []).append(a)
            cls_totals[a.class_id] = cls_totals.get(a.class_id, 0) + a.periods

        self.table.blockSignals(True)
        self.table.setRowCount(len(self._classes))
        self.table.setColumnCount(2 + len(self._subjects))
        self.table.setHorizontalHeaderLabels(["Lớp", "Tổng"] + self._subjects)
        self.table.setColumnWidth(0, 68)
        self.table.setColumnWidth(1, 56)

        missing_cells = 0
        for r, cls in enumerate(self._classes):
            it_c = QTableWidgetItem(cls.name)
            it_c.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            it_c.setBackground(QBrush(QColor("#F1F5F9")))
            it_c.setForeground(QBrush(QColor("#0F172A")))
            self.table.setItem(r, 0, it_c)

            it_t = QTableWidgetItem(f"{cls_totals.get(cls.id, 0)}t")
            it_t.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            it_t.setBackground(QBrush(QColor("#E6F5F2")))
            it_t.setForeground(QBrush(QColor("#0F6B5C")))
            self.table.setItem(r, 1, it_t)
            self.table.setRowHeight(r, 48)

            for ci, sub in enumerate(self._subjects):
                col = 2 + ci
                if r == 0:
                    self.table.setColumnWidth(col, 122)
                items = cell_map.get((cls.id, norm_key(sub)), [])
                it = QTableWidgetItem()
                it.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                if not items:
                    missing_cells += 1
                    it.setText("—")
                    it.setBackground(QBrush(QColor("#FFF1F2")))
                    it.setForeground(QBrush(QColor("#94A3B8")))
                else:
                    a = items[0]
                    t = t_map.get(a.teacher_id)
                    pat_txt = f" · {a.distribution_pattern}" if a.distribution_pattern else (f" · {a.double_periods}đ" if a.double_periods > 0 else "")
                    it.setText(f"{t.display_short() if t else '?'}\n{a.periods}t{pat_txt}")
                    it.setBackground(QBrush(QColor(color_for_subject(sub))))
                    it.setForeground(QBrush(QColor("#0F172A")))
                self.table.setItem(r, col, it)
        self.table.blockSignals(False)
        self.lbl_stats.setText(f"{len(self._classes)} lớp × {len(self._subjects)} môn · Tổng {project.total_assigned_periods()} tiết · {missing_cells} ô trống")

    def _on_cell_clicked(self, row: int, col: int) -> None:
        if col < 2 or row < 0 or row >= len(self._classes) or not self.project.teachers:
            return
        cls = self._classes[row]
        sub = self._subjects[col - 2]
        existing = next((a for a in self.project.assignments if a.class_id == cls.id and norm_key(a.subject) == norm_key(sub)), None)
        dlg = _CellAssignDialog(self.project, cls, sub, existing, self)
        if not dlg.exec():
            return
        if dlg.deleted and existing:
            self.project.assignments = [a for a in self.project.assignments if a.id != existing.id]
        else:
            tid = str(dlg.cb_teacher.currentData() or "")
            if existing:
                existing.teacher_id = tid
                existing.periods = dlg.sp_periods.value()
                existing.distribution_pattern = str(dlg.cb_pattern.currentData() or "")
                existing.room_need = dlg.ed_room.text().strip()
            else:
                self.project.assignments.append(
                    Assignment(
                        id=new_id("pc"),
                        class_id=cls.id,
                        teacher_id=tid,
                        subject=sub,
                        periods=dlg.sp_periods.value(),
                        distribution_pattern=str(dlg.cb_pattern.currentData() or ""),
                        room_need=dlg.ed_room.text().strip(),
                    )
                )
        self.load_from_project(self.project)
        self.changed.emit()
