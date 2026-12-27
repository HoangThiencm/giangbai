"""Trang Ràng buộc, Khóa tiết trực quan (GV · Toàn trường · Khối · Lớp) & Tiền kiểm toán khả thi."""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QBrush, QColor
from PySide6.QtWidgets import (
    QButtonGroup,
    QCheckBox,
    QComboBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPushButton,
    QRadioButton,
    QSizePolicy,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from core.diagnostics import run_diagnostics
from core.models import (
    DEFAULT_RULE_LEVELS,
    RULE_LEVEL_LABELS,
    SubjectGroupRule,
    TkbProject,
    new_id,
    slot_key,
)
from ui.widgets.visual_lock_grid import TeacherSearchPicker, VisualLockGrid


class TabRules(QWidget):
    project_changed = Signal()
    request_solve = Signal()

    def __init__(self, project: TkbProject, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.project = project
        self._loading = False
        self.grade_chks: dict[str, QCheckBox] = {}
        self._build_ui()
        self.load_from_project(project)

    def _build_ui(self) -> None:
        outer = QVBoxLayout(self)
        outer.setContentsMargins(14, 10, 14, 10)
        outer.setSpacing(8)

        self.sub_tabs = QTabWidget()
        self.sub_tabs.setMinimumWidth(0)
        self.sub_tabs.addTab(self._build_teacher_lock_tab(), "👩‍🏫 Khóa tiết & Ưu tiên nghỉ GV")
        self.sub_tabs.addTab(self._build_scope_lock_tab(), "🚫 Khóa tiết Toàn trường · Khối · Lớp")
        self.sub_tabs.addTab(self._build_rules_tab(), "⚖ Mức độ Ràng buộc & Kinh nghiệm")
        self.sub_tabs.addTab(self._build_diag_tab(), "🩺 Tiền kiểm & Nhóm môn CT2018")
        outer.addWidget(self.sub_tabs, 1)

    # ==================================================================
    # THẺ 1: Tìm nhanh GV + Lưới TKB trực quan khóa tiết nghỉ của GV
    # ==================================================================
    def _build_teacher_lock_tab(self) -> QWidget:
        page = QWidget()
        lay = QHBoxLayout(page)
        lay.setContentsMargins(10, 10, 10, 10)
        lay.setSpacing(14)

        # Trái: Thiết lập nhanh toàn trường + Tìm GV + Chế độ ưu tiên nghỉ + Bảng GV đang khóa
        left_box = QGroupBox("Ưu tiên ngày nghỉ (Nhanh toàn trường · Từng GV)")
        left_box.setMinimumWidth(370)
        left_box.setMaximumWidth(455)
        ll = QVBoxLayout(left_box)
        ll.setSpacing(8)

        # Khối thao tác NHANH cho toàn bộ GV (1 click)
        quick_box = QGroupBox("⚡ Áp dụng nhanh cho TOÀN BỘ giáo viên")
        ql = QVBoxLayout(quick_box)
        ql.setContentsMargins(8, 8, 8, 8)
        ql.setSpacing(6)
        self.chk_quick_all_day_off = QCheckBox("🌴 Tự động ưu tiên MỌI GV nghỉ ≥ 1 ngày/tuần")
        self.chk_quick_all_day_off.setToolTip(
            "Bật tùy chọn này thì KHÔNG cần chỉnh từng người: thuật toán sẽ tự động gom tiết để tối đa hóa số GV được nghỉ ít nhất 1 ngày trọn vẹn/tuần."
        )
        self.chk_quick_all_day_off.toggled.connect(self._on_quick_all_day_off_toggled)
        ql.addWidget(self.chk_quick_all_day_off)

        qbtn_row = QHBoxLayout()
        btn_bulk_off = QPushButton("⚡ Gán nghỉ 1 ngày cho TẤT CẢ GV")
        btn_bulk_off.setProperty("class", "primary")
        btn_bulk_off.setToolTip("1 click gán '⭐ Ưu tiên nghỉ 1 ngày bất kỳ' cho toàn bộ GV (giữ nguyên GV đã khóa cứng / chọn thứ riêng).")
        btn_bulk_off.clicked.connect(self._bulk_apply_day_off_all)
        btn_bulk_clr = QPushButton("🧹 Bỏ gán hàng loạt")
        btn_bulk_clr.setToolTip("Chỉ bỏ mức 'Ưu tiên nghỉ 1 ngày bất kỳ' đã gán hàng loạt (giữ nguyên ô khóa cứng & ngày chọn riêng).")
        btn_bulk_clr.clicked.connect(self._bulk_clear_day_off_all)
        qbtn_row.addWidget(btn_bulk_off)
        qbtn_row.addWidget(btn_bulk_clr)
        ql.addLayout(qbtn_row)

        self.lbl_quick_off_stats = QLabel("")
        self.lbl_quick_off_stats.setProperty("class", "muted")
        self.lbl_quick_off_stats.setWordWrap(True)
        self.lbl_quick_off_stats.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        ql.addWidget(self.lbl_quick_off_stats)
        ll.addWidget(quick_box)

        self.teacher_picker = TeacherSearchPicker()
        self.teacher_picker.teacher_changed.connect(self._on_lv_teacher_changed)
        ll.addWidget(self.teacher_picker)

        fl = QFormLayout()
        fl.setSpacing(6)
        self.cb_lv_mode = QComboBox()
        self.cb_lv_mode.addItem("Bình thường (chỉ dùng ô khóa cứng trên lưới)", 0)
        self.cb_lv_mode.addItem("⭐ Ưu tiên nghỉ 1 ngày bất kỳ trong tuần", 1)
        self.cb_lv_mode.addItem("🎯 Ưu tiên nghỉ các thứ chọn bên dưới", 2)
        self.cb_lv_mode.addItem("🔒 Khóa cứng các ô/ngày chọn", 3)
        fl.addRow("Chế độ nghỉ:", self.cb_lv_mode)

        day_row = QHBoxLayout()
        self.lv_day_chks: dict[str, QCheckBox] = {}
        for d in ["T2", "T3", "T4", "T5", "T6", "T7"]:
            c = QCheckBox(d)
            self.lv_day_chks[d] = c
            day_row.addWidget(c)
        day_row.addStretch(1)
        fl.addRow("Ngày ưu tiên nghỉ:", day_row)

        self.sp_lv_target_days = QSpinBox()
        self.sp_lv_target_days.setRange(0, 6)
        self.sp_lv_target_days.setSpecialValueText("Tự do")
        self.sp_lv_target_days.setSuffix(" ngày/tuần")
        fl.addRow("Số ngày dạy tối đa:", self.sp_lv_target_days)

        self.ed_lv_note = QLineEdit()
        self.ed_lv_note.setPlaceholderText("VD: Con nhỏ xin nghỉ T2, hoặc chỉ dạy Sáng T3–T6...")
        fl.addRow("Ghi chú:", self.ed_lv_note)
        ll.addLayout(fl)

        btn_row = QHBoxLayout()
        btn_save = QPushButton("💾 Lưu chế độ & ghi chú GV")
        btn_save.setProperty("class", "primary")
        btn_save.clicked.connect(self._save_teacher_leave)
        btn_clr = QPushButton("🔓 Xóa hết khóa GV này")
        btn_clr.setProperty("class", "danger")
        btn_clr.clicked.connect(self._clear_teacher_leave)
        btn_row.addWidget(btn_save)
        btn_row.addWidget(btn_clr)
        ll.addLayout(btn_row)

        lbl_list = QLabel("Danh sách GV đang có ưu tiên nghỉ / khóa cứng (bấm để mở):")
        lbl_list.setProperty("class", "muted")
        ll.addWidget(lbl_list)

        self.tbl_leave_wishes = QTableWidget(0, 3)
        self.tbl_leave_wishes.setHorizontalHeaderLabels(["Giáo viên", "Chế độ", "Chi tiết khóa / nghỉ"])
        self.tbl_leave_wishes.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.tbl_leave_wishes.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.tbl_leave_wishes.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.tbl_leave_wishes.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.tbl_leave_wishes.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.tbl_leave_wishes.cellClicked.connect(self._on_leave_table_clicked)
        ll.addWidget(self.tbl_leave_wishes, 1)

        lv_del_row = QHBoxLayout()
        btn_del_lv_row = QPushButton("🗑 Xóa ràng buộc GV đang chọn")
        btn_del_lv_row.setProperty("class", "danger")
        btn_del_lv_row.clicked.connect(self._delete_selected_leave_row)
        lv_del_row.addWidget(btn_del_lv_row)
        lv_del_row.addStretch(1)
        ll.addLayout(lv_del_row)
        lay.addWidget(left_box)

        # Phải: Lưới TKB trực quan của GV đang chọn (hiện luôn tiết dạy + click khóa nghỉ tức thì!)
        right_box = QGroupBox("Bảng TKB trực quan của Giáo viên (Click ô để Khóa/Mở tiết nghỉ ngay)")
        rl = QVBoxLayout(right_box)
        rl.setSpacing(8)
        self.lbl_teacher_grid_hdr = QLabel("Chọn một giáo viên bên trái để xem lưới TKB & khóa tiết nghỉ.")
        self.lbl_teacher_grid_hdr.setStyleSheet("font-weight: 700; font-size: 13.5px;")
        self.lbl_teacher_grid_hdr.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        rl.addWidget(self.lbl_teacher_grid_hdr)

        self.teacher_grid = VisualLockGrid(lock_label="⛔ Bận / Nghỉ", open_label="✓ Mở")
        self.teacher_grid.slots_changed.connect(self._on_teacher_grid_changed)
        rl.addWidget(self.teacher_grid, 1)
        lay.addWidget(right_box, 1)
        return page

    # ==================================================================
    # THẺ 2: Khóa tiết trực quan theo Danh sách Toàn trường · Khối · Lớp
    # ==================================================================
    def _build_scope_lock_tab(self) -> QWidget:
        page = QWidget()
        lay = QHBoxLayout(page)
        lay.setContentsMargins(10, 10, 10, 10)
        lay.setSpacing(14)

        # Trái: Chọn phạm vi (Toàn trường / Danh sách Khối / Danh sách Lớp)
        left_box = QGroupBox("1. Chọn Phạm vi áp dụng (Toàn trường · Khối · Lớp)")
        left_box.setMinimumWidth(350)
        left_box.setMaximumWidth(420)
        ll = QVBoxLayout(left_box)
        ll.setSpacing(8)

        rad_row = QHBoxLayout()
        self.rb_scope_all = QRadioButton("🏫 Toàn trường")
        self.rb_scope_grade = QRadioButton("📚 Theo Khối")
        self.rb_scope_class = QRadioButton("🚪 Theo Lớp")
        self.rb_scope_grade.setChecked(True)
        self._scope_group = QButtonGroup(self)
        for rb in (self.rb_scope_all, self.rb_scope_grade, self.rb_scope_class):
            self._scope_group.addButton(rb)
            rad_row.addWidget(rb)
            rb.toggled.connect(self._on_scope_mode_changed)
        ll.addLayout(rad_row)

        self.lbl_scope_hint = QLabel("Tích chọn một hoặc nhiều Khối / Lớp trong danh sách dưới:")
        self.lbl_scope_hint.setProperty("class", "muted")
        ll.addWidget(self.lbl_scope_hint)

        self.lst_scope_items = QListWidget()
        self.lst_scope_items.setMinimumHeight(170)
        self.lst_scope_items.itemChanged.connect(self._on_scope_selection_changed)
        ll.addWidget(self.lst_scope_items)

        note_row = QHBoxLayout()
        note_row.addWidget(QLabel("Lý do:"))
        self.ed_blk_note = QLineEdit()
        self.ed_blk_note.setPlaceholderText("VD: Nghỉ dạy bồi dưỡng, họp HĐSP...")
        note_row.addWidget(self.ed_blk_note, 1)
        ll.addLayout(note_row)

        lbl_cur = QLabel("Tổng hợp Khối / Lớp đang khóa:")
        lbl_cur.setProperty("class", "muted")
        ll.addWidget(lbl_cur)

        self.tbl_class_blocks = QTableWidget(0, 3)
        self.tbl_class_blocks.setHorizontalHeaderLabels(["Phạm vi khóa", "Các buổi / tiết khóa", "Lý do"])
        self.tbl_class_blocks.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.tbl_class_blocks.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.tbl_class_blocks.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.tbl_class_blocks.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.tbl_class_blocks.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        ll.addWidget(self.tbl_class_blocks, 1)

        blk_del_row = QHBoxLayout()
        btn_del_blk_row = QPushButton("🗑 Xóa dòng ràng buộc chọn")
        btn_del_blk_row.setProperty("class", "danger")
        btn_del_blk_row.clicked.connect(self._delete_selected_block_row)
        btn_del_blk_all = QPushButton("🧹 Xóa TẤT CẢ khóa")
        btn_del_blk_all.setProperty("class", "danger")
        btn_del_blk_all.clicked.connect(self._clear_all_blocks_everywhere)
        blk_del_row.addWidget(btn_del_blk_row)
        blk_del_row.addWidget(btn_del_blk_all)
        blk_del_row.addStretch(1)
        ll.addLayout(blk_del_row)
        lay.addWidget(left_box)

        # Phải: Lưới khóa tiết trực quan cho phạm vi đang chọn
        right_box = QGroupBox("2. Lưới khóa tiết trực quan (Click ô / Thứ / Buổi để Khóa hoặc Mở)")
        rl = QVBoxLayout(right_box)
        rl.setSpacing(8)

        self.lbl_scope_grid_hdr = QLabel("Đang chọn: chưa chọn khối/lớp nào.")
        self.lbl_scope_grid_hdr.setStyleSheet("font-weight: 700; font-size: 13.5px;")
        self.lbl_scope_grid_hdr.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        rl.addWidget(self.lbl_scope_grid_hdr)

        self.scope_grid = VisualLockGrid(lock_label="⛔ Khóa nghỉ", open_label="✓ Học")
        self.scope_grid.slots_changed.connect(self._on_scope_grid_changed)
        rl.addWidget(self.scope_grid, 1)

        act_row = QHBoxLayout()
        btn_apply = QPushButton("💾 Áp dụng lưới khóa cho phạm vi đang chọn")
        btn_apply.setProperty("class", "primary")
        btn_apply.clicked.connect(self._apply_scope_grid_now)
        btn_clear_scope = QPushButton("🔓 Mở hết khóa của phạm vi đang chọn")
        btn_clear_scope.setProperty("class", "danger")
        btn_clear_scope.clicked.connect(self._clear_scope_blocks)
        act_row.addWidget(btn_apply)
        act_row.addWidget(btn_clear_scope)
        act_row.addStretch(1)
        rl.addLayout(act_row)
        lay.addWidget(right_box, 1)
        return page

    # ==================================================================
    # THẺ 3: Mức độ Ràng buộc & Bộ chuẩn Kinh nghiệm Xếp TKB
    # ==================================================================
    def _build_rules_tab(self) -> QWidget:
        page = QWidget()
        top_row = QHBoxLayout(page)
        top_row.setContentsMargins(10, 10, 10, 10)
        top_row.setSpacing(14)

        hard_box = QGroupBox("Ràng buộc Xếp lịch & Bộ chuẩn Kinh nghiệm THCS/THPT")
        hf = QFormLayout(hard_box)
        self.chk_pack = QCheckBox("🔒 CẤM TUYỆT ĐỐI lủng tiết giữa buổi & trống tiết đầu buổi lớp")
        self.chk_equal_grade = QCheckBox("📏 Cùng 1 khối có số tiết mỗi buổi bằng nhau (cùng giờ tan học)")
        self.chk_pack_end = QCheckBox("📅 Các ngày không khóa nghỉ xếp đều, dồn tiết trống về cuối tuần")
        self.chk_always_day_off = QCheckBox("🌴 Luôn ưu tiên xếp cho mọi GV nghỉ ít nhất 1 ngày/tuần")
        self.chk_home_room = QCheckBox("Kiểm tra trùng phòng học lớp giữa các lớp học cùng ca")
        self.chk_no_lunch = QCheckBox("Cấm toàn trường dạy thông trưa (tiết cuối Sáng + tiết đầu Chiều)")
        self.sp_max_same = QSpinBox()
        self.sp_max_same.setRange(1, 5)
        self.sp_max_cls_day = QSpinBox()
        self.sp_max_cls_day.setRange(3, 12)
        self.sp_min_af = QSpinBox()
        self.sp_min_af.setRange(0, 5)
        self.sp_max_t_day = QSpinBox()
        self.sp_max_t_day.setRange(2, 12)
        self.sp_max_t_sess = QSpinBox()
        self.sp_max_t_sess.setRange(2, 6)
        self.sp_max_consec = QSpinBox()
        self.sp_max_consec.setRange(2, 6)
        self.sp_max_heavy_sess = QSpinBox()
        self.sp_max_heavy_sess.setRange(1, 6)
        self.sp_max_heavy_day = QSpinBox()
        self.sp_max_heavy_day.setRange(1, 10)
        self.sp_time_limit = QSpinBox()
        self.sp_time_limit.setRange(3, 120)
        self.sp_time_limit.setSuffix(" giây")
        self.sp_beauty_sec = QSpinBox()
        self.sp_beauty_sec.setRange(1, 60)
        self.sp_beauty_sec.setSuffix(" giây")
        self.sp_portfolio = QSpinBox()
        self.sp_portfolio.setRange(1, 6)
        self.sp_portfolio.setSuffix(" phương án")

        btn_preset_vn = QPushButton("✨ Áp dụng Bộ chuẩn Kinh nghiệm Xếp TKB THCS/THPT (Khuyên dùng)")
        btn_preset_vn.setProperty("class", "primary")
        btn_preset_vn.clicked.connect(self._apply_vietnam_best_practices)
        hf.addRow(btn_preset_vn)
        hf.addRow(self.chk_pack)
        hf.addRow(self.chk_equal_grade)
        hf.addRow(self.chk_pack_end)
        hf.addRow(self.chk_always_day_off)
        hf.addRow(self.chk_home_room)
        hf.addRow(self.chk_no_lunch)
        hf.addRow("Tối đa cùng 1 môn / ngày / lớp:", self.sp_max_same)
        hf.addRow("Tối đa số tiết / ngày của lớp:", self.sp_max_cls_day)
        hf.addRow("Tối thiểu tiết buổi chiều (lớp 2 buổi):", self.sp_min_af)
        hf.addRow("Tối đa tiết môn nặng / buổi (lớp):", self.sp_max_heavy_sess)
        hf.addRow("Tối đa tiết môn nặng / ngày (lớp):", self.sp_max_heavy_day)
        hf.addRow("Tối đa tiết dạy / ngày của GV:", self.sp_max_t_day)
        hf.addRow("Tối đa tiết dạy / buổi của GV:", self.sp_max_t_sess)
        hf.addRow("Tối đa tiết dạy liên tiếp của GV:", self.sp_max_consec)
        hf.addRow("Ngân sách thời gian xếp khung:", self.sp_time_limit)
        hf.addRow("Thời gian tối ưu độ đẹp (Beautify):", self.sp_beauty_sec)
        hf.addRow("Số phương án chạy Xếp Tối ưu:", self.sp_portfolio)
        top_row.addWidget(hard_box, 1)

        soft_box = QGroupBox("Mức độ áp dụng từng Quy tắc Ràng buộc")
        sv = QVBoxLayout(soft_box)
        prof_row = QHBoxLayout()
        for label, prof in [
            ("⚖ Chuẩn cân bằng", "balanced"),
            ("👩‍🏫 Chặt lịch GV", "teacher_first"),
            ("🏫 Chặt lịch Lớp", "class_first"),
            ("📍 Chặt Phân hiệu", "campus_first"),
        ]:
            b = QPushButton(label)
            b.clicked.connect(lambda _c=False, p=prof: self._apply_profile(p))
            prof_row.addWidget(b)
        sv.addLayout(prof_row)

        wf = QFormLayout()
        self.rule_combos: dict[str, QComboBox] = {}
        rule_defs = [
            ("class_gap", "Không để lủng tiết giữa buổi của lớp (CẤM KỴ):"),
            ("class_start_late", "Không để lớp trống tiết đầu buổi:"),
            ("class_afternoon_orphan", "Lớp 2 buổi: không học buổi chiều chỉ 1 tiết:"),
            ("teacher_gap", "Không để giáo viên bị lủng tiết giữa buổi:"),
            ("teacher_orphan_session", "Không để GV đến trường chỉ dạy 1 tiết/buổi:"),
            ("teacher_leave_wish", "Đáp ứng nguyện vọng nghỉ 1 ngày của GV:"),
            ("teacher_cross_campus_day", "Không để GV đổi phân hiệu trong cùng 1 ngày:"),
            ("teacher_extra_branch_day", "Gom lịch GV dạy phân hiệu phụ vào ít ngày:"),
            ("teacher_cross_lunch", "Không để GV dạy thông trưa (cuối Sáng + đầu Chiều):"),
            ("subject_split_same_session", "2 tiết cùng môn trong 1 buổi phải xếp liền nhau:"),
            ("subject_consecutive_days", "Môn 2–3 tiết rải đều, không dính 2 ngày liên tiếp:"),
            ("heavy_late_period", "Môn nặng tránh cuối buổi / Thể dục tránh nắng gắt:"),
        ]
        for key, lbl in rule_defs:
            cb = QComboBox()
            for code, text in RULE_LEVEL_LABELS.items():
                cb.addItem(text, code)
            cb.currentIndexChanged.connect(self._save_fields)
            self.rule_combos[key] = cb
            wf.addRow(lbl, cb)
        sv.addLayout(wf)
        top_row.addWidget(soft_box, 1)

        for chk in (self.chk_pack, self.chk_equal_grade, self.chk_pack_end, self.chk_always_day_off, self.chk_home_room, self.chk_no_lunch):
            chk.toggled.connect(self._save_fields)
        for sp in (
            self.sp_max_same, self.sp_max_cls_day, self.sp_min_af,
            self.sp_max_heavy_sess, self.sp_max_heavy_day,
            self.sp_max_t_day, self.sp_max_t_sess, self.sp_max_consec,
            self.sp_time_limit, self.sp_beauty_sec, self.sp_portfolio,
        ):
            sp.valueChanged.connect(self._save_fields)
        return page

    # ==================================================================
    # THẺ 4: Tiền kiểm & Nhóm môn CT2018
    # ==================================================================
    def _build_diag_tab(self) -> QWidget:
        page = QWidget()
        p3_lay = QVBoxLayout(page)
        p3_lay.setContentsMargins(10, 10, 10, 10)
        p3_lay.setSpacing(12)

        sg_box = QGroupBox("Nhóm môn không học dồn cùng ngày (chuẩn CT GDPT 2018)")
        sg_lay = QVBoxLayout(sg_box)
        sg_tb = QHBoxLayout()
        btn_seed_sg = QPushButton("📚 Nạp 2 nhóm chuẩn CT2018 (KHTN + Sử-Địa)")
        btn_seed_sg.clicked.connect(self._seed_ct2018_groups)
        btn_del_sg = QPushButton("Xóa nhóm chọn")
        btn_del_sg.setProperty("class", "danger")
        btn_del_sg.clicked.connect(self._delete_subject_group)
        sg_tb.addWidget(btn_seed_sg)
        sg_tb.addWidget(btn_del_sg)
        sg_tb.addStretch(1)
        sg_lay.addLayout(sg_tb)
        self.tbl_sg = QTableWidget(0, 3)
        self.tbl_sg.setHorizontalHeaderLabels(["Tên nhóm môn", "Các môn trong nhóm (cách nhau dấu phẩy)", "Tối đa tiết / ngày"])
        self.tbl_sg.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tbl_sg.setMaximumHeight(110)
        sg_lay.addWidget(self.tbl_sg)
        p3_lay.addWidget(sg_box)

        diag_box = QGroupBox("Kiểm tra Tiền khả thi (Rà soát toàn bộ xung đột trước khi chạy)")
        dv = QVBoxLayout(diag_box)
        dtb = QHBoxLayout()
        btn_check = QPushButton("🩺 Chạy Kiểm tra Tiền khả thi ngay")
        btn_check.setProperty("class", "accent")
        btn_check.clicked.connect(self.run_check_now)
        btn_go = QPushButton("✨ Chuyển sang Xếp Thời khóa biểu →")
        btn_go.setProperty("class", "primary")
        btn_go.clicked.connect(self.request_solve.emit)
        self.lbl_diag_status = QLabel("Bấm nút Kiểm tra để rà soát dữ liệu trước khi xếp lịch.")
        self.lbl_diag_status.setStyleSheet("font-weight: 700;")
        self.lbl_diag_status.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        dtb.addWidget(btn_check)
        dtb.addWidget(self.lbl_diag_status, 1)
        dtb.addWidget(btn_go)
        dv.addLayout(dtb)

        self.tbl_diag = QTableWidget(0, 4)
        self.tbl_diag.setHorizontalHeaderLabels(["Mức độ", "Nhóm", "Chi tiết phát hiện", "Gợi ý xử lý"])
        self.tbl_diag.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.tbl_diag.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.tbl_diag.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.tbl_diag.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        dv.addWidget(self.tbl_diag, 1)
        p3_lay.addWidget(diag_box, 1)
        return page

    # ==================================================================
    # Nạp dữ liệu & Đồng bộ
    # ==================================================================
    def load_from_project(self, project: TkbProject) -> None:
        self.project = project
        self._loading = True
        r = project.rules
        self.chk_pack.setChecked(r.pack_class_from_start)
        self.chk_equal_grade.setChecked(r.equal_periods_per_session_in_grade)
        self.chk_pack_end.setChecked(r.pack_empty_to_end_of_week)
        self.chk_always_day_off.setChecked(r.always_prefer_teacher_day_off)
        self.chk_quick_all_day_off.setChecked(r.always_prefer_teacher_day_off)
        self.chk_home_room.setChecked(r.check_home_room_collision)
        self.chk_no_lunch.setChecked(r.forbid_teacher_cross_lunch)
        self.sp_max_same.setValue(r.max_same_subject_per_day)
        self.sp_max_cls_day.setValue(r.max_class_periods_per_day)
        self.sp_min_af.setValue(r.min_class_afternoon_periods)
        self.sp_max_heavy_sess.setValue(r.max_heavy_per_session)
        self.sp_max_heavy_day.setValue(r.max_heavy_per_day)
        self.sp_max_t_day.setValue(r.max_teacher_periods_per_day)
        self.sp_max_t_sess.setValue(r.max_teacher_periods_per_session)
        self.sp_max_consec.setValue(r.max_teacher_consecutive)
        self.sp_time_limit.setValue(r.time_limit_seconds)
        self.sp_beauty_sec.setValue(r.beautify_seconds)
        self.sp_portfolio.setValue(r.portfolio_runs)
        lv = {**DEFAULT_RULE_LEVELS, **(r.rule_levels or {})}
        for k, cb in self.rule_combos.items():
            idx = cb.findData(lv.get(k, "normal"))
            cb.setCurrentIndex(max(0, idx))
        self._render_sg_table()
        self._reload_teacher_and_scope_widgets()
        self._loading = False

    # ---- Logic Tab 1: Giáo viên + Lưới khóa trực quan ----
    def _reload_teacher_and_scope_widgets(self) -> None:
        t_items = [
            (t.id, f"{t.name}" + (f" ({', '.join(t.subjects[:2])})" if t.subjects else ""))
            for t in sorted(self.project.teachers, key=lambda x: x.name)
        ]
        self.teacher_picker.set_teachers(t_items)
        self._render_leave_wishes_table()
        self._rebuild_scope_list()
        self._render_class_blocks_table()

    def _on_lv_teacher_changed(self, tid: str) -> None:
        t = self.project.teacher_map().get(tid)
        if not t:
            return
        idx = self.cb_lv_mode.findData(t.leave_priority)
        self.cb_lv_mode.setCurrentIndex(max(0, idx))
        for d, chk in self.lv_day_chks.items():
            chk.setChecked(d in t.preferred_off_days)
        self.sp_lv_target_days.setValue(t.target_days_week)
        self.ed_lv_note.setText(t.note)

        # Hiện luôn các tiết GV đang dạy lên lưới để nhìn cực kỳ trực quan khi khóa!
        hints: dict[str, str] = {}
        cls_map = self.project.class_map()
        if self.project.result and self.project.result.lessons:
            for ls in self.project.result.lessons:
                if ls.teacher_id == t.id:
                    c = cls_map.get(ls.class_id)
                    hints[ls.slot] = f"{ls.label or ls.subject} {c.name if c else ''}".strip()
        self.lbl_teacher_grid_hdr.setText(
            f"👩‍🏫 GV {t.name} ({', '.join(t.subjects[:3])}) — Đang khóa cứng: {len(t.unavailable_slots)} ô"
        )
        self.teacher_grid.set_data(self.project.school.time_grid, set(t.unavailable_slots), lesson_hints=hints)

    def _on_teacher_grid_changed(self, new_slots: set[str]) -> None:
        tid = self.teacher_picker.current_teacher_id()
        t = self.project.teacher_map().get(tid)
        if not t:
            return
        t.unavailable_slots = sorted(new_slots)
        self.lbl_teacher_grid_hdr.setText(
            f"👩‍🏫 GV {t.name} ({', '.join(t.subjects[:3])}) — Đang khóa cứng: {len(t.unavailable_slots)} ô"
        )
        self._render_leave_wishes_table()
        self.project_changed.emit()

    def _save_teacher_leave(self) -> None:
        tid = self.teacher_picker.current_teacher_id()
        t = self.project.teacher_map().get(tid)
        if not t:
            return
        mode = int(self.cb_lv_mode.currentData() or 0)
        sel_days = [d for d, chk in self.lv_day_chks.items() if chk.isChecked()]
        t.leave_priority = mode
        t.preferred_off_days = sel_days if mode in (2, 3) else []
        t.target_days_week = self.sp_lv_target_days.value()
        t.note = self.ed_lv_note.text().strip()
        if mode == 3 and sel_days:
            grid = self.project.school.time_grid
            un = set(t.unavailable_slots)
            for d in sel_days:
                for s in ("morning", "afternoon"):
                    for p in grid.active_session_periods(d, s):
                        un.add(slot_key(d, s, p))
            t.unavailable_slots = sorted(un)
            self._on_lv_teacher_changed(tid)
        self._render_leave_wishes_table()
        self.project_changed.emit()

    def _clear_teacher_leave(self) -> None:
        tid = self.teacher_picker.current_teacher_id()
        t = self.project.teacher_map().get(tid)
        if not t:
            return
        t.leave_priority = 0
        t.preferred_off_days = []
        t.target_days_week = 0
        t.unavailable_slots = []
        self._on_lv_teacher_changed(tid)
        self._render_leave_wishes_table()
        self.project_changed.emit()

    def _on_quick_all_day_off_toggled(self, checked: bool) -> None:
        if self._loading:
            return
        self.project.rules.always_prefer_teacher_day_off = checked
        self.chk_always_day_off.blockSignals(True)
        self.chk_always_day_off.setChecked(checked)
        self.chk_always_day_off.blockSignals(False)
        self._update_quick_off_stats()
        self.project_changed.emit()

    def _bulk_apply_day_off_all(self) -> None:
        changed = 0
        kept = 0
        for t in self.project.teachers:
            if t.leave_priority in (2, 3):
                kept += 1
                continue
            if t.leave_priority != 1:
                t.leave_priority = 1
                changed += 1
        self.project.rules.always_prefer_teacher_day_off = True
        self.chk_quick_all_day_off.blockSignals(True)
        self.chk_quick_all_day_off.setChecked(True)
        self.chk_quick_all_day_off.blockSignals(False)
        self.chk_always_day_off.blockSignals(True)
        self.chk_always_day_off.setChecked(True)
        self.chk_always_day_off.blockSignals(False)
        tid = self.teacher_picker.current_teacher_id()
        if tid:
            self._on_lv_teacher_changed(tid)
        self._render_leave_wishes_table()
        self.project_changed.emit()
        QMessageBox.information(
            self,
            "Đã áp dụng nhanh toàn trường",
            f"Đã bật «⭐ Ưu tiên nghỉ 1 ngày bất kỳ» cho {changed} giáo viên"
            + (f" (giữ nguyên {kept} GV đã có lịch khóa cứng / chọn thứ riêng)." if kept else ".")
            + "\nKhi bấm Xếp TKB, hệ thống sẽ ưu tiên dọn lịch để tối đa hóa số GV được nghỉ trọn 1 ngày/tuần.",
        )

    def _bulk_clear_day_off_all(self) -> None:
        cleared = 0
        for t in self.project.teachers:
            if t.leave_priority == 1:
                t.leave_priority = 0
                cleared += 1
        tid = self.teacher_picker.current_teacher_id()
        if tid:
            self._on_lv_teacher_changed(tid)
        self._render_leave_wishes_table()
        self.project_changed.emit()
        if cleared:
            QMessageBox.information(
                self,
                "Đã bỏ gán hàng loạt",
                f"Đã gỡ mức 'Ưu tiên nghỉ 1 ngày bất kỳ' của {cleared} GV (vẫn giữ nguyên các ô khóa cứng & ngày chọn riêng).",
            )

    def _update_quick_off_stats(self) -> None:
        total = len(self.project.teachers)
        p1 = sum(1 for t in self.project.teachers if t.leave_priority == 1)
        p23 = sum(1 for t in self.project.teachers if t.leave_priority in (2, 3) or t.unavailable_slots)
        auto_txt = "BẬT tự động toàn trường" if self.project.rules.always_prefer_teacher_day_off else "TẮT tự động"
        self.lbl_quick_off_stats.setText(f"Trạng thái: {auto_txt} · {p1}/{total} GV gắn nghỉ 1 ngày · {p23} GV khóa/chọn riêng.")

    def _render_leave_wishes_table(self) -> None:
        self._update_quick_off_stats()
        mode_labels = {0: "Khóa ô bận", 1: "⭐ Nghỉ 1 ngày", 2: "🎯 Ưu tiên ngày", 3: "🔒 Khóa cứng"}
        rows = [
            t for t in sorted(self.project.teachers, key=lambda x: x.name)
            if t.leave_priority > 0 or t.target_days_week > 0 or t.unavailable_slots or t.preferred_off_days
        ]
        self._leave_row_tids = [t.id for t in rows]
        self.tbl_leave_wishes.setRowCount(len(rows))
        for r, t in enumerate(rows):
            parts = []
            if t.preferred_off_days:
                parts.append("Nghỉ " + ", ".join(t.preferred_off_days))
            if t.target_days_week > 0:
                parts.append(f"<= {t.target_days_week} ngày")
            if t.unavailable_slots:
                parts.append(f"{len(t.unavailable_slots)} ô khóa")
            if t.note:
                parts.append(t.note)
            self.tbl_leave_wishes.setItem(r, 0, QTableWidgetItem(t.name))
            self.tbl_leave_wishes.setItem(r, 1, QTableWidgetItem(mode_labels.get(t.leave_priority, "Khác")))
            self.tbl_leave_wishes.setItem(r, 2, QTableWidgetItem(" · ".join(parts)))

    def _on_leave_table_clicked(self, row: int, _col: int) -> None:
        if 0 <= row < len(getattr(self, "_leave_row_tids", [])):
            self.teacher_picker.select_teacher(self._leave_row_tids[row])

    def _delete_selected_leave_row(self) -> None:
        row = self.tbl_leave_wishes.currentRow()
        tids = getattr(self, "_leave_row_tids", [])
        if 0 <= row < len(tids):
            t = self.project.teacher_map().get(tids[row])
            if t:
                t.leave_priority = 0
                t.preferred_off_days = []
                t.target_days_week = 0
                t.unavailable_slots = []
                self._on_lv_teacher_changed(t.id)
                self._render_leave_wishes_table()
                self.project_changed.emit()
        else:
            QMessageBox.information(self, "Chọn dòng cần xóa", "Hãy bấm chọn 1 dòng GV trong bảng dưới rồi bấm 'Xóa ràng buộc GV đang chọn'.")

    # ---- Logic Tab 2: Khóa tiết trực quan Toàn trường · Khối · Lớp ----
    def _rebuild_scope_list(self) -> None:
        self.lst_scope_items.blockSignals(True)
        self.lst_scope_items.clear()
        self.grade_chks.clear()
        if self.rb_scope_all.isChecked():
            self.lst_scope_items.setEnabled(False)
            it = QListWidgetItem(f"🏫 Toàn trường ({len(self.project.classes)} lớp)")
            it.setCheckState(Qt.CheckState.Checked)
            self.lst_scope_items.addItem(it)
        elif self.rb_scope_grade.isChecked():
            self.lst_scope_items.setEnabled(True)
            grades = sorted({c.grade for c in self.project.classes if c.grade}, key=lambda g: int(g) if g.isdigit() else 99)
            for g in grades:
                cnt = sum(1 for c in self.project.classes if c.grade == g)
                it = QListWidgetItem(f"📚 Khối {g} ({cnt} lớp)")
                it.setFlags(it.flags() | Qt.ItemFlag.ItemIsUserCheckable)
                it.setCheckState(Qt.CheckState.Unchecked)
                it.setData(Qt.ItemDataRole.UserRole, ("grade", g))
                self.lst_scope_items.addItem(it)
        else:
            self.lst_scope_items.setEnabled(True)
            for c in sorted(self.project.classes, key=lambda x: (int(x.grade) if x.grade.isdigit() else 99, x.name)):
                cp = self.project.school.campus_by_id(c.campus_id) if self.project.school.has_campuses else None
                cp_txt = f" [{cp.short_name}]" if cp else ""
                blk_txt = f" · {len(c.blocked_slots)} ô khóa" if c.blocked_slots else ""
                it = QListWidgetItem(f"🚪 Lớp {c.name}{cp_txt}{blk_txt}")
                it.setFlags(it.flags() | Qt.ItemFlag.ItemIsUserCheckable)
                it.setCheckState(Qt.CheckState.Unchecked)
                it.setData(Qt.ItemDataRole.UserRole, ("class", c.id))
                self.lst_scope_items.addItem(it)
        self.lst_scope_items.blockSignals(False)
        self._on_scope_selection_changed()

    def _on_scope_mode_changed(self) -> None:
        self._rebuild_scope_list()

    def _selected_scope_classes(self) -> list:
        if self.rb_scope_all.isChecked():
            return list(self.project.classes)
        targets = []
        cls_map = self.project.class_map()
        for i in range(self.lst_scope_items.count()):
            it = self.lst_scope_items.item(i)
            if it and it.checkState() == Qt.CheckState.Checked:
                data = it.data(Qt.ItemDataRole.UserRole)
                if isinstance(data, tuple):
                    kind, val = data
                    if kind == "grade":
                        targets.extend(c for c in self.project.classes if c.grade == val)
                    elif kind == "class" and val in cls_map:
                        targets.append(cls_map[val])
        return targets

    def _on_scope_selection_changed(self, *_args) -> None:
        grid = self.project.school.time_grid
        if self.rb_scope_all.isChecked():
            # Toàn trường: đồng bộ trực tiếp với time_grid.disabled_slots (cùng nguồn với Tab Khung tiết!)
            all_locked = set(grid.disabled_slots)
            if self.project.classes:
                common_cls = set(self.project.classes[0].blocked_slots)
                for c in self.project.classes[1:]:
                    common_cls &= set(c.blocked_slots)
                all_locked |= common_cls
            self.lbl_scope_grid_hdr.setText(
                f"🏫 Đang chỉnh lưới khóa TOÀN TRƯỜNG ({len(self.project.classes)} lớp · {len(all_locked)} ô khóa, đồng bộ 100% với Tab Khung tiết)"
            )
            self.scope_grid.set_data(grid, all_locked, allow_toggle_disabled=True)
            return

        targets = self._selected_scope_classes()
        if not targets:
            self.lbl_scope_grid_hdr.setText("⚠️ Tích chọn Toàn trường, Khối hoặc Lớp ở cột bên trái để xem & khóa tiết.")
            self.scope_grid.set_data(grid, set(), allow_toggle_disabled=False)
            return
        common = set(targets[0].blocked_slots)
        for c in targets[1:]:
            common &= set(c.blocked_slots)
        # Kiểm tra nếu có ô khóa thuộc khung giờ cũ (VD: Chiều T2-T4 sau khi đổi khung thành Chiều T7-T10)
        valid_keys = {
            slot_key(d, s, p)
            for d in grid.days
            for s in ("morning", "afternoon")
            for p in grid.session_periods(s)
        }
        stale_cnt = len(common - valid_keys)
        stale_txt = f" — có {stale_cnt} ô thuộc khung giờ cũ (bấm 'Mở hết' hoặc 'Xóa dòng chọn' để dọn)" if stale_cnt else ""
        self.lbl_scope_grid_hdr.setText(f"🎯 Đang chỉnh lưới khóa cho: {len(targets)} lớp đã chọn (khóa riêng {len(common)} ô{stale_txt})")
        if targets[0].blocked_note and not self.ed_blk_note.text().strip():
            self.ed_blk_note.setText(targets[0].blocked_note)
        self.scope_grid.set_data(grid, common & valid_keys, allow_toggle_disabled=False)

    def _on_scope_grid_changed(self, _slots: set[str]) -> None:
        # Tự động áp dụng ngay khi người dùng click trên lưới để siêu nhanh!
        self._apply_scope_grid_now(silent=True)

    def _apply_scope_grid_now(self, silent: bool = False) -> None:
        grid = self.project.school.time_grid
        locked = set(self.scope_grid.locked_slots())
        note = self.ed_blk_note.text().strip()

        if self.rb_scope_all.isChecked():
            # Đồng bộ thẳng vào time_grid.disabled_slots và dọn các khóa trùng trong từng lớp
            grid.disabled_slots = sorted(locked)
            for c in self.project.classes:
                c.blocked_slots = sorted(set(c.blocked_slots) - locked)
            self.lbl_scope_grid_hdr.setText(
                f"🏫 Đang chỉnh lưới khóa TOÀN TRƯỜNG ({len(self.project.classes)} lớp · {len(locked)} ô khóa, đồng bộ 100% với Tab Khung tiết)"
            )
            self._render_class_blocks_table()
            self.project_changed.emit()
            if not silent:
                QMessageBox.information(self, "Đã áp dụng Toàn trường", f"Đã lưu {len(locked)} ô khóa toàn trường (đồng bộ với Tab Khung tiết).")
            return

        targets = self._selected_scope_classes()
        if not targets:
            if not silent:
                QMessageBox.information(self, "Chưa chọn phạm vi", "Hãy chọn Toàn trường, hoặc tích ít nhất 1 Khối / Lớp ở cột bên trái.")
            return
        # Nếu người dùng tích chọn TẤT CẢ các lớp/khối -> đồng bộ luôn vào time_grid.disabled_slots để Tab Khung tiết hiện khớp 100%!
        if len(targets) == len(self.project.classes) and self.project.classes:
            grid.disabled_slots = sorted(set(grid.disabled_slots) | locked)
            for c in self.project.classes:
                c.blocked_slots = sorted(set(c.blocked_slots) - locked)
        else:
            for c in targets:
                c.blocked_slots = sorted(locked)
                c.blocked_note = note if locked else ""
        self._render_class_blocks_table()
        self.project_changed.emit()
        if not silent:
            QMessageBox.information(self, "Đã áp dụng", f"Đã lưu {len(locked)} ô khóa cho {len(targets)} lớp.")

    def _clear_scope_blocks(self) -> None:
        grid = self.project.school.time_grid
        if self.rb_scope_all.isChecked():
            grid.disabled_slots = []
            for c in self.project.classes:
                c.blocked_slots = []
                c.blocked_note = ""
            self.scope_grid.set_data(grid, set(), allow_toggle_disabled=True)
            self._render_class_blocks_table()
            self.project_changed.emit()
            return
        targets = self._selected_scope_classes()
        if not targets:
            return
        for c in targets:
            c.blocked_slots = []
            c.blocked_note = ""
        self.scope_grid.set_data(grid, set(), allow_toggle_disabled=False)
        self._render_class_blocks_table()
        self.project_changed.emit()

    def _summarize_slots_vn(self, slot_set: set[str]) -> str:
        grid = self.project.school.time_grid
        desc_parts = []
        used: set[str] = set()
        for s, s_lbl in (("morning", "Sáng"), ("afternoon", "Chiều")):
            plist = grid.session_periods(s)
            if not plist:
                continue
            full_days = [d for d in grid.days if all(slot_key(d, s, p) in slot_set for p in plist)]
            if full_days:
                desc_parts.append(f"{s_lbl} {', '.join(full_days)}")
                for d in full_days:
                    for p in plist:
                        used.add(slot_key(d, s, p))
        rem = slot_set - used
        if rem:
            # Gom theo (session, period) nếu khóa cùng 1 tiết ở nhiều ngày (VD: Chiều T10: T2..T6)
            by_sp: dict[tuple[str, int], list[str]] = {}
            for sk in rem:
                parts = sk.split("|")
                if len(parts) == 3:
                    by_sp.setdefault((parts[1], int(parts[2])), []).append(parts[0])
            for (s, p), ds in sorted(by_sp.items()):
                s_lbl = "Sáng" if s == "morning" else "Chiều"
                ds_ord = [d for d in grid.days if d in ds]
                desc_parts.append(f"{s_lbl} T{p} ({', '.join(ds_ord)})")
        return " · ".join(desc_parts) if desc_parts else f"{len(slot_set)} tiết"

    def _render_class_blocks_table(self) -> None:
        grid = self.project.school.time_grid
        rows_out: list[tuple[str, str, str, tuple]] = []  # (c0, c1, c2, meta_for_delete)
        if grid.disabled_slots:
            rows_out.append((
                "🏫 Toàn trường",
                self._summarize_slots_vn(set(grid.disabled_slots)),
                "Khóa khung toàn trường",
                ("school", []),
            ))
        groups: dict[tuple[tuple[str, ...], str], list] = {}
        for c in self.project.classes:
            if c.blocked_slots:
                k = (tuple(sorted(c.blocked_slots)), c.blocked_note)
                groups.setdefault(k, []).append(c)
        for (slots_tup, note), cls_list in groups.items():
            by_grade: dict[str, list[str]] = {}
            for c in cls_list:
                by_grade.setdefault(c.grade, []).append(c.name)
            if len(cls_list) == len(self.project.classes) and self.project.classes:
                lbl_txt = f"Toàn trường ({len(cls_list)} lớp)"
            else:
                lbl_parts = []
                for g in sorted(by_grade.keys(), key=lambda x: int(x) if x.isdigit() else 99):
                    total_g = sum(1 for x in self.project.classes if x.grade == g)
                    lbl_parts.append(f"Khối {g} ({total_g} lớp)" if len(by_grade[g]) == total_g and total_g > 1 else ", ".join(sorted(by_grade[g])))
                lbl_txt = " + ".join(lbl_parts)
            rows_out.append((lbl_txt, self._summarize_slots_vn(set(slots_tup)), note or "Nghỉ / khóa riêng", ("classes", [c.id for c in cls_list])))

        self._block_row_meta = [x[3] for x in rows_out]
        self.tbl_class_blocks.setRowCount(len(rows_out))
        for r, (c0, c1, c2, _meta) in enumerate(rows_out):
            self.tbl_class_blocks.setItem(r, 0, QTableWidgetItem(c0))
            self.tbl_class_blocks.setItem(r, 1, QTableWidgetItem(c1))
            self.tbl_class_blocks.setItem(r, 2, QTableWidgetItem(c2))

    def _delete_selected_block_row(self) -> None:
        row = self.tbl_class_blocks.currentRow()
        meta_list = getattr(self, "_block_row_meta", [])
        if row < 0 or row >= len(meta_list):
            QMessageBox.information(self, "Chọn ràng buộc cần xóa", "Hãy bấm chọn 1 dòng trong bảng «Tổng hợp Khối / Lớp đang khóa» rồi bấm Xóa.")
            return
        kind, cids = meta_list[row]
        if kind == "school":
            self.project.school.time_grid.disabled_slots = []
        else:
            cls_map = self.project.class_map()
            for cid in cids:
                if cid in cls_map:
                    cls_map[cid].blocked_slots = []
                    cls_map[cid].blocked_note = ""
        self._on_scope_selection_changed()
        self._render_class_blocks_table()
        self.project_changed.emit()

    def _clear_all_blocks_everywhere(self) -> None:
        ans = QMessageBox.question(self, "Xóa tất cả khóa tiết", "Xóa toàn bộ ràng buộc khóa tiết của Toàn trường và tất cả các Khối / Lớp?")
        if ans != QMessageBox.StandardButton.Yes:
            return
        self.project.school.time_grid.disabled_slots = []
        for c in self.project.classes:
            c.blocked_slots = []
            c.blocked_note = ""
        self._on_scope_selection_changed()
        self._render_class_blocks_table()
        self.project_changed.emit()

    # ---- Logic Tab 3 & Tab 4 ----
    def _apply_vietnam_best_practices(self) -> None:
        """Áp dụng trọn gói Bộ chuẩn Kinh nghiệm xếp TKB THCS/THPT Việt Nam."""
        r = self.project.rules
        r.pack_class_from_start = True
        r.max_same_subject_per_day = 2
        r.min_class_afternoon_periods = 2
        r.max_heavy_per_session = 3
        r.max_heavy_per_day = 5
        r.rule_levels.update({
            "class_gap": "hard",
            "class_start_late": "hard",
            "class_afternoon_orphan": "high",
            "teacher_gap": "high",
            "teacher_orphan_session": "high",
            "teacher_leave_wish": "high",
            "teacher_cross_campus_day": "high",
            "teacher_extra_branch_day": "high",
            "teacher_cross_lunch": "high",
            "subject_split_same_session": "hard",
            "subject_consecutive_days": "normal",
            "heavy_late_period": "high",
        })
        r.sync_weights_from_levels()
        if not r.subject_groups:
            self._seed_ct2018_groups()
        self.load_from_project(self.project)
        self.project_changed.emit()
        QMessageBox.information(
            self,
            "Đã áp dụng Bộ chuẩn Kinh nghiệm",
            "Đã bật trọn gói các quy tắc vàng xếp TKB THCS/THPT:\n"
            "• CẤM TUYỆT ĐỐI lủng tiết giữa buổi & trống tiết đầu buổi lớp\n"
            "• 2 tiết cùng môn trong 1 buổi xếp liền nhau\n"
            "• Không học dồn nhóm KHTN (Lý-Hóa-Sinh) & Sử-Địa trong 1 ngày\n"
            "• Môn nặng tránh cuối buổi, Thể dục tránh nắng gắt\n"
            "• Giảm tối đa buổi mồ côi 1 tiết & dạy thông trưa của GV",
        )

    def _render_sg_table(self) -> None:
        sgs = self.project.rules.subject_groups
        self.tbl_sg.setRowCount(len(sgs))
        for r, sg in enumerate(sgs):
            self.tbl_sg.setItem(r, 0, QTableWidgetItem(sg.name))
            self.tbl_sg.setItem(r, 1, QTableWidgetItem(", ".join(sg.subjects)))
            self.tbl_sg.setItem(r, 2, QTableWidgetItem(str(sg.max_per_day)))

    def _seed_ct2018_groups(self) -> None:
        self.project.rules.subject_groups = [
            SubjectGroupRule(id=new_id("sg"), name="Nhóm KHTN (Lý-Hóa-Sinh)", subjects=["Vật lí", "Hóa học", "Sinh học", "Lý", "Hoá", "Sinh"], max_per_day=2),
            SubjectGroupRule(id=new_id("sg"), name="Nhóm Sử - Địa", subjects=["Lịch sử", "Địa lí", "Sử", "Địa"], max_per_day=2),
        ]
        self._render_sg_table()
        self.project_changed.emit()

    def _delete_subject_group(self) -> None:
        row = self.tbl_sg.currentRow()
        if 0 <= row < len(self.project.rules.subject_groups):
            self.project.rules.subject_groups.pop(row)
            self._render_sg_table()
            self.project_changed.emit()

    def _apply_profile(self, prof: str) -> None:
        lv = dict(DEFAULT_RULE_LEVELS)
        lv["class_gap"] = "hard"
        if prof == "teacher_first":
            lv.update({"teacher_gap": "hard", "teacher_orphan_session": "high", "teacher_leave_wish": "hard", "teacher_cross_lunch": "high"})
        elif prof == "class_first":
            lv.update({"class_gap": "hard", "class_start_late": "hard", "class_afternoon_orphan": "hard", "subject_split_same_session": "hard", "heavy_late_period": "high"})
        elif prof == "campus_first":
            lv.update({"teacher_cross_campus_day": "hard", "teacher_extra_branch_day": "high", "teacher_orphan_session": "high"})
        self.project.rules.rule_levels = lv
        self.project.rules.sync_weights_from_levels()
        self.load_from_project(self.project)
        self.project_changed.emit()

    def _save_fields(self) -> None:
        if self._loading:
            return
        r = self.project.rules
        r.pack_class_from_start = self.chk_pack.isChecked()
        r.equal_periods_per_session_in_grade = self.chk_equal_grade.isChecked()
        r.pack_empty_to_end_of_week = self.chk_pack_end.isChecked()
        r.always_prefer_teacher_day_off = self.chk_always_day_off.isChecked()
        self.chk_quick_all_day_off.blockSignals(True)
        self.chk_quick_all_day_off.setChecked(r.always_prefer_teacher_day_off)
        self.chk_quick_all_day_off.blockSignals(False)
        self._update_quick_off_stats()
        r.check_home_room_collision = self.chk_home_room.isChecked()
        r.forbid_teacher_cross_lunch = self.chk_no_lunch.isChecked()
        r.max_same_subject_per_day = self.sp_max_same.value()
        r.max_class_periods_per_day = self.sp_max_cls_day.value()
        r.min_class_afternoon_periods = self.sp_min_af.value()
        r.max_heavy_per_session = self.sp_max_heavy_sess.value()
        r.max_heavy_per_day = self.sp_max_heavy_day.value()
        r.max_teacher_periods_per_day = self.sp_max_t_day.value()
        r.max_teacher_periods_per_session = self.sp_max_t_sess.value()
        r.max_teacher_consecutive = self.sp_max_consec.value()
        r.time_limit_seconds = self.sp_time_limit.value()
        r.beautify_seconds = self.sp_beauty_sec.value()
        r.portfolio_runs = self.sp_portfolio.value()
        for k, cb in self.rule_combos.items():
            r.rule_levels[k] = str(cb.currentData() or "normal")
        r.sync_weights_from_levels()
        self.project_changed.emit()

    def run_check_now(self) -> None:
        rep = run_diagnostics(self.project)
        self.tbl_diag.setRowCount(len(rep.issues))
        for r, issue in enumerate(rep.issues):
            sev_lbl = "❌ Lỗi cứng" if issue.severity == "error" else ("⚠️ Cảnh báo" if issue.severity == "warn" else "✅ Đạt")
            it0 = QTableWidgetItem(sev_lbl)
            if issue.severity == "error":
                it0.setBackground(QBrush(QColor("#FEE2E2")))
                it0.setForeground(QBrush(QColor("#991B1B")))
            elif issue.severity == "warn":
                it0.setBackground(QBrush(QColor("#FEF3C7")))
                it0.setForeground(QBrush(QColor("#92400E")))
            else:
                it0.setBackground(QBrush(QColor("#DCFCE7")))
                it0.setForeground(QBrush(QColor("#166534")))
            self.tbl_diag.setItem(r, 0, it0)
            self.tbl_diag.setItem(r, 1, QTableWidgetItem(issue.category))
            self.tbl_diag.setItem(r, 2, QTableWidgetItem(issue.message))
            self.tbl_diag.setItem(r, 3, QTableWidgetItem(issue.suggestion))
            self.tbl_diag.resizeRowToContents(r)

        if rep.ok:
            self.lbl_diag_status.setText(f"✅ Hợp lệ ({len(rep.warnings)} cảnh báo nhẹ) — Sẵn sàng xếp Thời khóa biểu!")
            self.lbl_diag_status.setStyleSheet("font-weight: 700; color: #166534;")
        else:
            self.lbl_diag_status.setText(f"❌ Phát hiện {len(rep.errors)} lỗi cứng cần xử lý trước khi xếp!")
            self.lbl_diag_status.setStyleSheet("font-weight: 700; color: #BE123C;")
