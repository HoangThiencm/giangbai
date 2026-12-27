"""Bước 2: Nạp Phân công chuyên môn (Excel/Word) & Quản lý GV, Lớp, Phân công, Phòng BM, Tổ CM, Môn học."""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QSplitter,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from core.curriculum import color_for_subject, default_curriculum, detect_grade_from_class
from core.models import (
    ALL_DAYS,
    DAY_LABELS,
    LEAVE_PRIORITY_LABELS,
    SESSION_PREF_LABELS,
    STUDY_MODE_LABELS,
    Assignment,
    ClassInfo,
    Department,
    Room,
    SubjectConfig,
    Teacher,
    TkbProject,
    new_id,
    slot_key,
)
from ui.widgets.assignment_matrix_widget import AssignmentMatrixWidget
from ui.widgets.import_wizard import ImportWizardDialog
from ui.widgets.slot_grid_widget import SlotGridWidget
from ui.widgets.visual_lock_grid import strip_vn


class TabData(QWidget):
    project_changed = Signal()

    def __init__(self, project: TkbProject, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.project = project
        self._loading = False
        self._current_teacher_id = ""
        self._current_dept_id = ""
        self._build_ui()
        self.load_from_project(project)

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(14, 10, 14, 12)
        root.setSpacing(10)

        # Thanh công cụ nổi bật nạp Excel / Word
        bar = QHBoxLayout()
        lbl = QLabel("Quản lý dữ liệu & Phân công chuyên môn")
        lbl.setProperty("class", "sectionTitle")
        bar.addWidget(lbl)
        bar.addStretch(1)

        btn_import = QPushButton("📥 Nạp Phân công từ Excel / Word...")
        btn_import.setProperty("class", "primary")
        btn_import.setMinimumHeight(36)
        btn_import.clicked.connect(self._open_import_wizard)
        bar.addWidget(btn_import)
        root.addLayout(bar)

        self.subtabs = QTabWidget()
        self.matrix_widget = AssignmentMatrixWidget(self.project)
        self.matrix_widget.changed.connect(self._on_matrix_changed)
        self.subtabs.addTab(self.matrix_widget, "📊 Ma trận Phân công (Lớp × Môn)")
        self.subtabs.addTab(self._build_teachers_tab(), "👩‍🏫 Giáo viên & Nguyện vọng / Lịch bận")
        self.subtabs.addTab(self._build_classes_tab(), "🏫 Lớp học")
        self.subtabs.addTab(self._build_assignments_tab(), "📋 Danh sách Phân công")
        self.subtabs.addTab(self._build_rooms_depts_tab(), "🧪 Phòng BM & Tổ CM")
        self.subtabs.addTab(self._build_subjects_tab(), "📚 Môn học & CT2018")
        root.addWidget(self.subtabs, 1)

    # ---- Subtab 1: Giáo viên & Lịch bận ----
    def _build_teachers_tab(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(8, 8, 8, 8)

        tb = QHBoxLayout()
        self.ed_search_teacher_tbl = QLineEdit()
        self.ed_search_teacher_tbl.setPlaceholderText("🔍 Tìm nhanh giáo viên theo tên hoặc môn (không cần dấu)...")
        self.ed_search_teacher_tbl.setClearButtonEnabled(True)
        self.ed_search_teacher_tbl.setMinimumWidth(280)
        self.ed_search_teacher_tbl.textChanged.connect(self._filter_teachers_table)
        tb.addWidget(self.ed_search_teacher_tbl)

        btn_add = QPushButton("+ Thêm giáo viên")
        btn_add.setProperty("class", "primary")
        btn_add.clicked.connect(self._add_teacher)
        btn_del = QPushButton("Xóa GV chọn")
        btn_del.setProperty("class", "danger")
        btn_del.clicked.connect(self._delete_teacher)
        tb.addWidget(btn_add)
        tb.addWidget(btn_del)
        tb.addStretch(1)
        self.lbl_teacher_count = QLabel("")
        self.lbl_teacher_count.setProperty("class", "muted")
        tb.addWidget(self.lbl_teacher_count)
        lay.addLayout(tb)

        splitter = QSplitter(Qt.Orientation.Horizontal)

        self.tbl_teachers = QTableWidget(0, 7)
        self.tbl_teachers.setHorizontalHeaderLabels(["Họ tên GV", "Môn dạy", "Tổ CM", "Phân hiệu chính", "Tối đa/tuần", "Thông trưa?", "Tổng phân công"])
        self.tbl_teachers.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tbl_teachers.setAlternatingRowColors(True)
        self.tbl_teachers.itemSelectionChanged.connect(self._on_teacher_selected)
        splitter.addWidget(self.tbl_teachers)

        right = QGroupBox("Ràng buộc CỨNG & Nguyện vọng nghỉ của Giáo viên đang chọn")
        rlay = QVBoxLayout(right)
        self.lbl_sel_teacher = QLabel("Chọn 1 giáo viên bên trái để cài đặt khóa cứng (Đỏ), tránh mềm (Vàng) hoặc nguyện vọng nghỉ 1 ngày.")
        self.lbl_sel_teacher.setWordWrap(True)
        rlay.addWidget(self.lbl_sel_teacher)

        # Thanh cài đặt nhanh 1-click (VD: Chỉ dạy Sáng + Nghỉ cứng Thứ 2 = Sáng T3..T6!)
        qbar1 = QHBoxLayout()
        btn_only_m = QPushButton("☀ Chỉ dạy Sáng")
        btn_only_m.setToolTip("Khóa cứng toàn bộ buổi Chiều cho GV này")
        btn_only_m.clicked.connect(lambda: self._quick_lock_teacher("only_morning"))
        btn_only_a = QPushButton("🌇 Chỉ dạy Chiều")
        btn_only_a.setToolTip("Khóa cứng toàn bộ buổi Sáng cho GV này")
        btn_only_a.clicked.connect(lambda: self._quick_lock_teacher("only_afternoon"))
        self.cb_quick_day = QComboBox()
        for d in ALL_DAYS:
            self.cb_quick_day.addItem(f"Nghỉ cứng {DAY_LABELS[d]}", d)
        btn_lock_d = QPushButton("🔒 Khóa ngày")
        btn_lock_d.clicked.connect(lambda: self._quick_lock_teacher("lock_day"))
        qbar1.addWidget(btn_only_m)
        qbar1.addWidget(btn_only_a)
        qbar1.addWidget(self.cb_quick_day)
        qbar1.addWidget(btn_lock_d)
        rlay.addLayout(qbar1)

        # Thanh Nguyện vọng nghỉ phân cấp & tránh đầu/cuối buổi
        qbar2 = QHBoxLayout()
        self.cb_leave_prio = QComboBox()
        for k, lbl in LEAVE_PRIORITY_LABELS.items():
            self.cb_leave_prio.addItem(lbl, k)
        self.cb_leave_prio.currentIndexChanged.connect(self._save_selected_teacher_prefs)
        self.chk_t_avoid_t1 = QCheckBox("Tránh T1 sáng")
        self.chk_t_avoid_t1.toggled.connect(self._save_selected_teacher_prefs)
        self.chk_t_avoid_last = QCheckBox("Tránh tiết cuối")
        self.chk_t_avoid_last.toggled.connect(self._save_selected_teacher_prefs)
        self.sp_t_max_days = QSpinBox()
        self.sp_t_max_days.setRange(0, 6)
        self.sp_t_max_days.setSpecialValueText("Số ngày: Tự do")
        self.sp_t_max_days.setPrefix("Tối đa ")
        self.sp_t_max_days.setSuffix(" ngày")
        self.sp_t_max_days.valueChanged.connect(self._save_selected_teacher_prefs)
        qbar2.addWidget(self.cb_leave_prio, 1)
        qbar2.addWidget(self.sp_t_max_days)
        qbar2.addWidget(self.chk_t_avoid_t1)
        qbar2.addWidget(self.chk_t_avoid_last)
        rlay.addLayout(qbar2)

        self.teacher_grid = SlotGridWidget(tri_state=True)
        self.teacher_grid.changed.connect(self._on_teacher_grid_changed)
        rlay.addWidget(self.teacher_grid, 1)
        splitter.addWidget(right)
        splitter.setSizes([580, 480])
        lay.addWidget(splitter, 1)
        return w

    # ---- Subtab 2: Lớp học ----
    def _build_classes_tab(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(8, 8, 8, 8)
        tb = QHBoxLayout()
        btn_add = QPushButton("+ Thêm lớp")
        btn_add.setProperty("class", "primary")
        btn_add.clicked.connect(self._add_class)
        btn_del = QPushButton("Xóa lớp chọn")
        btn_del.setProperty("class", "danger")
        btn_del.clicked.connect(self._delete_class)
        tb.addWidget(btn_add)
        tb.addWidget(btn_del)
        tb.addStretch(1)
        lay.addLayout(tb)

        self.tbl_classes = QTableWidget(0, 7)
        self.tbl_classes.setHorizontalHeaderLabels(["Tên lớp", "Khối", "Buổi học", "Phân hiệu", "Phòng học lớp", "GV Chủ nhiệm", "Tổng tiết"])
        self.tbl_classes.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tbl_classes.setAlternatingRowColors(True)
        lay.addWidget(self.tbl_classes, 1)
        return w

    # ---- Subtab 3: Bảng Phân công (nhẹ siêu tốc, chỉnh trực tiếp dòng đang chọn) ----
    def _build_assignments_tab(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(8, 8, 8, 8)
        tb = QHBoxLayout()
        self.ed_filter_pc = QLineEdit()
        self.ed_filter_pc.setPlaceholderText("Lọc nhanh theo lớp, môn hoặc tên GV...")
        self.ed_filter_pc.textChanged.connect(self._render_assignments_table)
        tb.addWidget(self.ed_filter_pc, 1)
        btn_add = QPushButton("+ Thêm phân công")
        btn_add.setProperty("class", "primary")
        btn_add.clicked.connect(self._add_assignment)
        btn_del = QPushButton("Xóa dòng chọn")
        btn_del.setProperty("class", "danger")
        btn_del.clicked.connect(self._delete_assignment)
        tb.addWidget(btn_add)
        tb.addWidget(btn_del)
        lay.addLayout(tb)

        self.tbl_assignments = QTableWidget(0, 7)
        self.tbl_assignments.setHorizontalHeaderLabels(["Lớp", "Môn học", "Giáo viên", "Tiết/tuần", "Cặp tiết đôi", "Phòng BM", "Ưu tiên buổi"])
        self.tbl_assignments.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tbl_assignments.setAlternatingRowColors(True)
        self.tbl_assignments.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.tbl_assignments.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.tbl_assignments.itemSelectionChanged.connect(self._on_assignment_selected)
        lay.addWidget(self.tbl_assignments, 1)

        # Thanh chỉnh nhanh dòng phân công đang chọn (gọn 2 hàng, không đẩy tràn mép màn hình)
        edit_box = QGroupBox("Chỉnh sửa nhanh dòng phân công đang chọn")
        eb = QGridLayout(edit_box)
        eb.setSpacing(6)
        self.pc_cb_cls = QComboBox()
        self.pc_ed_sub = QLineEdit()
        self.pc_ed_sub.setPlaceholderText("Môn học")
        self.pc_cb_teacher = QComboBox()
        self.pc_sp_periods = QSpinBox()
        self.pc_sp_periods.setRange(1, 20)
        self.pc_sp_periods.setPrefix("Tiết: ")
        self.pc_sp_double = QSpinBox()
        self.pc_sp_double.setRange(-1, 5)
        self.pc_sp_double.setSpecialValueText("Đôi: Theo môn")
        self.pc_sp_double.setPrefix("Đôi: ")
        self.pc_ed_room = QLineEdit()
        self.pc_ed_room.setPlaceholderText("Phòng BM")
        self.pc_cb_pref = QComboBox()
        self.pc_cb_pref.addItem("Buổi: Theo môn", "")
        for k, lbl in SESSION_PREF_LABELS.items():
            self.pc_cb_pref.addItem(lbl, k)
        btn_apply_pc = QPushButton("✓ Cập nhật dòng")
        btn_apply_pc.setProperty("class", "primary")
        btn_apply_pc.clicked.connect(self._apply_assignment_editor)

        wgs = (self.pc_cb_cls, self.pc_ed_sub, self.pc_cb_teacher, self.pc_sp_periods, self.pc_sp_double, self.pc_ed_room, self.pc_cb_pref, btn_apply_pc)
        for i_w, wg in enumerate(wgs):
            eb.addWidget(wg, i_w // 4, i_w % 4)
        lay.addWidget(edit_box)
        return w

    # ---- Subtab 4: Phòng BM & Tổ CM ----
    def _build_rooms_depts_tab(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(8, 8, 8, 8)
        splitter = QSplitter(Qt.Orientation.Horizontal)

        # Trái: Phòng bộ môn
        rm_box = QGroupBox("Phòng bộ môn & Sân tập (có Sức chứa & Phân hiệu)")
        rm_lay = QVBoxLayout(rm_box)
        rm_tb = QHBoxLayout()
        btn_add_r = QPushButton("+ Thêm phòng BM")
        btn_add_r.setProperty("class", "primary")
        btn_add_r.clicked.connect(self._add_room)
        btn_del_r = QPushButton("Xóa phòng")
        btn_del_r.setProperty("class", "danger")
        btn_del_r.clicked.connect(self._delete_room)
        rm_tb.addWidget(btn_add_r)
        rm_tb.addWidget(btn_del_r)
        rm_tb.addStretch(1)
        rm_lay.addLayout(rm_tb)

        self.tbl_rooms = QTableWidget(0, 4)
        self.tbl_rooms.setHorizontalHeaderLabels(["Tên phòng", "Môn áp dụng (phẩy)", "Sức chứa (lớp)", "Phân hiệu"])
        self.tbl_rooms.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        rm_lay.addWidget(self.tbl_rooms, 1)
        splitter.addWidget(rm_box)

        # Phải: Tổ CM & lịch họp tổ
        dp_box = QGroupBox("Tổ chuyên môn & Lịch họp tổ (tự động khóa đồng loạt cả Tổ)")
        dp_lay = QVBoxLayout(dp_box)
        dp_tb = QHBoxLayout()
        btn_add_d = QPushButton("+ Thêm Tổ CM")
        btn_add_d.setProperty("class", "primary")
        btn_add_d.clicked.connect(self._add_dept)
        btn_del_d = QPushButton("Xóa Tổ")
        btn_del_d.setProperty("class", "danger")
        btn_del_d.clicked.connect(self._delete_dept)
        dp_tb.addWidget(btn_add_d)
        dp_tb.addWidget(btn_del_d)
        dp_tb.addStretch(1)
        dp_lay.addLayout(dp_tb)

        self.tbl_depts = QTableWidget(0, 2)
        self.tbl_depts.setHorizontalHeaderLabels(["Tên Tổ chuyên môn", "Số tiết họp tổ"])
        self.tbl_depts.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tbl_depts.setMaximumHeight(160)
        self.tbl_depts.itemSelectionChanged.connect(self._on_dept_selected)
        dp_lay.addWidget(self.tbl_depts)

        self.lbl_sel_dept = QLabel("Chọn 1 Tổ CM để bấm chọn giờ họp tổ trên lưới bên dưới.")
        self.lbl_sel_dept.setProperty("class", "muted")
        dp_lay.addWidget(self.lbl_sel_dept)
        self.dept_grid = SlotGridWidget(tri_state=False, title_hint="Click ô để đặt giờ họp Tổ CM (Đỏ = họp tổ, không xếp tiết dạy cho GV trong tổ)")
        self.dept_grid.changed.connect(self._on_dept_grid_changed)
        dp_lay.addWidget(self.dept_grid, 1)
        splitter.addWidget(dp_box)
        splitter.setSizes([520, 520])
        lay.addWidget(splitter, 1)
        return w

    # ---- Subtab 5: Môn học ----
    def _build_subjects_tab(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(8, 8, 8, 8)
        tb = QHBoxLayout()
        btn_seed = QPushButton("📚 Nạp khung CT GDPT 2018 mặc định")
        btn_seed.clicked.connect(self._seed_curriculum)
        btn_add = QPushButton("+ Thêm môn")
        btn_add.setProperty("class", "primary")
        btn_add.clicked.connect(self._add_subject)
        btn_del = QPushButton("Xóa môn chọn")
        btn_del.setProperty("class", "danger")
        btn_del.clicked.connect(self._delete_subject)
        tb.addWidget(btn_seed)
        tb.addWidget(btn_add)
        tb.addWidget(btn_del)
        tb.addStretch(1)
        lay.addLayout(tb)

        self.tbl_subjects = QTableWidget(0, 7)
        self.tbl_subjects.setHorizontalHeaderLabels(["Tên môn", "Phòng BM mặc định", "Tiết đôi", "Tối đa/ngày", "Ưu tiên buổi", "Môn nặng?", "Tránh nắng/trưa (TD)?"])
        self.tbl_subjects.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tbl_subjects.setAlternatingRowColors(True)
        lay.addWidget(self.tbl_subjects, 1)
        return w

    # ------------------------------------------------------------------
    # Render toàn bộ dữ liệu từ project
    # ------------------------------------------------------------------
    def load_from_project(self, project: TkbProject) -> None:
        self.project = project
        self._loading = True
        self.matrix_widget.load_from_project(project)
        self._render_teachers_table()
        self._render_classes_table()
        self._render_assignments_table()
        self._render_rooms_table()
        self._render_depts_table()
        self._render_subjects_table()
        self._loading = False

    def _on_matrix_changed(self) -> None:
        self._render_assignments_table()
        self._render_teachers_table()
        self._render_classes_table()
        self.project_changed.emit()

    def _open_import_wizard(self) -> None:
        dlg = ImportWizardDialog(self.project, self)
        if dlg.exec() and dlg.applied_stats:
            st = dlg.applied_stats
            self.load_from_project(self.project)
            self.project_changed.emit()
            QMessageBox.information(
                self,
                "Nạp dữ liệu thành công",
                f"Đã thêm mới:\n"
                f"• {st['teachers_added']} giáo viên\n"
                f"• {st['classes_added']} lớp học\n"
                f"• {st['assignments_added']} dòng phân công\n"
                f"• {st['departments_added']} tổ chuyên môn",
            )

    def _render_teachers_table(self) -> None:
        load_map: dict[str, int] = {}
        for a in self.project.assignments:
            load_map[a.teacher_id] = load_map.get(a.teacher_id, 0) + a.periods

        self.tbl_teachers.setRowCount(len(self.project.teachers))
        self.tbl_teachers.setColumnHidden(3, not self.project.school.has_campuses)
        self.lbl_teacher_count.setText(f"Tổng: {len(self.project.teachers)} giáo viên")

        for r, t in enumerate(self.project.teachers):
            ed_name = QLineEdit(t.name)
            ed_name.textChanged.connect(lambda v, obj=t: self._upd_obj(obj, "name", v))
            self.tbl_teachers.setCellWidget(r, 0, ed_name)

            ed_sub = QLineEdit(", ".join(t.subjects))
            ed_sub.textChanged.connect(lambda v, obj=t: self._upd_obj(obj, "subjects", [x.strip() for x in v.split(",") if x.strip()]))
            self.tbl_teachers.setCellWidget(r, 1, ed_sub)

            cb_d = QComboBox()
            cb_d.addItem("— Không —", "")
            for dp in self.project.departments:
                cb_d.addItem(dp.name, dp.id)
            cb_d.setCurrentIndex(max(0, cb_d.findData(t.department_id)))
            cb_d.currentIndexChanged.connect(lambda _i, obj=t, c=cb_d: self._upd_obj(obj, "department_id", c.currentData()))
            self.tbl_teachers.setCellWidget(r, 2, cb_d)

            cb_cp = QComboBox()
            for cp in self.project.school.campuses:
                cb_cp.addItem(cp.name, cp.id)
            cb_cp.setCurrentIndex(max(0, cb_cp.findData(t.primary_campus_id)))
            cb_cp.currentIndexChanged.connect(lambda _i, obj=t, c=cb_cp: self._upd_obj(obj, "primary_campus_id", c.currentData()))
            self.tbl_teachers.setCellWidget(r, 3, cb_cp)

            sp_max = QSpinBox()
            sp_max.setRange(1, 45)
            sp_max.setValue(t.max_periods_week)
            sp_max.valueChanged.connect(lambda v, obj=t: self._upd_obj(obj, "max_periods_week", v))
            self.tbl_teachers.setCellWidget(r, 4, sp_max)

            chk_lunch = QCheckBox("Cấm thông trưa")
            chk_lunch.setChecked(t.no_cross_lunch)
            chk_lunch.toggled.connect(lambda v, obj=t: self._upd_obj(obj, "no_cross_lunch", v))
            self.tbl_teachers.setCellWidget(r, 5, chk_lunch)

            it_load = QTableWidgetItem(f"{load_map.get(t.id, 0)} tiết")
            it_load.setFlags(it_load.flags() & ~Qt.ItemFlag.ItemIsEditable)
            it_load.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.tbl_teachers.setItem(r, 6, it_load)
            self.tbl_teachers.setRowHeight(r, 34)

    def _on_teacher_selected(self) -> None:
        row = self.tbl_teachers.currentRow()
        if 0 <= row < len(self.project.teachers):
            t = self.project.teachers[row]
            self._current_teacher_id = t.id
            self._loading = True
            self.lbl_sel_teacher.setText(f"Đang chỉnh: {t.name} (Môn: {', '.join(t.subjects)} · Khóa cứng {len(t.unavailable_slots)} ô)")
            self.cb_leave_prio.setCurrentIndex(max(0, self.cb_leave_prio.findData(t.leave_priority)))
            self.sp_t_max_days.setValue(t.target_days_week)
            self.chk_t_avoid_t1.setChecked(t.avoid_first_morning)
            self.chk_t_avoid_last.setChecked(t.avoid_last_period)
            self._loading = False
            self.teacher_grid.set_data(
                self.project.school.time_grid,
                t.unavailable_slots,
                t.avoid_slots,
                respect_school_disabled=True,
            )

    def _quick_lock_teacher(self, action: str) -> None:
        if not self._current_teacher_id:
            return
        t = self.project.teacher_map().get(self._current_teacher_id)
        if not t:
            return
        grid = self.project.school.time_grid
        hard = set(t.unavailable_slots)
        if action == "only_morning":
            for d in grid.days:
                for p in grid.session_periods("afternoon"):
                    hard.add(slot_key(d, "afternoon", p))
            t.leave_priority = max(t.leave_priority, 3)
        elif action == "only_afternoon":
            for d in grid.days:
                for p in grid.session_periods("morning"):
                    hard.add(slot_key(d, "morning", p))
            t.leave_priority = max(t.leave_priority, 3)
        elif action == "lock_day":
            d = str(self.cb_quick_day.currentData() or "T2")
            for s in ("morning", "afternoon"):
                for p in grid.session_periods(s):
                    hard.add(slot_key(d, s, p))
            t.leave_priority = max(t.leave_priority, 3)
        t.unavailable_slots = sorted(hard)
        self._on_teacher_selected()
        self.project_changed.emit()

    def _save_selected_teacher_prefs(self) -> None:
        if self._loading or not self._current_teacher_id:
            return
        t = self.project.teacher_map().get(self._current_teacher_id)
        if not t:
            return
        t.leave_priority = int(self.cb_leave_prio.currentData() or 0)
        t.target_days_week = self.sp_t_max_days.value()
        t.avoid_first_morning = self.chk_t_avoid_t1.isChecked()
        t.avoid_last_period = self.chk_t_avoid_last.isChecked()
        self.project_changed.emit()

    def _on_teacher_grid_changed(self) -> None:
        if not self._current_teacher_id:
            return
        t = self.project.teacher_map().get(self._current_teacher_id)
        if not t:
            return
        hard, soft = self.teacher_grid.get_slots()
        t.unavailable_slots = hard
        t.avoid_slots = soft
        self.project_changed.emit()

    def _filter_teachers_table(self, text: str) -> None:
        q = strip_vn(text)
        for r in range(self.tbl_teachers.rowCount()):
            name_it = self.tbl_teachers.item(r, 0)
            sub_it = self.tbl_teachers.item(r, 1)
            hay = strip_vn((name_it.text() if name_it else "") + " " + (sub_it.text() if sub_it else ""))
            self.tbl_teachers.setRowHidden(r, bool(q) and q not in hay)

    def _add_teacher(self) -> None:
        self.project.teachers.append(
            Teacher(
                id=new_id("gv"),
                name=f"Giáo viên {len(self.project.teachers) + 1}",
                subjects=["Toán"],
                primary_campus_id=self.project.school.default_campus_id(),
            )
        )
        self._render_teachers_table()
        self.project_changed.emit()

    def _delete_teacher(self) -> None:
        row = self.tbl_teachers.currentRow()
        if 0 <= row < len(self.project.teachers):
            t = self.project.teachers.pop(row)
            self.project.assignments = [a for a in self.project.assignments if a.teacher_id != t.id]
            self._render_teachers_table()
            self._render_assignments_table()
            self.project_changed.emit()

    # ---- Classes ----
    def _render_classes_table(self) -> None:
        load_map: dict[str, int] = {}
        for a in self.project.assignments:
            load_map[a.class_id] = load_map.get(a.class_id, 0) + a.periods

        self.tbl_classes.setRowCount(len(self.project.classes))
        self.tbl_classes.setColumnHidden(3, not self.project.school.has_campuses)
        for r, c in enumerate(self.project.classes):
            ed_n = QLineEdit(c.name)
            ed_n.textChanged.connect(lambda v, obj=c: self._upd_class_name(obj, v))
            self.tbl_classes.setCellWidget(r, 0, ed_n)

            ed_g = QLineEdit(c.grade)
            ed_g.textChanged.connect(lambda v, obj=c: self._upd_obj(obj, "grade", v))
            self.tbl_classes.setCellWidget(r, 1, ed_g)

            cb_m = QComboBox()
            for k, lbl in STUDY_MODE_LABELS.items():
                cb_m.addItem(lbl, k)
            cb_m.setCurrentIndex(max(0, cb_m.findData(c.study_mode)))
            cb_m.currentIndexChanged.connect(lambda _i, obj=c, cb=cb_m: self._upd_obj(obj, "study_mode", cb.currentData()))
            self.tbl_classes.setCellWidget(r, 2, cb_m)

            cb_cp = QComboBox()
            for cp in self.project.school.campuses:
                cb_cp.addItem(cp.name, cp.id)
            cb_cp.setCurrentIndex(max(0, cb_cp.findData(c.campus_id)))
            cb_cp.currentIndexChanged.connect(lambda _i, obj=c, cb=cb_cp: self._upd_obj(obj, "campus_id", cb.currentData()))
            self.tbl_classes.setCellWidget(r, 3, cb_cp)

            ed_hr = QLineEdit(c.home_room)
            ed_hr.textChanged.connect(lambda v, obj=c: self._upd_obj(obj, "home_room", v))
            self.tbl_classes.setCellWidget(r, 4, ed_hr)

            cb_cn = QComboBox()
            cb_cn.addItem("— Chọn GVCN —", "")
            for t in self.project.teachers:
                cb_cn.addItem(t.name, t.id)
            cb_cn.setCurrentIndex(max(0, cb_cn.findData(c.homeroom_teacher_id)))
            cb_cn.currentIndexChanged.connect(lambda _i, obj=c, cb=cb_cn: self._upd_obj(obj, "homeroom_teacher_id", cb.currentData()))
            self.tbl_classes.setCellWidget(r, 5, cb_cn)

            it_p = QTableWidgetItem(f"{load_map.get(c.id, 0)} tiết")
            it_p.setFlags(it_p.flags() & ~Qt.ItemFlag.ItemIsEditable)
            it_p.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.tbl_classes.setItem(r, 6, it_p)
            self.tbl_classes.setRowHeight(r, 34)

    def _upd_class_name(self, cls: ClassInfo, val: str) -> None:
        if self._loading:
            return
        cls.name = val.strip()
        cls.grade = detect_grade_from_class(cls.name)
        self.project_changed.emit()

    def _add_class(self) -> None:
        mode = "both" if self.project.school.operating_mode == "two_sessions" else "morning"
        idx = len(self.project.classes) + 1
        self.project.classes.append(
            ClassInfo(
                id=new_id("cls"),
                name=f"6/{idx}",
                grade="6",
                campus_id=self.project.school.default_campus_id(),
                home_room=f"P.{100 + idx}",
                study_mode=mode,
            )
        )
        self._render_classes_table()
        self.project_changed.emit()

    def _delete_class(self) -> None:
        row = self.tbl_classes.currentRow()
        if 0 <= row < len(self.project.classes):
            c = self.project.classes.pop(row)
            self.project.assignments = [a for a in self.project.assignments if a.class_id != c.id]
            self._render_classes_table()
            self._render_assignments_table()
            self.project_changed.emit()

    # ---- Assignments ----
    def _refresh_assignment_editor_combos(self) -> None:
        self.pc_cb_cls.blockSignals(True)
        self.pc_cb_cls.clear()
        for c in self.project.classes:
            self.pc_cb_cls.addItem(c.name, c.id)
        self.pc_cb_cls.blockSignals(False)

        self.pc_cb_teacher.blockSignals(True)
        self.pc_cb_teacher.clear()
        for t in self.project.teachers:
            self.pc_cb_teacher.addItem(t.name, t.id)
        self.pc_cb_teacher.blockSignals(False)

    def _render_assignments_table(self) -> None:
        self._refresh_assignment_editor_combos()
        flt = self.ed_filter_pc.text().strip().lower() if hasattr(self, "ed_filter_pc") else ""
        cls_map = self.project.class_map()
        t_map = self.project.teacher_map()

        filtered: list[Assignment] = []
        for a in self.project.assignments:
            if flt:
                c = cls_map.get(a.class_id)
                t = t_map.get(a.teacher_id)
                hay = f"{c.name if c else ''} {a.subject} {t.name if t else ''}".lower()
                if flt not in hay:
                    continue
            filtered.append(a)

        self._filtered_assignments = filtered
        self.tbl_assignments.blockSignals(True)
        self.tbl_assignments.setRowCount(len(filtered))
        for r, a in enumerate(filtered):
            c = cls_map.get(a.class_id)
            t = t_map.get(a.teacher_id)
            dbl_txt = "Theo môn" if a.double_periods < 0 else str(a.double_periods)
            pref_txt = SESSION_PREF_LABELS.get(a.session_pref, "Theo môn/lớp") if a.session_pref else "Theo môn/lớp"
            vals = [
                c.name if c else a.class_id,
                a.subject,
                t.name if t else a.teacher_id,
                str(a.periods),
                dbl_txt,
                a.room_need,
                pref_txt,
            ]
            for ci, v in enumerate(vals):
                it = QTableWidgetItem(v)
                if ci in (3, 4):
                    it.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.tbl_assignments.setItem(r, ci, it)
        self.tbl_assignments.blockSignals(False)

    def _on_assignment_selected(self) -> None:
        row = self.tbl_assignments.currentRow()
        if not (0 <= row < len(getattr(self, "_filtered_assignments", []))):
            return
        a = self._filtered_assignments[row]
        idx_c = self.pc_cb_cls.findData(a.class_id)
        if idx_c >= 0:
            self.pc_cb_cls.setCurrentIndex(idx_c)
        self.pc_ed_sub.setText(a.subject)
        idx_t = self.pc_cb_teacher.findData(a.teacher_id)
        if idx_t >= 0:
            self.pc_cb_teacher.setCurrentIndex(idx_t)
        self.pc_sp_periods.setValue(max(1, a.periods))
        self.pc_sp_double.setValue(a.double_periods)
        self.pc_ed_room.setText(a.room_need)
        idx_p = self.pc_cb_pref.findData(a.session_pref)
        self.pc_cb_pref.setCurrentIndex(max(0, idx_p))

    def _apply_assignment_editor(self) -> None:
        row = self.tbl_assignments.currentRow()
        if not (0 <= row < len(getattr(self, "_filtered_assignments", []))):
            return
        a = self._filtered_assignments[row]
        a.class_id = str(self.pc_cb_cls.currentData() or a.class_id)
        a.subject = self.pc_ed_sub.text().strip() or a.subject
        a.teacher_id = str(self.pc_cb_teacher.currentData() or a.teacher_id)
        a.periods = self.pc_sp_periods.value()
        a.double_periods = self.pc_sp_double.value()
        a.room_need = self.pc_ed_room.text().strip()
        a.session_pref = str(self.pc_cb_pref.currentData() or "")
        self._render_assignments_table()
        self.tbl_assignments.selectRow(row)
        self.project_changed.emit()

    def _add_assignment(self) -> None:
        if not self.project.classes or not self.project.teachers:
            QMessageBox.warning(self, "Thiếu dữ liệu", "Cần có ít nhất 1 lớp và 1 giáo viên trước khi thêm phân công.")
            return
        self.project.assignments.append(
            Assignment(
                id=new_id("pc"),
                class_id=self.project.classes[0].id,
                teacher_id=self.project.teachers[0].id,
                subject=self.project.teachers[0].subjects[0] if self.project.teachers[0].subjects else "Toán",
                periods=2,
            )
        )
        self._render_assignments_table()
        self.project_changed.emit()

    def _delete_assignment(self) -> None:
        row = self.tbl_assignments.currentRow()
        if 0 <= row < len(getattr(self, "_filtered_assignments", [])):
            target = self._filtered_assignments[row]
            self.project.assignments = [a for a in self.project.assignments if a.id != target.id]
            self._render_assignments_table()
            self.project_changed.emit()

    # ---- Rooms & Departments ----
    def _render_rooms_table(self) -> None:
        self.tbl_rooms.setRowCount(len(self.project.rooms))
        self.tbl_rooms.setColumnHidden(3, not self.project.school.has_campuses)
        for r, rm in enumerate(self.project.rooms):
            ed_n = QLineEdit(rm.name)
            ed_n.textChanged.connect(lambda v, obj=rm: self._upd_obj(obj, "name", v))
            self.tbl_rooms.setCellWidget(r, 0, ed_n)

            ed_s = QLineEdit(", ".join(rm.subjects))
            ed_s.textChanged.connect(lambda v, obj=rm: self._upd_obj(obj, "subjects", [x.strip() for x in v.split(",") if x.strip()]))
            self.tbl_rooms.setCellWidget(r, 1, ed_s)

            sp_c = QSpinBox()
            sp_c.setRange(1, 10)
            sp_c.setValue(rm.capacity)
            sp_c.valueChanged.connect(lambda v, obj=rm: self._upd_obj(obj, "capacity", v))
            self.tbl_rooms.setCellWidget(r, 2, sp_c)

            cb_cp = QComboBox()
            cb_cp.addItem("Dùng chung", "__shared__")
            for cp in self.project.school.campuses:
                cb_cp.addItem(cp.name, cp.id)
            sel = "__shared__" if rm.is_shared_campus else rm.campus_id
            cb_cp.setCurrentIndex(max(0, cb_cp.findData(sel)))
            cb_cp.currentIndexChanged.connect(lambda _i, obj=rm, cb=cb_cp: self._upd_room_campus(obj, str(cb.currentData())))
            self.tbl_rooms.setCellWidget(r, 3, cb_cp)
            self.tbl_rooms.setRowHeight(r, 34)

    def _upd_room_campus(self, rm: Room, val: str) -> None:
        if self._loading:
            return
        if val == "__shared__":
            rm.is_shared_campus = True
            rm.campus_id = ""
        else:
            rm.is_shared_campus = False
            rm.campus_id = val
        self.project_changed.emit()

    def _add_room(self) -> None:
        self.project.rooms.append(
            Room(id=new_id("rm"), name=f"Phòng BM {len(self.project.rooms) + 1}", campus_id=self.project.school.default_campus_id(), subjects=["Tin học"], capacity=1)
        )
        self._render_rooms_table()
        self.project_changed.emit()

    def _delete_room(self) -> None:
        row = self.tbl_rooms.currentRow()
        if 0 <= row < len(self.project.rooms):
            self.project.rooms.pop(row)
            self._render_rooms_table()
            self.project_changed.emit()

    def _render_depts_table(self) -> None:
        self.tbl_depts.setRowCount(len(self.project.departments))
        for r, dp in enumerate(self.project.departments):
            ed = QLineEdit(dp.name)
            ed.textChanged.connect(lambda v, obj=dp: self._upd_obj(obj, "name", v))
            self.tbl_depts.setCellWidget(r, 0, ed)
            it = QTableWidgetItem(f"{len(dp.meeting_slots)} tiết")
            it.setFlags(it.flags() & ~Qt.ItemFlag.ItemIsEditable)
            it.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.tbl_depts.setItem(r, 1, it)
            self.tbl_depts.setRowHeight(r, 34)

    def _on_dept_selected(self) -> None:
        row = self.tbl_depts.currentRow()
        if 0 <= row < len(self.project.departments):
            dp = self.project.departments[row]
            self._current_dept_id = dp.id
            self.lbl_sel_dept.setText(f"Đang chỉnh giờ họp tổ cho: {dp.name}")
            self.dept_grid.set_data(self.project.school.time_grid, dp.meeting_slots, respect_school_disabled=True)

    def _on_dept_grid_changed(self) -> None:
        if not self._current_dept_id:
            return
        dp = self.project.department_map().get(self._current_dept_id)
        if not dp:
            return
        hard, _ = self.dept_grid.get_slots()
        dp.meeting_slots = hard
        self._render_depts_table()
        self.project_changed.emit()

    def _add_dept(self) -> None:
        self.project.departments.append(Department(id=new_id("dept"), name=f"Tổ chuyên môn {len(self.project.departments) + 1}"))
        self._render_depts_table()
        self._render_teachers_table()
        self.project_changed.emit()

    def _delete_dept(self) -> None:
        row = self.tbl_depts.currentRow()
        if 0 <= row < len(self.project.departments):
            dp = self.project.departments.pop(row)
            for t in self.project.teachers:
                if t.department_id == dp.id:
                    t.department_id = ""
            self._render_depts_table()
            self._render_teachers_table()
            self.project_changed.emit()

    # ---- Subjects ----
    def _render_subjects_table(self) -> None:
        self.tbl_subjects.setRowCount(len(self.project.subjects))
        for r, sc in enumerate(self.project.subjects):
            ed_n = QLineEdit(sc.name)
            ed_n.textChanged.connect(lambda v, obj=sc: self._upd_obj(obj, "name", v))
            self.tbl_subjects.setCellWidget(r, 0, ed_n)

            ed_r = QLineEdit(sc.room_type)
            ed_r.textChanged.connect(lambda v, obj=sc: self._upd_obj(obj, "room_type", v))
            self.tbl_subjects.setCellWidget(r, 1, ed_r)

            sp_dbl = QSpinBox()
            sp_dbl.setRange(0, 3)
            sp_dbl.setValue(sc.double_periods)
            sp_dbl.valueChanged.connect(lambda v, obj=sc: self._upd_obj(obj, "double_periods", v))
            self.tbl_subjects.setCellWidget(r, 2, sp_dbl)

            sp_mpd = QSpinBox()
            sp_mpd.setRange(1, 5)
            sp_mpd.setValue(sc.max_per_day)
            sp_mpd.valueChanged.connect(lambda v, obj=sc: self._upd_obj(obj, "max_per_day", v))
            self.tbl_subjects.setCellWidget(r, 3, sp_mpd)

            cb_pr = QComboBox()
            for k, lbl in SESSION_PREF_LABELS.items():
                cb_pr.addItem(lbl, k)
            cb_pr.setCurrentIndex(max(0, cb_pr.findData(sc.session_pref)))
            cb_pr.currentIndexChanged.connect(lambda _i, obj=sc, cb=cb_pr: self._upd_obj(obj, "session_pref", cb.currentData()))
            self.tbl_subjects.setCellWidget(r, 4, cb_pr)

            chk_h = QCheckBox("Môn nặng")
            chk_h.setChecked(sc.is_heavy)
            chk_h.toggled.connect(lambda v, obj=sc: self._upd_obj(obj, "is_heavy", v))
            self.tbl_subjects.setCellWidget(r, 5, chk_h)

            chk_td = QCheckBox("Tránh cuối S/đầu C")
            chk_td.setChecked(sc.avoid_last_morning or sc.avoid_first_afternoon)
            chk_td.toggled.connect(lambda v, obj=sc: self._upd_avoid_td(obj, v))
            self.tbl_subjects.setCellWidget(r, 6, chk_td)
            self.tbl_subjects.setRowHeight(r, 34)

    def _upd_avoid_td(self, sc: SubjectConfig, val: bool) -> None:
        if self._loading:
            return
        sc.avoid_last_morning = val
        sc.avoid_first_afternoon = val
        self.project_changed.emit()

    def _seed_curriculum(self) -> None:
        self.project.subjects = default_curriculum(self.project.school.education_level)
        self._render_subjects_table()
        self.project_changed.emit()

    def _add_subject(self) -> None:
        name = f"Môn mới {len(self.project.subjects) + 1}"
        self.project.subjects.append(SubjectConfig(name=name, short_name=name[:6], color=color_for_subject(name)))
        self._render_subjects_table()
        self.project_changed.emit()

    def _delete_subject(self) -> None:
        row = self.tbl_subjects.currentRow()
        if 0 <= row < len(self.project.subjects):
            self.project.subjects.pop(row)
            self._render_subjects_table()
            self.project_changed.emit()

    def _upd_obj(self, obj, attr: str, value) -> None:
        if self._loading:
            return
        setattr(obj, attr, value)
        self.project_changed.emit()
