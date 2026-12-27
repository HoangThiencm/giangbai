"""Bước 1 (Dialog / Panel gọn 3 tab con, 0 thanh cuộn dài): Trường, Điểm trường, Khung tiết & Tiết cố định."""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFormLayout,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from core.models import (
    ALL_DAYS,
    CAMPUS_TRAVEL_POLICIES,
    DAY_LABELS,
    SCHOOL_OPERATING_MODES,
    Campus,
    FixedSlot,
    TkbProject,
    new_id,
)


class _NoWheelSpinBox(QSpinBox):
    """SpinBox không bị đổi số ngoài ý muốn khi cuộn chuột."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

    def wheelEvent(self, event) -> None:
        if self.hasFocus():
            super().wheelEvent(event)
        else:
            event.ignore()


class TabSchool(QWidget):
    project_changed = Signal()
    request_open_lock_grid = Signal()

    def __init__(self, project: TkbProject, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.project = project
        self._loading = False
        self._build_ui()
        self.load_from_project(project)

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(10, 8, 10, 10)
        root.setSpacing(8)

        # Chia thành 3 tab ngang gọn gàng — 100% vừa khung màn hình, KHÔNG phải cuộn dài!
        self.inner_tabs = QTabWidget()
        self.inner_tabs.addTab(self._build_grid_tab(), "🕒 1. Khung ngày học · Số tiết Sáng/Chiều")
        self.inner_tabs.addTab(self._build_info_campus_tab(), "🏫 2. Điểm trường / Phân hiệu · Mô hình học")
        self.inner_tabs.addTab(self._build_fixed_tab(), "📌 3. Tiết cố định (SHL, Chào cờ)")
        root.addWidget(self.inner_tabs, 1)

        # Kết nối tín hiệu lưu tức thì
        for w in (self.ed_school, self.ed_year, self.ed_batch, self.ed_date, self.ed_principal):
            w.textChanged.connect(self._save_basic_fields)
        self.cb_level.currentIndexChanged.connect(self._save_basic_fields)
        self.cb_operating.currentIndexChanged.connect(self._save_basic_fields)
        self.cb_travel_policy.currentIndexChanged.connect(self._save_basic_fields)
        self.sp_min_gap.valueChanged.connect(self._save_basic_fields)
        self.chk_forbid_cross_day.toggled.connect(self._save_basic_fields)
        self.chk_group_branch.toggled.connect(self._save_basic_fields)
        self.tbl_campuses.itemChanged.connect(self._save_campuses_table)

    def _build_grid_tab(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(10, 10, 10, 10)
        lay.setSpacing(8)

        preset_grid = QGridLayout()
        preset_grid.setSpacing(6)
        preset_grid.addWidget(QLabel("Khung chuẩn:"), 0, 0)
        presets = [
            ("Sáng 1–4 · Chiều 7–10 (T2–T6)", "s1_4_c7_10"),
            ("Sáng 1–4 · Chiều 7–10 (Nghỉ chiều T7)", "s1_4_c7_10_t7"),
            ("Sáng 1–5 · Chiều 6–10 (T2–T6)", "s1_5_c6_10"),
            ("Sáng 1–5 · Chiều 1–5 (2 ca T2–T7)", "s1_5_c1_5_2ca"),
            ("Sáng 1–5 · Chiều 1–4 (T2–T7)", "s1_5_c1_4"),
        ]
        for idx_p, (label, pid) in enumerate(presets):
            b = QPushButton(label)
            b.clicked.connect(lambda _c=False, p=pid: self._apply_preset(p))
            row_p = idx_p // 3
            col_p = (idx_p % 3) + 1
            preset_grid.addWidget(b, row_p, col_p)
        preset_grid.setColumnStretch(4, 1)
        lay.addLayout(preset_grid)

        cfg_bar = QHBoxLayout()
        cfg_bar.addWidget(QLabel("Ngày học:"))
        self.day_checks: dict[str, QCheckBox] = {}
        for d in ALL_DAYS:
            chk = QCheckBox(DAY_LABELS[d])
            chk.toggled.connect(self._sync_time_grid_inputs)
            self.day_checks[d] = chk
            cfg_bar.addWidget(chk)
        cfg_bar.addSpacing(16)

        self.sp_m_from = _NoWheelSpinBox()
        self.sp_m_to = _NoWheelSpinBox()
        self.sp_a_from = _NoWheelSpinBox()
        self.sp_a_to = _NoWheelSpinBox()
        for sp in (self.sp_m_from, self.sp_m_to, self.sp_a_from, self.sp_a_to):
            sp.setRange(1, 12)
            sp.setFixedWidth(58)
            sp.valueChanged.connect(self._sync_time_grid_inputs)

        cfg_bar.addWidget(QLabel("Sáng:"))
        cfg_bar.addWidget(self.sp_m_from)
        cfg_bar.addWidget(QLabel("–"))
        cfg_bar.addWidget(self.sp_m_to)
        cfg_bar.addSpacing(10)
        cfg_bar.addWidget(QLabel("Chiều:"))
        cfg_bar.addWidget(self.sp_a_from)
        cfg_bar.addWidget(QLabel("–"))
        cfg_bar.addWidget(self.sp_a_to)
        cfg_bar.addStretch(1)
        lay.addLayout(cfg_bar)

        # Đã bỏ lưới khóa ô trùng lặp ở đây -> dẫn thẳng sang 1 lưới khóa duy nhất (Toàn trường · Khối · Lớp)
        note_box = QGroupBox("Khóa tiết nghỉ theo Toàn trường · Khối · Lớp")
        nl = QVBoxLayout(note_box)
        nl.setContentsMargins(16, 18, 16, 16)
        nl.setSpacing(10)
        lbl_note = QLabel(
            "Để tránh nhầm lẫn giữa khóa toàn trường và khóa từng Khối/Lớp (VD: Khối 8–9 nghỉ Chiều T5, T6), "
            "toàn bộ lưới khóa tiết trực quan được quản lý tập trung tại một nơi duy nhất ở mục «⚖ Ràng buộc · Khóa tiết»."
        )
        lbl_note.setWordWrap(True)
        nl.addWidget(lbl_note)
        btn_go_lock = QPushButton("🚫 Mở Lưới Khóa tiết Toàn trường · Khối · Lớp →")
        btn_go_lock.setProperty("class", "primary")
        btn_go_lock.setFixedHeight(38)
        btn_go_lock.clicked.connect(self.request_open_lock_grid.emit)
        btn_row = QHBoxLayout()
        btn_row.addWidget(btn_go_lock)
        btn_row.addStretch(1)
        nl.addLayout(btn_row)
        lay.addWidget(note_box)
        lay.addStretch(1)
        return w

    def _build_info_campus_tab(self) -> QWidget:
        w = QWidget()
        top_row = QHBoxLayout(w)
        top_row.setContentsMargins(10, 10, 10, 10)
        top_row.setSpacing(12)

        info_box = QGroupBox("Thông tin Nhà trường và Đợt xếp TKB")
        info_form = QFormLayout(info_box)
        self.ed_school = QLineEdit()
        self.ed_year = QLineEdit()
        self.ed_batch = QLineEdit()
        self.ed_date = QLineEdit()
        self.ed_date.setPlaceholderText("VD: 14/12/2026")
        self.ed_principal = QLineEdit()
        self.ed_principal.setPlaceholderText("Họ tên Hiệu trưởng (in trên bản Word)")
        self.cb_level = QComboBox()
        self.cb_level.addItem("Tiểu học (Lớp 1–5)", "TieuHoc")
        self.cb_level.addItem("THCS (Lớp 6–9)", "THCS")
        self.cb_level.addItem("THPT (Lớp 10–12)", "THPT")

        info_form.addRow("Tên trường:", self.ed_school)
        info_form.addRow("Năm học:", self.ed_year)
        info_form.addRow("Đợt xếp:", self.ed_batch)
        info_form.addRow("Áp dụng từ ngày:", self.ed_date)
        info_form.addRow("Hiệu trưởng:", self.ed_principal)
        info_form.addRow("Cấp học:", self.cb_level)
        top_row.addWidget(info_box, 1)

        mode_box = QGroupBox("Mô hình Học (2 ca / 2 buổi) và Danh sách Điểm trường")
        mode_lay = QVBoxLayout(mode_box)
        self.cb_operating = QComboBox()
        for k, lbl in SCHOOL_OPERATING_MODES.items():
            self.cb_operating.addItem(lbl, k)
        mode_lay.addWidget(QLabel("Chế độ vận hành nhà trường:"))
        mode_lay.addWidget(self.cb_operating)

        btn_apply_mode = QPushButton("Áp dụng buổi học hàng loạt cho toàn bộ lớp hiện có")
        btn_apply_mode.clicked.connect(self._apply_mode_to_classes)
        mode_lay.addWidget(btn_apply_mode)

        lbl_cp_title = QLabel("Điểm trường / Phân hiệu (1 điểm = không phân hiệu; thêm điểm thứ 2 = tự mở ràng buộc phân hiệu):")
        lbl_cp_title.setWordWrap(True)
        lbl_cp_title.setStyleSheet("font-weight: 700; margin-top: 6px;")
        mode_lay.addWidget(lbl_cp_title)

        self.tbl_campuses = QTableWidget(0, 3)
        self.tbl_campuses.setHorizontalHeaderLabels(["Tên điểm trường / phân hiệu", "Ký hiệu", "Địa chỉ / Ghi chú"])
        self.tbl_campuses.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tbl_campuses.setMaximumHeight(130)
        mode_lay.addWidget(self.tbl_campuses)

        cp_btns = QHBoxLayout()
        btn_add_cp = QPushButton("+ Thêm phân hiệu / điểm trường")
        btn_add_cp.clicked.connect(self._add_campus)
        btn_del_cp = QPushButton("Xóa phân hiệu chọn")
        btn_del_cp.setProperty("class", "danger")
        btn_del_cp.clicked.connect(self._remove_campus)
        cp_btns.addWidget(btn_add_cp)
        cp_btns.addWidget(btn_del_cp)
        cp_btns.addStretch(1)
        mode_lay.addLayout(cp_btns)

        self.campus_panel = QWidget()
        cp_lay = QVBoxLayout(self.campus_panel)
        cp_lay.setContentsMargins(0, 4, 0, 0)
        cp_lay.setSpacing(6)
        cp_form = QHBoxLayout()
        self.cb_travel_policy = QComboBox()
        for k, lbl in CAMPUS_TRAVEL_POLICIES.items():
            self.cb_travel_policy.addItem(lbl, k)
        cp_form.addWidget(QLabel("Di chuyển GV giữa phân hiệu:"), 0)
        cp_form.addWidget(self.cb_travel_policy, 1)
        self.sp_min_gap = _NoWheelSpinBox()
        self.sp_min_gap.setRange(1, 3)
        self.sp_min_gap.setPrefix("Đệm ")
        self.sp_min_gap.setSuffix(" tiết")
        cp_form.addWidget(self.sp_min_gap)
        cp_lay.addLayout(cp_form)

        self.chk_forbid_cross_day = QCheckBox("Cấm GV sáng dạy phân hiệu này, chiều sang phân hiệu khác")
        cp_lay.addWidget(self.chk_forbid_cross_day)
        self.chk_group_branch = QCheckBox("Ưu tiên gom tiết dạy phân hiệu phụ vào ít ngày nhất")
        cp_lay.addWidget(self.chk_group_branch)
        mode_lay.addWidget(self.campus_panel)
        mode_lay.addStretch(1)
        top_row.addWidget(mode_box, 1)
        return w

    def _build_fixed_tab(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(10, 10, 10, 10)
        lay.setSpacing(8)

        fx_btns = QHBoxLayout()
        fx_btns.addWidget(QLabel("Các tiết cố định toàn trường (Chào cờ, Sinh hoạt lớp gắn GVCN, HĐTN tập trung...):"), 1)
        btn_add_fx = QPushButton("+ Thêm tiết cố định")
        btn_add_fx.setProperty("class", "primary")
        btn_add_fx.clicked.connect(self._add_fixed_slot)
        btn_del_fx = QPushButton("Xóa tiết cố định chọn")
        btn_del_fx.setProperty("class", "danger")
        btn_del_fx.clicked.connect(self._remove_fixed_slot)
        fx_btns.addWidget(btn_add_fx)
        fx_btns.addWidget(btn_del_fx)
        lay.addLayout(fx_btns)

        self.tbl_fixed = QTableWidget(0, 6)
        self.tbl_fixed.setHorizontalHeaderLabels(["Tên tiết", "Thứ", "Buổi", "Tiết", "Áp dụng cho", "Chiếm lịch GVCN?"])
        self.tbl_fixed.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        lay.addWidget(self.tbl_fixed, 1)
        return w

    def load_from_project(self, project: TkbProject) -> None:
        self.project = project
        self._loading = True
        sc = project.school
        self.ed_school.setText(sc.school_name)
        self.ed_year.setText(sc.school_year)
        self.ed_batch.setText(sc.batch_name)
        self.ed_date.setText(sc.effective_date)
        self.ed_principal.setText(sc.principal_name)
        idx = self.cb_level.findData(sc.education_level)
        if idx >= 0:
            self.cb_level.setCurrentIndex(idx)
        idx = self.cb_operating.findData(sc.operating_mode)
        if idx >= 0:
            self.cb_operating.setCurrentIndex(idx)
        sc.sync_campus_flag()
        self.campus_panel.setVisible(sc.has_campuses)

        idx = self.cb_travel_policy.findData(sc.campus_travel.policy)
        if idx >= 0:
            self.cb_travel_policy.setCurrentIndex(idx)
        self.sp_min_gap.setValue(max(1, sc.campus_travel.min_gap_periods))
        self.sp_min_gap.setVisible(sc.campus_travel.policy == "min_gap")
        self.chk_forbid_cross_day.setChecked(sc.campus_travel.forbid_cross_session_same_day)
        self.chk_group_branch.setChecked(sc.campus_travel.prefer_group_branch_days)
        self._render_campuses_table()

        grid = sc.time_grid
        for d, chk in self.day_checks.items():
            chk.setChecked(d in grid.days)
        self.sp_m_from.setValue(max(1, grid.morning_from))
        self.sp_m_to.setValue(max(1, grid.morning_to))
        self.sp_a_from.setValue(max(1, grid.afternoon_from))
        self.sp_a_to.setValue(max(1, grid.afternoon_to))
        self._render_fixed_table()
        self._loading = False

    def _save_basic_fields(self) -> None:
        if self._loading:
            return
        sc = self.project.school
        sc.school_name = self.ed_school.text().strip()
        sc.school_year = self.ed_year.text().strip()
        sc.batch_name = self.ed_batch.text().strip()
        sc.effective_date = self.ed_date.text().strip()
        sc.principal_name = self.ed_principal.text().strip()
        sc.education_level = str(self.cb_level.currentData())
        sc.operating_mode = str(self.cb_operating.currentData())
        sc.campus_travel.policy = str(self.cb_travel_policy.currentData())
        self.sp_min_gap.setVisible(sc.campus_travel.policy == "min_gap")
        sc.campus_travel.min_gap_periods = int(self.sp_min_gap.value())
        sc.campus_travel.forbid_cross_session_same_day = self.chk_forbid_cross_day.isChecked()
        sc.campus_travel.prefer_group_branch_days = self.chk_group_branch.isChecked()
        self.project_changed.emit()

    def _render_campuses_table(self) -> None:
        self.tbl_campuses.blockSignals(True)
        cps = self.project.school.campuses
        self.tbl_campuses.setRowCount(len(cps))
        for r, cp in enumerate(cps):
            self.tbl_campuses.setItem(r, 0, QTableWidgetItem(cp.name))
            self.tbl_campuses.setItem(r, 1, QTableWidgetItem(cp.short_name))
            self.tbl_campuses.setItem(r, 2, QTableWidgetItem(cp.address))
        self.tbl_campuses.blockSignals(False)

    def _save_campuses_table(self) -> None:
        if self._loading:
            return
        for r, cp in enumerate(self.project.school.campuses):
            if r < self.tbl_campuses.rowCount():
                i0 = self.tbl_campuses.item(r, 0)
                i1 = self.tbl_campuses.item(r, 1)
                i2 = self.tbl_campuses.item(r, 2)
                cp.name = i0.text().strip() if i0 else cp.name
                cp.short_name = i1.text().strip() if i1 else cp.short_name
                cp.address = i2.text().strip() if i2 else cp.address
        self.project_changed.emit()

    def _add_campus(self) -> None:
        idx = len(self.project.school.campuses)
        self.project.school.campuses.append(Campus(id=new_id("cp"), name=f"Phân hiệu {idx}", short_name=f"PH{idx}", is_main=False))
        self.project.school.sync_campus_flag()
        self.campus_panel.setVisible(self.project.school.has_campuses)
        self._render_campuses_table()
        self.project_changed.emit()

    def _remove_campus(self) -> None:
        row = self.tbl_campuses.currentRow()
        if row <= 0 or row >= len(self.project.school.campuses):
            QMessageBox.information(self, "Lưu ý", "Chọn 1 phân hiệu phụ (không xóa Điểm chính) để xóa.")
            return
        removed = self.project.school.campuses.pop(row)
        main_id = self.project.school.default_campus_id()
        for c in self.project.classes:
            if c.campus_id == removed.id:
                c.campus_id = main_id
        for rm in self.project.rooms:
            if rm.campus_id == removed.id:
                rm.campus_id = main_id
        self.project.school.sync_campus_flag()
        self.campus_panel.setVisible(self.project.school.has_campuses)
        self._render_campuses_table()
        self.project_changed.emit()

    def _apply_mode_to_classes(self) -> None:
        mode = str(self.cb_operating.currentData())
        if not self.project.classes:
            return
        if mode == "two_sessions":
            for c in self.project.classes:
                c.study_mode = "both"
            QMessageBox.information(self, "Đã áp dụng", f"Đã chuyển toàn bộ {len(self.project.classes)} lớp sang chế độ Học 2 buổi/ngày.")
        elif mode == "two_shifts":
            for c in self.project.classes:
                g = int(c.grade) if c.grade.isdigit() else 6
                c.study_mode = "morning" if g in (6, 9, 10, 12, 1, 2, 5) else "afternoon"
            QMessageBox.information(self, "Đã áp dụng", "Đã chia 2 ca Sáng / Chiều theo khối.")
        self.project_changed.emit()

    def _apply_preset(self, preset_id: str) -> None:
        self.project.school.time_grid.apply_preset(preset_id)
        self.load_from_project(self.project)
        self.project_changed.emit()

    def _sync_time_grid_inputs(self) -> None:
        if self._loading:
            return
        grid = self.project.school.time_grid
        days = [d for d in ALL_DAYS if self.day_checks[d].isChecked()]
        if not days:
            days = ["T2"]
        grid.days = days
        grid.morning_from = self.sp_m_from.value()
        grid.morning_to = self.sp_m_to.value()
        grid.afternoon_from = self.sp_a_from.value()
        grid.afternoon_to = self.sp_a_to.value()
        self.project_changed.emit()

    def _render_fixed_table(self) -> None:
        fxs = self.project.school.time_grid.fixed_slots
        self.tbl_fixed.setRowCount(len(fxs))
        scopes = [
            ("all", "Tất cả lớp phù hợp buổi"),
            ("morning_classes", "Các lớp ca Sáng"),
            ("afternoon_classes", "Các lớp ca Chiều"),
            ("two_session_classes", "Các lớp học 2 buổi"),
        ]
        for r, fx in enumerate(fxs):
            ed = QLineEdit(fx.label)
            ed.textChanged.connect(lambda val, obj=fx: self._update_fx(obj, "label", val))
            self.tbl_fixed.setCellWidget(r, 0, ed)

            cb_d = QComboBox()
            for d in ALL_DAYS:
                cb_d.addItem(DAY_LABELS[d], d)
            cb_d.setCurrentIndex(max(0, cb_d.findData(fx.day)))
            cb_d.currentIndexChanged.connect(lambda _i, obj=fx, c=cb_d: self._update_fx(obj, "day", c.currentData()))
            self.tbl_fixed.setCellWidget(r, 1, cb_d)

            cb_s = QComboBox()
            cb_s.addItem("Sáng", "morning")
            cb_s.addItem("Chiều", "afternoon")
            cb_s.setCurrentIndex(0 if fx.session == "morning" else 1)
            cb_s.currentIndexChanged.connect(lambda _i, obj=fx, c=cb_s: self._update_fx(obj, "session", c.currentData()))
            self.tbl_fixed.setCellWidget(r, 2, cb_s)

            sp_p = _NoWheelSpinBox()
            sp_p.setRange(1, 12)
            sp_p.setValue(fx.period)
            sp_p.valueChanged.connect(lambda val, obj=fx: self._update_fx(obj, "period", val))
            self.tbl_fixed.setCellWidget(r, 3, sp_p)

            cb_sc = QComboBox()
            for k, lbl in scopes:
                cb_sc.addItem(lbl, k)
            cb_sc.setCurrentIndex(max(0, cb_sc.findData(fx.scope)))
            cb_sc.currentIndexChanged.connect(lambda _i, obj=fx, c=cb_sc: self._update_fx(obj, "scope", c.currentData()))
            self.tbl_fixed.setCellWidget(r, 4, cb_sc)

            chk = QCheckBox("Gắn GVCN")
            chk.setChecked(fx.use_homeroom_teacher)
            chk.toggled.connect(lambda val, obj=fx: self._update_fx(obj, "use_homeroom_teacher", val))
            self.tbl_fixed.setCellWidget(r, 5, chk)
            self.tbl_fixed.setRowHeight(r, 34)

    def _update_fx(self, fx: FixedSlot, attr: str, value) -> None:
        if self._loading:
            return
        setattr(fx, attr, value)
        self.project_changed.emit()

    def _add_fixed_slot(self) -> None:
        grid = self.project.school.time_grid
        self.project.school.time_grid.fixed_slots.append(
            FixedSlot(
                id=new_id("fx"),
                label="Sinh hoạt lớp",
                day=grid.days[-1] if grid.days else "T6",
                session="morning",
                period=grid.morning_to,
                scope="all",
                use_homeroom_teacher=True,
            )
        )
        self._render_fixed_table()
        self.project_changed.emit()

    def _remove_fixed_slot(self) -> None:
        row = self.tbl_fixed.currentRow()
        fxs = self.project.school.time_grid.fixed_slots
        if 0 <= row < len(fxs):
            fxs.pop(row)
            self._render_fixed_table()
            self.project_changed.emit()
