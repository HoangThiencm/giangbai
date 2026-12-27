"""Bước 4: Chạy Solver trên QThread, Bảng điểm chất lượng, 5 góc nhìn TKB & Chỉnh tay Xanh/Vàng/Đỏ."""

from __future__ import annotations

from copy import deepcopy

from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QAction, QBrush, QColor, QFont, QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFrame,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QInputDialog,
    QLabel,
    QLineEdit,
    QMenu,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QSizePolicy,
    QSplitter,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from core.ai_runner import AiScheduleWorker
from core.beautifier import (
    apply_manual_move,
    audit_schedule,
    build_assignment_reconciliation,
    build_teacher_scorecard,
    evaluate_manual_move,
    optimize_single_teacher,
)
from core.curriculum import color_for_subject
from core.models import (
    DAY_LABELS,
    SESSION_LABELS,
    PinnedLesson,
    ScheduledLesson,
    ScheduleResult,
    TkbProject,
    new_id,
    slot_key,
)
from core.solver import solve_portfolio, solve_schedule
from ui.widgets.visual_lock_grid import strip_vn


class _DraggableClassTable(QTableWidget):
    """Bảng TKB Lớp hỗ trợ cả Kéo–Thả trực tiếp (Drag & Drop) lẫn Click-to-Swap."""

    cell_drag_dropped = Signal(int, int, int, int)  # src_r, src_c, dst_r, dst_c

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._drag_start_rc: tuple[int, int] | None = None

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            idx = self.indexAt(event.position().toPoint())
            if idx.isValid() and idx.column() > 0:
                self._drag_start_rc = (idx.row(), idx.column())
            else:
                self._drag_start_rc = None
        super().mousePressEvent(event)

    def mouseReleaseEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton and self._drag_start_rc is not None:
            idx = self.indexAt(event.position().toPoint())
            sr, sc = self._drag_start_rc
            self._drag_start_rc = None
            if idx.isValid() and idx.column() > 0 and (idx.row(), idx.column()) != (sr, sc):
                self.cell_drag_dropped.emit(sr, sc, idx.row(), idx.column())
                return
        super().mouseReleaseEvent(event)


class SolverWorker(QThread):
    progress = Signal(int, str)
    finished_portfolio = Signal(object)  # list[ScheduleResult]
    failed = Signal(str)

    def __init__(self, project: TkbProject, multi_start: bool = False) -> None:
        super().__init__()
        self._project = deepcopy(project)
        self._multi_start = multi_start
        self._cancel = False

    def request_cancel(self) -> None:
        self._cancel = True

    def run(self) -> None:
        try:
            if self._multi_start:
                top = solve_portfolio(
                    self._project,
                    runs=max(2, self._project.rules.portfolio_runs),
                    top_k=3,
                    progress_cb=lambda p, msg: self.progress.emit(p, msg),
                    cancel_check=lambda: self._cancel,
                )
                self.finished_portfolio.emit(top)
            else:
                res = solve_schedule(
                    self._project,
                    progress_cb=lambda p, msg: self.progress.emit(p, msg),
                    cancel_check=lambda: self._cancel,
                )
                self.finished_portfolio.emit([res])
        except Exception as exc:
            self.failed.emit(str(exc))


class TabSchedule(QWidget):
    project_changed = Signal()

    def __init__(self, project: TkbProject, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.project = project
        self._worker: SolverWorker | None = None
        self._ai_worker: AiScheduleWorker | None = None
        self._undo_stack: list[list[ScheduledLesson]] = []
        self._redo_stack: list[list[ScheduledLesson]] = []
        self._selected_uid: str = ""
        self._class_view_rows: list[tuple[str, int]] = []
        self._build_ui()
        self.load_from_project(project)

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(10, 6, 10, 8)
        root.setSpacing(6)

        # ---- Thanh điều khiển Xếp lịch gọn 1 hàng + dải chỉ số siêu gọn (tối đa hóa diện tích bảng TKB!) ----
        ctrl = QHBoxLayout()
        ctrl.setSpacing(6)
        self.btn_solve = QPushButton("⚡ Xếp Nhanh")
        self.btn_solve.setProperty("class", "primary")
        self.btn_solve.setFixedHeight(34)
        self.btn_solve.clicked.connect(lambda: self.start_solve(multi_start=False))
        ctrl.addWidget(self.btn_solve)

        self.btn_solve_pro = QPushButton("🏆 Xếp Tối ưu (Top-3)")
        self.btn_solve_pro.setProperty("class", "accent")
        self.btn_solve_pro.setFixedHeight(34)
        self.btn_solve_pro.clicked.connect(lambda: self.start_solve(multi_start=True))
        ctrl.addWidget(self.btn_solve_pro)

        self.btn_solve_ai = QPushButton("🤖 Dùng AI xếp TKB")
        self.btn_solve_ai.setToolTip("Gọi Antigravity CLI (ACLI) phân tích dữ liệu và tự tối ưu TKB rồi kiểm định lại 100% ràng buộc")
        self.btn_solve_ai.setFixedHeight(34)
        self.btn_solve_ai.clicked.connect(self.start_ai_solve)
        ctrl.addWidget(self.btn_solve_ai)

        self.btn_stop = QPushButton("⏹ Dừng")
        self.btn_stop.setProperty("class", "danger")
        self.btn_stop.setFixedHeight(34)
        self.btn_stop.setEnabled(False)
        self.btn_stop.clicked.connect(self._stop_solve)
        ctrl.addWidget(self.btn_stop)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setFixedHeight(26)
        self.progress_bar.setMaximumWidth(150)
        ctrl.addWidget(self.progress_bar)

        self.lbl_status = QLabel("Sẵn sàng xếp lịch.")
        self.lbl_status.setProperty("class", "muted")
        self.lbl_status.setMinimumWidth(0)
        self.lbl_status.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        ctrl.addWidget(self.lbl_status, 1)

        self.portfolio_bar = QHBoxLayout()
        self.portfolio_buttons: list[QPushButton] = []
        for idx_p in range(3):
            bp = QPushButton(f"PA #{idx_p + 1}")
            bp.setFixedHeight(28)
            bp.setVisible(False)
            bp.clicked.connect(lambda _c=False, i=idx_p: self._select_portfolio_index(i))
            self.portfolio_buttons.append(bp)
            self.portfolio_bar.addWidget(bp)
        ctrl.addLayout(self.portfolio_bar)

        self.btn_undo = QPushButton("↶")
        self.btn_undo.setToolTip("Hoàn tác (Ctrl+Z)")
        self.btn_undo.setFixedSize(34, 32)
        self.btn_undo.setEnabled(False)
        self.btn_undo.clicked.connect(self.undo)
        ctrl.addWidget(self.btn_undo)

        self.btn_redo = QPushButton("↷")
        self.btn_redo.setToolTip("Làm lại (Ctrl+Y)")
        self.btn_redo.setFixedSize(34, 32)
        self.btn_redo.setEnabled(False)
        self.btn_redo.clicked.connect(self.redo)
        ctrl.addWidget(self.btn_redo)

        self.btn_clear_pins = QPushButton("🔓 Bỏ ghim")
        self.btn_clear_pins.setFixedHeight(32)
        self.btn_clear_pins.clicked.connect(self._clear_all_pins)
        ctrl.addWidget(self.btn_clear_pins)
        root.addLayout(ctrl)

        # ---- Dải Scorecard 1 hàng mảnh (cao 30px thay vì thẻ to tốn chỗ!) ----
        kpi_frame = QFrame()
        kpi_frame.setProperty("class", "card")
        kpi_frame.setFixedHeight(32)
        kpi_frame.setMinimumWidth(0)
        kpi_bar = QHBoxLayout(kpi_frame)
        kpi_bar.setContentsMargins(10, 2, 10, 2)
        kpi_bar.setSpacing(14)
        self.kpi_cards: dict[str, QLabel] = {}
        for key, title in [
            ("score", "Điểm đẹp:"),
            ("placed", "Đã xếp:"),
            ("hard", "Lỗi cứng:"),
            ("cls_holes", "Lủng lớp:"),
            ("t_gaps", "Lỗ GV:"),
            ("t_orphans", "Mồ côi GV:"),
            ("campus", "Đổi PH:"),
        ]:
            pair = QHBoxLayout()
            pair.setSpacing(4)
            l = QLabel(title)
            l.setProperty("class", "kpiLbl")
            v = QLabel("—")
            v.setStyleSheet("font-weight: 800; color: #0F6B5C; background: transparent;")
            pair.addWidget(l)
            pair.addWidget(v)
            self.kpi_cards[key] = v
            kpi_bar.addLayout(pair)
        kpi_bar.addStretch(1)
        root.addWidget(kpi_frame)

        # ---- 6 Góc nhìn TKB ----
        self.views = QTabWidget()
        self.views.setMinimumWidth(0)
        self.views.addTab(self._build_master_view(), "🗓 Tổng thể toàn trường")
        self.views.addTab(self._build_class_view(), "🏫 Theo Lớp (Kéo-Thả & Lịch GV trực tiếp)")
        self.views.addTab(self._build_teacher_view(), "👩‍🏫 Theo Giáo viên")
        self.views.addTab(self._build_scorecard_view(), "🏆 Xếp hạng Chất lượng GV")
        self.views.addTab(self._build_room_view(), "🧪 Theo Phòng BM")
        self.views.addTab(self._build_audit_view(), "🩺 Kiểm tra & Đối chiếu")
        root.addWidget(self.views, 1)

        # Phím tắt Undo / Redo
        QShortcut(QKeySequence("Ctrl+Z"), self).activated.connect(self.undo)
        QShortcut(QKeySequence("Ctrl+Y"), self).activated.connect(self.redo)

    def _build_master_view(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(6, 6, 6, 6)
        flt = QHBoxLayout()
        flt.addWidget(QLabel("Lọc phân hiệu:"))
        self.cb_master_campus = QComboBox()
        self.cb_master_campus.currentIndexChanged.connect(self._render_master_table)
        flt.addWidget(self.cb_master_campus)
        flt.addWidget(QLabel("Lọc buổi:"))
        self.cb_master_session = QComboBox()
        self.cb_master_session.addItem("Cả ngày (Sáng + Chiều)", "all")
        self.cb_master_session.addItem("Chỉ buổi Sáng", "morning")
        self.cb_master_session.addItem("Chỉ buổi Chiều", "afternoon")
        self.cb_master_session.currentIndexChanged.connect(self._render_master_table)
        flt.addWidget(self.cb_master_session)
        flt.addStretch(1)
        lay.addLayout(flt)

        self.tbl_master = QTableWidget()
        self.tbl_master.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.tbl_master.verticalHeader().setVisible(False)
        lay.addWidget(self.tbl_master, 1)
        return w

    def _build_class_view(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(6, 6, 6, 6)
        top = QHBoxLayout()
        top.addWidget(QLabel("Chọn lớp:"))
        self.cb_class = QComboBox()
        self.cb_class.setMinimumWidth(180)
        self.cb_class.currentIndexChanged.connect(self._on_class_changed)
        top.addWidget(self.cb_class)

        self.lbl_edit_hint = QLabel("💡 Kéo–Thả trực tiếp hoặc Click 1 ô tiết → tô XANH/VÀNG/ĐỎ và hiện ngay lịch toàn tuần của GV đó bên dưới. Chuột phải để Ghim 🔒.")
        self.lbl_edit_hint.setWordWrap(True)
        self.lbl_edit_hint.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        self.lbl_edit_hint.setProperty("class", "muted")
        top.addWidget(self.lbl_edit_hint, 1)

        btn_deselect = QPushButton("Bỏ chọn ô")
        btn_deselect.clicked.connect(self._clear_selection)
        top.addWidget(btn_deselect)
        lay.addLayout(top)

        # Split-View kiểu aSc TimeTables: Bảng Lớp (trên) + Thanh Lịch GV Trực tiếp (dưới)
        splitter = QSplitter(Qt.Orientation.Vertical)
        self.tbl_class = _DraggableClassTable()
        self.tbl_class.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.tbl_class.setSelectionMode(QTableWidget.SelectionMode.NoSelection)
        self.tbl_class.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tbl_class.verticalHeader().setVisible(False)
        self.tbl_class.cellClicked.connect(self._on_class_cell_clicked)
        self.tbl_class.cell_drag_dropped.connect(self._on_class_drag_drop)
        self.tbl_class.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.tbl_class.customContextMenuRequested.connect(self._on_class_context_menu)
        splitter.addWidget(self.tbl_class)

        strip_box = QGroupBox("Thanh Lịch Giáo viên Trực tiếp (tự cập nhật theo tiết bạn chọn ở bảng trên)")
        slay = QVBoxLayout(strip_box)
        slay.setContentsMargins(6, 6, 6, 6)
        self.lbl_live_teacher = QLabel("Chọn 1 tiết ở bảng Lớp phía trên để xem ngay lịch toàn tuần của giáo viên dạy tiết đó.")
        self.lbl_live_teacher.setStyleSheet("font-weight: 700; color: #0F6B5C;")
        self.lbl_live_teacher.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        slay.addWidget(self.lbl_live_teacher)
        self.tbl_live_teacher = QTableWidget()
        self.tbl_live_teacher.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.tbl_live_teacher.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tbl_live_teacher.verticalHeader().setVisible(False)
        self.tbl_live_teacher.setMaximumHeight(200)
        slay.addWidget(self.tbl_live_teacher)
        splitter.addWidget(strip_box)
        splitter.setSizes([420, 190])
        lay.addWidget(splitter, 1)
        return w

    def _build_scorecard_view(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(6, 6, 6, 6)
        tb = QHBoxLayout()
        lbl_sc_hint = QLabel("Bảng xếp hạng chất lượng từng Giáo viên (sắp người cần tối ưu nhất lên đầu — nháy đúp để mở lịch GV):")
        lbl_sc_hint.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        tb.addWidget(lbl_sc_hint, 1)
        btn_polish = QPushButton("⚡ Tối ưu thêm lịch hiện tại")
        btn_polish.setProperty("class", "primary")
        btn_polish.clicked.connect(self._polish_current_schedule)
        tb.addWidget(btn_polish)
        lay.addLayout(tb)

        self.tbl_scorecard = QTableWidget(0, 10)
        self.tbl_scorecard.setHorizontalHeaderLabels([
            "Giáo viên", "Môn", "Tổng tiết", "Số ngày", "Số buổi", "Lỗ trống", "Mồ côi", "Thông trưa", "Đổi PH", "Nguyện vọng nghỉ"
        ])
        self.tbl_scorecard.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tbl_scorecard.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.tbl_scorecard.setAlternatingRowColors(True)
        self.tbl_scorecard.cellDoubleClicked.connect(self._on_scorecard_jump)
        lay.addWidget(self.tbl_scorecard, 1)
        return w

    def _build_teacher_view(self) -> QWidget:
        w = QWidget()
        w.setMinimumWidth(0)
        lay = QVBoxLayout(w)
        lay.setContentsMargins(6, 6, 6, 6)
        lay.setSpacing(6)
        top = QHBoxLayout()
        top.setSpacing(8)
        self.ed_find_teacher = QLineEdit()
        self.ed_find_teacher.setPlaceholderText("🔍 Tìm nhanh GV (không dấu)...")
        self.ed_find_teacher.setClearButtonEnabled(True)
        self.ed_find_teacher.setFixedWidth(175)
        self.ed_find_teacher.textChanged.connect(self._filter_teacher_combo)
        top.addWidget(self.ed_find_teacher)

        self.cb_teacher = QComboBox()
        self.cb_teacher.setMinimumWidth(190)
        self.cb_teacher.setMaximumWidth(260)
        self.cb_teacher.currentIndexChanged.connect(self._render_teacher_table)
        top.addWidget(self.cb_teacher)

        btn_t_pin = QPushButton("📌 Ghim / Bỏ ghim")
        btn_t_pin.setToolTip("Khóa cứng tiết đang chọn trên lưới TKB giáo viên để lần xếp lại không di chuyển tiết đó.")
        btn_t_pin.clicked.connect(self._teacher_toggle_pin_selected)
        top.addWidget(btn_t_pin)

        btn_t_lock = QPushButton("⛔ Khóa / Mở ô bận")
        btn_t_lock.setToolTip("Khóa cứng ô đang chọn thành ô Bận/Nghỉ của giáo viên (lần xếp tới sẽ cấm xếp vào ô này).")
        btn_t_lock.clicked.connect(self._teacher_toggle_unavail_selected)
        top.addWidget(btn_t_lock)

        btn_t_clear_lock = QPushButton("🔓 Mở hết ô bận GV")
        btn_t_clear_lock.setProperty("class", "danger")
        btn_t_clear_lock.clicked.connect(self._teacher_clear_all_unavail)
        top.addWidget(btn_t_clear_lock)
        top.addStretch(1)
        lay.addLayout(top)

        # Dòng thông tin tổng hợp GV tách riêng 1 dòng gọn -> KHÔNG BAO GIỜ đẩy bảng TKB tràn khỏi mép phải!
        info_row = QHBoxLayout()
        info_row.setSpacing(12)
        self.lbl_teacher_info = QLabel("")
        self.lbl_teacher_info.setStyleSheet("font-weight: 700; color: #0F6B5C;")
        self.lbl_teacher_info.setWordWrap(True)
        self.lbl_teacher_info.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        info_row.addWidget(self.lbl_teacher_info, 1)
        lay.addLayout(info_row)

        hint = QLabel("💡 Khóa cứng trực tiếp trên lưới GV: Nháy đúp ô có tiết = Ghim/Bỏ ghim tiết · Nháy đúp ô trống = Khóa/Mở ô bận · Chuột phải = Khóa cả buổi hoặc cả ngày.")
        hint.setStyleSheet("color: #64748B; font-size: 12px;")
        hint.setWordWrap(True)
        hint.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        lay.addWidget(hint)

        self.tbl_teacher = QTableWidget()
        self.tbl_teacher.setMinimumWidth(0)
        self.tbl_teacher.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.tbl_teacher.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tbl_teacher.verticalHeader().setVisible(False)
        self.tbl_teacher.cellDoubleClicked.connect(self._on_teacher_cell_double_clicked)
        self.tbl_teacher.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.tbl_teacher.customContextMenuRequested.connect(self._on_teacher_context_menu)
        lay.addWidget(self.tbl_teacher, 1)
        return w

    def _build_room_view(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(6, 6, 6, 6)
        top = QHBoxLayout()
        top.addWidget(QLabel("Chọn phòng bộ môn:"))
        self.cb_room = QComboBox()
        self.cb_room.setMinimumWidth(240)
        self.cb_room.currentIndexChanged.connect(self._render_room_table)
        top.addWidget(self.cb_room)
        top.addStretch(1)
        lay.addLayout(top)

        self.tbl_room = QTableWidget()
        self.tbl_room.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.tbl_room.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tbl_room.verticalHeader().setVisible(False)
        lay.addWidget(self.tbl_room, 1)
        return w

    def _build_audit_view(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(6, 6, 6, 6)
        lay.setSpacing(6)

        tb = QHBoxLayout()
        btn_recheck = QPushButton("🔍 Kiểm tra toàn diện ngay")
        btn_recheck.setProperty("class", "primary")
        btn_recheck.clicked.connect(self._run_full_audit_now)
        tb.addWidget(btn_recheck)

        self.chk_only_missing = QCheckBox("Chỉ hiện dòng Thiếu / Thừa tiết")
        self.chk_only_missing.toggled.connect(self._render_audit_table)
        tb.addWidget(self.chk_only_missing)

        self.lbl_recon_summary = QLabel("Chưa có dữ liệu kiểm tra.")
        self.lbl_recon_summary.setStyleSheet("font-weight: 700; color: #0F6B5C;")
        tb.addWidget(self.lbl_recon_summary, 1)
        lay.addLayout(tb)

        splitter = QSplitter(Qt.Orientation.Vertical)

        # Bảng trên: Đối chiếu từng dòng Phân công (Yêu cầu vs Đã xếp vs Thiếu/Thừa)
        recon_box = QGroupBox("Đối chiếu Phân công vs Đã xếp (nháy đúp để mở lịch Lớp)")
        rl = QVBoxLayout(recon_box)
        rl.setContentsMargins(6, 6, 6, 6)
        self.tbl_recon = QTableWidget(0, 7)
        self.tbl_recon.setHorizontalHeaderLabels(["Lớp", "Môn học", "Giáo viên", "Yêu cầu", "Đã xếp", "Chênh lệch", "Trạng thái"])
        self.tbl_recon.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tbl_recon.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.tbl_recon.setAlternatingRowColors(True)
        self.tbl_recon.cellDoubleClicked.connect(self._on_recon_jump)
        rl.addWidget(self.tbl_recon)
        splitter.addWidget(recon_box)

        # Bảng dưới: Chi tiết lỗi cứng, lỗ trống, mồ côi & tiết chưa xếp
        warn_box = QGroupBox("Chi tiết Cảnh báo, Lỗi cứng & Tiết chưa xếp (nháy đúp để nhảy tới Lớp / GV)")
        wl = QVBoxLayout(warn_box)
        wl.setContentsMargins(6, 6, 6, 6)
        self.tbl_audit = QTableWidget(0, 4)
        self.tbl_audit.setHorizontalHeaderLabels(["Mức độ", "Loại", "Nội dung chi tiết", "Vị trí"])
        self.tbl_audit.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.tbl_audit.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.tbl_audit.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.tbl_audit.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        self.tbl_audit.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.tbl_audit.cellDoubleClicked.connect(self._on_audit_jump)
        wl.addWidget(self.tbl_audit)
        splitter.addWidget(warn_box)

        splitter.setSizes([280, 240])
        lay.addWidget(splitter, 1)
        return w

    # ------------------------------------------------------------------
    # Nạp dữ liệu & chạy Solver
    # ------------------------------------------------------------------
    def load_from_project(self, project: TkbProject) -> None:
        self.project = project
        self._selected_uid = ""
        self._refresh_combos()
        self._render_all()

    def _refresh_combos(self) -> None:
        self.cb_master_campus.blockSignals(True)
        self.cb_master_campus.clear()
        self.cb_master_campus.addItem("Tất cả phân hiệu", "")
        for cp in self.project.school.campuses:
            self.cb_master_campus.addItem(cp.name, cp.id)
        self.cb_master_campus.setVisible(self.project.school.has_campuses)
        self.cb_master_campus.blockSignals(False)

        self.cb_class.blockSignals(True)
        prev_c = self.cb_class.currentData()
        self.cb_class.clear()
        for c in sorted(self.project.classes, key=lambda x: (int(x.grade) if x.grade.isdigit() else 99, x.name)):
            self.cb_class.addItem(f"Lớp {c.name}", c.id)
        idx = self.cb_class.findData(prev_c)
        if idx >= 0:
            self.cb_class.setCurrentIndex(idx)
        self.cb_class.blockSignals(False)

        self._all_teacher_choices = [
            (t.id, f"{t.name} ({', '.join(t.subjects)})", strip_vn(f"{t.name} {' '.join(t.subjects)}"))
            for t in sorted(self.project.teachers, key=lambda x: x.name)
        ]
        self._filter_teacher_combo(self.ed_find_teacher.text() if hasattr(self, "ed_find_teacher") else "")

        self.cb_room.blockSignals(True)
        prev_r = self.cb_room.currentData()
        self.cb_room.clear()
        for rm in self.project.rooms:
            self.cb_room.addItem(f"{rm.name} ({', '.join(rm.subjects)})", rm.name)
        idx = self.cb_room.findData(prev_r)
        if idx >= 0:
            self.cb_room.setCurrentIndex(idx)
        self.cb_room.blockSignals(False)

    def start_solve(self, multi_start: bool = False) -> None:
        if (self._worker and self._worker.isRunning()) or (self._ai_worker and self._ai_worker.isRunning()):
            return
        self._selected_uid = ""
        self.btn_solve.setEnabled(False)
        self.btn_solve_pro.setEnabled(False)
        self.btn_solve_ai.setEnabled(False)
        self.btn_stop.setEnabled(True)
        self.progress_bar.setValue(2)
        self.lbl_status.setText("Đang khởi chạy Xếp Tối ưu (Top-3 phương án)..." if multi_start else "Đang khởi chạy bộ giải xếp Thời khóa biểu...")

        self._worker = SolverWorker(self.project, multi_start=multi_start)
        self._worker.progress.connect(self._on_progress)
        self._worker.finished_portfolio.connect(self._on_solved_portfolio)
        self._worker.failed.connect(self._on_failed)
        self._worker.start()

    def start_ai_solve(self) -> None:
        if (self._worker and self._worker.isRunning()) or (self._ai_worker and self._ai_worker.isRunning()):
            return
        extra_notes, ok = QInputDialog.getMultiLineText(
            self,
            "Dùng AI xếp TKB (Antigravity CLI)",
            "Ghi chú ưu tiên thêm cho AI (có thể để trống để AI xếp theo đúng ràng buộc đã khai báo):",
            "",
        )
        if not ok:
            return
        self._selected_uid = ""
        self.btn_solve.setEnabled(False)
        self.btn_solve_pro.setEnabled(False)
        self.btn_solve_ai.setEnabled(False)
        self.btn_stop.setEnabled(True)
        self.progress_bar.setValue(3)
        self.lbl_status.setText("Đang khởi chạy Antigravity CLI (ACLI) để xếp Thời khóa biểu...")

        self._ai_worker = AiScheduleWorker(self.project, extra_notes=extra_notes)
        self._ai_worker.progress.connect(self._on_progress)
        self._ai_worker.finished_ai.connect(self._on_ai_finished)
        self._ai_worker.start()

    def _on_ai_finished(self, ok: bool, res: ScheduleResult | None, msg: str) -> None:
        self.btn_solve.setEnabled(True)
        self.btn_solve_pro.setEnabled(True)
        self.btn_solve_ai.setEnabled(True)
        self.btn_stop.setEnabled(False)
        self.progress_bar.setValue(100 if ok else 0)
        if not ok or res is None:
            self.lbl_status.setText(f"⚠️ Dùng AI xếp TKB chưa áp dụng: {msg}")
            QMessageBox.warning(self, "Dùng AI xếp TKB", msg)
            return
        # Đặt phương án AI lên đầu danh sách so sánh Top-3 để người dùng đối chiếu trực tiếp với thuật toán cục bộ
        self.project.result = res
        port = [res] + list(self.project.portfolio or [])
        self.project.portfolio = port[:3]
        self._undo_stack.clear()
        self._redo_stack.clear()
        self._update_undo_buttons()
        self._render_all()
        self.project_changed.emit()
        self.lbl_status.setText(f"✅ Dùng AI xếp TKB hoàn tất: {msg}")

    def _stop_solve(self) -> None:
        if self._worker and self._worker.isRunning():
            self._worker.request_cancel()
            self.lbl_status.setText("Đang dừng và gom nghiệm tốt nhất hiện tại...")
        if self._ai_worker and self._ai_worker.isRunning():
            self._ai_worker.request_cancel()
            self.lbl_status.setText("Đang dừng tác vụ AI (ACLI)...")

    def _on_progress(self, pct: int, msg: str) -> None:
        self.progress_bar.setValue(pct)
        self.lbl_status.setText(msg)

    def _on_solved_portfolio(self, portfolio: list[ScheduleResult]) -> None:
        self.btn_solve.setEnabled(True)
        self.btn_solve_pro.setEnabled(True)
        self.btn_solve_ai.setEnabled(True)
        self.btn_stop.setEnabled(False)
        self.progress_bar.setValue(100)
        if not portfolio:
            return
        self.project.portfolio = portfolio
        self.project.result = portfolio[0]
        self._undo_stack.clear()
        self._redo_stack.clear()
        self._update_undo_buttons()
        self._refresh_portfolio_buttons()
        self._render_all()
        self.project_changed.emit()

        res = self.project.result
        if res.status == "infeasible":
            self.lbl_status.setText("❌ Không thể xếp do dữ liệu có lỗi ràng buộc cứng — xem chi tiết ở tab Cảnh báo.")
            self.views.setCurrentIndex(5)
        elif res.audit.hard_violations > 0:
            self.lbl_status.setText(
                f"⚠️ Đã xếp {res.placed_periods}/{res.total_required_periods} tiết ({res.elapsed_ms / 1000:.2f}s) — "
                f"CÓ {res.audit.hard_violations} LỖI CỨNG (xem tab Cảnh báo) · Điểm đẹp {res.audit.score}/100."
            )
            self.views.setCurrentIndex(5)
        else:
            gd = len(self.project.school.time_grid.days)
            t_days: dict[str, set[str]] = {}
            for ls in res.lessons:
                if ls.teacher_id:
                    t_days.setdefault(ls.teacher_id, set()).add(ls.day)
            off_cnt = sum(1 for ds in t_days.values() if len(ds) < gd)
            self.lbl_status.setText(
                f"✅ Đã xếp {res.placed_periods}/{res.total_required_periods} tiết ({res.elapsed_ms / 1000:.2f}s) · 0 lỗi cứng · "
                f"Điểm đẹp {res.audit.score}/100 · Lỗ GV: {res.audit.teacher_gaps} · Mồ côi GV: {res.audit.teacher_orphans} · "
                f"GV nghỉ ≥1 ngày: {off_cnt}/{len(t_days)}."
            )

    def _refresh_portfolio_buttons(self) -> None:
        port = self.project.portfolio or []
        for i, btn in enumerate(self.portfolio_buttons):
            if i < len(port) and len(port) > 1:
                r = port[i]
                btn.setText(f"PA #{i + 1}: {r.audit.score:.1f}đ (Lỗ:{r.audit.teacher_gaps})")
                btn.setVisible(True)
            else:
                btn.setVisible(False)

    def _select_portfolio_index(self, idx: int) -> None:
        port = self.project.portfolio or []
        if 0 <= idx < len(port):
            self.project.result = port[idx]
            self._selected_uid = ""
            self._render_all()
            self.project_changed.emit()

    def _on_failed(self, err: str) -> None:
        self.btn_solve.setEnabled(True)
        self.btn_solve_pro.setEnabled(True)
        self.btn_solve_ai.setEnabled(True)
        self.btn_stop.setEnabled(False)
        self.lbl_status.setText(f"❌ Lỗi khi xếp lịch: {err}")
        QMessageBox.critical(self, "Lỗi Solver", err)

    # ------------------------------------------------------------------
    # Render KPI & 6 góc nhìn
    # ------------------------------------------------------------------
    def _render_all(self) -> None:
        self._refresh_portfolio_buttons()
        self._render_kpis()
        self._render_master_table()
        self._render_class_table()
        self._render_live_teacher_strip()
        self._render_teacher_table()
        self._render_scorecard_table()
        self._render_room_table()
        self._render_audit_table()

    def _render_kpis(self) -> None:
        res = self.project.result
        if not res or not res.lessons:
            for lbl in self.kpi_cards.values():
                lbl.setText("—")
            return
        a = res.audit
        self.kpi_cards["score"].setText(f"{a.score:.1f}")
        self.kpi_cards["placed"].setText(f"{res.placed_periods}/{res.total_required_periods}")
        self.kpi_cards["hard"].setText(str(a.hard_violations))
        self.kpi_cards["cls_holes"].setText(str(a.class_holes + a.class_start_late))
        self.kpi_cards["t_gaps"].setText(str(a.teacher_gaps))
        self.kpi_cards["t_orphans"].setText(str(a.teacher_orphans))
        self.kpi_cards["campus"].setText(str(a.teacher_cross_campus_days))

    def _render_master_table(self) -> None:
        res = self.project.result
        if not res or not res.lessons:
            self.tbl_master.setRowCount(0)
            self.tbl_master.setColumnCount(0)
            return
        grid = self.project.school.time_grid
        t_map = self.project.teacher_map()
        cp_flt = str(self.cb_master_campus.currentData() or "")
        sess_flt = str(self.cb_master_session.currentData() or "all")

        classes = [
            c for c in sorted(self.project.classes, key=lambda x: (int(x.grade) if x.grade.isdigit() else 99, x.name))
            if not cp_flt or c.campus_id == cp_flt
        ]
        sessions = ["morning", "afternoon"] if sess_flt == "all" else [sess_flt]
        rows_spec: list[tuple[str, str, int]] = []
        for s in sessions:
            for d in grid.days:
                for p in grid.active_session_periods(d, s):
                    rows_spec.append((s, d, p))

        by_cls_slot = {(ls.class_id, ls.day, ls.session, ls.period): ls for ls in res.lessons}
        self.tbl_master.setRowCount(len(rows_spec))
        self.tbl_master.setColumnCount(3 + len(classes))
        headers = ["Buổi", "Thứ", "Tiết"] + [
            f"{c.name} ({t_map[c.homeroom_teacher_id].display_short()})" if c.homeroom_teacher_id in t_map else c.name
            for c in classes
        ]
        self.tbl_master.setHorizontalHeaderLabels(headers)
        self.tbl_master.setColumnWidth(0, 56)
        self.tbl_master.setColumnWidth(1, 52)
        self.tbl_master.setColumnWidth(2, 42)

        bold_font = QFont()
        bold_font.setBold(True)
        for ri, (s, d, p) in enumerate(rows_spec):
            it0 = QTableWidgetItem("Sáng" if s == "morning" else "Chiều")
            it0.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            it0.setBackground(QBrush(QColor("#FEF3C7" if s == "morning" else "#E0F2FE")))
            it0.setForeground(QBrush(QColor("#0F172A")))
            it1 = QTableWidgetItem(d)
            it1.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            it1.setFont(bold_font)
            it2 = QTableWidgetItem(str(p))
            it2.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.tbl_master.setItem(ri, 0, it0)
            self.tbl_master.setItem(ri, 1, it1)
            self.tbl_master.setItem(ri, 2, it2)
            self.tbl_master.setRowHeight(ri, 48)

            for ci, cls in enumerate(classes):
                col = 3 + ci
                if ri == 0:
                    self.tbl_master.setColumnWidth(col, 130)
                ls = by_cls_slot.get((cls.id, d, s, p))
                item = QTableWidgetItem()
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                if ls:
                    t = t_map.get(ls.teacher_id)
                    pin_ico = "🔒 " if (ls.is_pinned and not ls.is_fixed) else ""
                    if ls.is_fixed:
                        gvcn_txt = f"\n({t.display_short()})" if t else ""
                        item.setText(f"{ls.label or ls.subject}{gvcn_txt}")
                        item.setBackground(QBrush(QColor("#E2E8F0")))
                    else:
                        t_name = t.display_short() if t else "Chưa có GV"
                        item.setText(f"{pin_ico}{ls.subject}\n{t_name}")
                        item.setBackground(QBrush(QColor(color_for_subject(ls.subject))))
                    item.setForeground(QBrush(QColor("#0F172A")))
                self.tbl_master.setItem(ri, col, item)

    def _on_class_changed(self) -> None:
        self._selected_uid = ""
        self._render_class_table()

    def _clear_selection(self) -> None:
        self._selected_uid = ""
        self._render_class_table()

    def _render_class_table(self) -> None:
        res = self.project.result
        cid = str(self.cb_class.currentData() or "")
        cls = self.project.class_map().get(cid)
        if not res or not cls:
            self.tbl_class.setRowCount(0)
            return
        grid = self.project.school.time_grid
        t_map = self.project.teacher_map()
        sessions = ["morning", "afternoon"] if cls.study_mode == "both" else [cls.study_mode]
        self._class_view_rows = []
        for s in sessions:
            for p in grid.session_periods(s):
                if any(not grid.is_disabled(d, s, p) for d in grid.days):
                    self._class_view_rows.append((s, p))

        by_slot = {(ls.day, ls.session, ls.period): ls for ls in res.lessons if ls.class_id == cid}
        self.tbl_class.setRowCount(len(self._class_view_rows))
        self.tbl_class.setColumnCount(1 + len(grid.days))
        self.tbl_class.setHorizontalHeaderLabels(["Buổi / Tiết"] + [DAY_LABELS.get(d, d) for d in grid.days])
        self.tbl_class.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)

        for r, (sess, p_num) in enumerate(self._class_view_rows):
            it_l = QTableWidgetItem(f"{SESSION_LABELS[sess]} · T{p_num}")
            it_l.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            it_l.setBackground(QBrush(QColor("#FEF3C7" if sess == "morning" else "#E0F2FE")))
            it_l.setForeground(QBrush(QColor("#0F172A")))
            self.tbl_class.setItem(r, 0, it_l)
            self.tbl_class.setRowHeight(r, 56)

            for di, day in enumerate(grid.days):
                col = 1 + di
                item = QTableWidgetItem()
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                if grid.is_disabled(day, sess, p_num):
                    item.setText("— Nghỉ —")
                    item.setBackground(QBrush(QColor("#E2E8F0")))
                    item.setForeground(QBrush(QColor("#64748B")))
                    self.tbl_class.setItem(r, col, item)
                    continue
                if slot_key(day, sess, p_num) in self.project.class_blocked_set(cls):
                    item.setText("⛔ Nghỉ/Khóa")
                    item.setToolTip(cls.blocked_note or "Ô khóa cứng theo Khối/Lớp (không đưa vào lịch chính)")
                    item.setBackground(QBrush(QColor("#F1F5F9")))
                    item.setForeground(QBrush(QColor("#64748B")))
                    self.tbl_class.setItem(r, col, item)
                    continue

                ls = by_slot.get((day, sess, p_num))
                if ls:
                    t = t_map.get(ls.teacher_id)
                    pin_txt = "🔒 " if (ls.is_pinned and not ls.is_fixed) else ""
                    rm_txt = f" [{ls.room}]" if (not ls.is_fixed and ls.room and ls.room != cls.home_room) else ""
                    if ls.is_fixed:
                        gvcn_txt = f"\nGVCN: {t.display_short()}" if t else ""
                        item.setText(f"📌 {ls.label or ls.subject}{gvcn_txt}")
                        item.setBackground(QBrush(QColor("#E2E8F0")))
                    else:
                        item.setText(f"{pin_txt}{ls.subject}\nGV: {t.display_short() if t else 'Chưa có'}{rm_txt}")
                        item.setBackground(QBrush(QColor(color_for_subject(ls.subject))))
                    item.setForeground(QBrush(QColor("#0F172A")))
                    item.setData(Qt.ItemDataRole.UserRole, ls.lesson_uid)

                # Nếu đang chọn 1 ô nguồn -> đánh giá và tô màu Xanh / Vàng / Đỏ!
                if self._selected_uid:
                    if ls and ls.lesson_uid == self._selected_uid:
                        item.setBackground(QBrush(QColor("#0F6B5C")))
                        item.setForeground(QBrush(QColor("#FFFFFF")))
                        item.setToolTip("Tiết đang chọn để chuyển/hoán đổi.")
                    else:
                        ev = evaluate_manual_move(self.project, res.lessons, self._selected_uid, day, sess, p_num)
                        if ev.level == "green":
                            item.setBackground(QBrush(QColor("#BBF7D0")))
                            item.setForeground(QBrush(QColor("#14532D")))
                        elif ev.level == "yellow":
                            item.setBackground(QBrush(QColor("#FEF08A")))
                            item.setForeground(QBrush(QColor("#713F12")))
                        else:
                            item.setBackground(QBrush(QColor("#FECDD3")))
                            item.setForeground(QBrush(QColor("#881337")))
                        item.setToolTip("\n".join(ev.reasons))
                self.tbl_class.setItem(r, col, item)

    def _on_class_cell_clicked(self, row: int, col: int) -> None:
        if col <= 0 or row < 0 or row >= len(self._class_view_rows) or not self.project.result:
            return
        sess, p_num = self._class_view_rows[row]
        day = self.project.school.time_grid.days[col - 1]
        item = self.tbl_class.item(row, col)
        uid = item.data(Qt.ItemDataRole.UserRole) if item else None

        if not self._selected_uid:
            if not uid:
                return
            ls = next((x for x in self.project.result.lessons if x.lesson_uid == uid), None)
            if not ls or ls.is_fixed:
                return
            self._selected_uid = uid
            self._render_class_table()
            self._render_live_teacher_strip()
            return

        if uid == self._selected_uid:
            self._selected_uid = ""
            self._render_class_table()
            self._render_live_teacher_strip()
            return

        # Thực hiện chuyển/hoán đổi
        snapshot = deepcopy(self.project.result.lessons)
        ok, reasons = apply_manual_move(self.project, self.project.result.lessons, self._selected_uid, day, sess, p_num)
        if not ok:
            QMessageBox.warning(self, "Không thể chuyển/đổi vào ô này", "\n".join(reasons))
            return
        self._undo_stack.append(snapshot)
        self._redo_stack.clear()
        self._update_undo_buttons()
        self._selected_uid = ""
        self.project.result.audit = audit_schedule(self.project, self.project.result.lessons)
        self._render_all()
        self.project_changed.emit()

    def _on_class_drag_drop(self, sr: int, sc: int, dr: int, dc: int) -> None:
        if not self.project.result:
            return
        if sr < 0 or sr >= len(self._class_view_rows) or dr < 0 or dr >= len(self._class_view_rows):
            return
        src_item = self.tbl_class.item(sr, sc)
        uid = src_item.data(Qt.ItemDataRole.UserRole) if src_item else None
        if not uid:
            return
        sess, p_num = self._class_view_rows[dr]
        day = self.project.school.time_grid.days[dc - 1]
        snapshot = deepcopy(self.project.result.lessons)
        ok, reasons = apply_manual_move(self.project, self.project.result.lessons, uid, day, sess, p_num)
        if not ok:
            QMessageBox.warning(self, "Không thể kéo thả vào ô này", "\n".join(reasons))
            return
        self._undo_stack.append(snapshot)
        self._redo_stack.clear()
        self._update_undo_buttons()
        self._selected_uid = ""
        self.project.result.audit = audit_schedule(self.project, self.project.result.lessons)
        self._render_all()
        self.project_changed.emit()

    def _render_live_teacher_strip(self) -> None:
        """Hiển thị lịch toàn tuần của GV đang chọn ngay bên dưới bảng Lớp (Split-View)."""
        res = self.project.result
        if not res or not self._selected_uid:
            self.lbl_live_teacher.setText("Chọn 1 tiết ở bảng Lớp phía trên để xem ngay lịch toàn tuần của giáo viên dạy tiết đó.")
            self.tbl_live_teacher.setRowCount(0)
            return
        ls = next((x for x in res.lessons if x.lesson_uid == self._selected_uid), None)
        if not ls or not ls.teacher_id:
            self.tbl_live_teacher.setRowCount(0)
            return
        teacher = self.project.teacher_map().get(ls.teacher_id)
        if not teacher:
            return
        grid = self.project.school.time_grid
        cls_map = self.project.class_map()
        t_ls = [x for x in res.lessons if x.teacher_id == teacher.id]
        by_slot = {(x.day, x.session, x.period): x for x in t_ls}
        unavail = self.project.teacher_unavailable_set(teacher)
        sp_rows = [(s, p) for s in ("morning", "afternoon") for p in grid.session_periods(s) if any(not grid.is_disabled(d, s, p) for d in grid.days)]

        self.lbl_live_teacher.setText(f"👁 Lịch tuần của GV {teacher.name} (đang chọn tiết {ls.subject} · {ls.day} {'Sáng' if ls.session=='morning' else 'Chiều'} T{ls.period}) — Tổng {sum(1 for x in t_ls if not x.is_fixed)} tiết")
        self.tbl_live_teacher.setRowCount(len(sp_rows))
        self.tbl_live_teacher.setColumnCount(1 + len(grid.days))
        self.tbl_live_teacher.setHorizontalHeaderLabels(["Buổi/Tiết"] + [DAY_LABELS.get(d, d) for d in grid.days])
        self.tbl_live_teacher.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        for r, (sess, p_num) in enumerate(sp_rows):
            it0 = QTableWidgetItem(f"{'S' if sess=='morning' else 'C'}{p_num}")
            it0.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.tbl_live_teacher.setItem(r, 0, it0)
            self.tbl_live_teacher.setRowHeight(r, 26)
            for di, day in enumerate(grid.days):
                it = QTableWidgetItem()
                it.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                cur = by_slot.get((day, sess, p_num))
                if cur:
                    c = cls_map.get(cur.class_id)
                    it.setText(f"{c.name if c else ''} · {cur.label or cur.subject}")
                    if cur.lesson_uid == self._selected_uid:
                        it.setBackground(QBrush(QColor("#0F6B5C")))
                        it.setForeground(QBrush(QColor("#FFFFFF")))
                    else:
                        it.setBackground(QBrush(QColor(color_for_subject(cur.subject))))
                        it.setForeground(QBrush(QColor("#0F172A")))
                elif f"{day}|{sess}|{p_num}" in unavail:
                    it.setText("Bận")
                    it.setBackground(QBrush(QColor("#FEE2E2")))
                    it.setForeground(QBrush(QColor("#991B1B")))
                self.tbl_live_teacher.setItem(r, 1 + di, it)

    def _render_scorecard_table(self) -> None:
        res = self.project.result
        if not res or not res.lessons:
            self.tbl_scorecard.setRowCount(0)
            return
        rows = build_teacher_scorecard(self.project, res.lessons)
        self._scorecard_tids = [r["teacher_id"] for r in rows]
        self.tbl_scorecard.setRowCount(len(rows))
        for ri, row in enumerate(rows):
            vals = [
                row["name"], row["subjects"], str(row["total_periods"]),
                str(row["days_count"]), str(row["sessions_count"]),
                str(row["gaps"]), str(row["orphans"]),
                str(row["cross_lunch"]), str(row["cross_campus"]), row["leave_status"],
            ]
            for ci, v in enumerate(vals):
                it = QTableWidgetItem(v)
                if ci >= 2 and ci < 9:
                    it.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                if ci == 5 and row["gaps"] > 0:
                    it.setBackground(QBrush(QColor("#FEF3C7")))
                if ci == 6 and row["orphans"] > 0:
                    it.setBackground(QBrush(QColor("#FEE2E2")))
                if ci == 9:
                    if "✅" in v:
                        it.setBackground(QBrush(QColor("#DCFCE7")))
                        it.setForeground(QBrush(QColor("#166534")))
                    elif "⚠️" in v:
                        it.setBackground(QBrush(QColor("#FEE2E2")))
                        it.setForeground(QBrush(QColor("#991B1B")))
                self.tbl_scorecard.setItem(ri, ci, it)

    def _on_scorecard_jump(self, row: int, _col: int) -> None:
        if 0 <= row < len(getattr(self, "_scorecard_tids", [])):
            self._jump_to_teacher(self._scorecard_tids[row])

    def _polish_current_schedule(self) -> None:
        if not self.project.result or not self.project.result.lessons:
            return
        snapshot = deepcopy(self.project.result.lessons)
        self.project.result = optimize_single_teacher(self.project, self.project.result, "")
        self._undo_stack.append(snapshot)
        self._redo_stack.clear()
        self._update_undo_buttons()
        self._render_all()
        self.project_changed.emit()

    def _on_class_context_menu(self, pos) -> None:
        idx = self.tbl_class.indexAt(pos)
        if not idx.isValid() or idx.column() <= 0 or not self.project.result:
            return
        item = self.tbl_class.item(idx.row(), idx.column())
        uid = item.data(Qt.ItemDataRole.UserRole) if item else None
        if not uid:
            return
        ls = next((x for x in self.project.result.lessons if x.lesson_uid == uid), None)
        if not ls or ls.is_fixed:
            return

        menu = QMenu(self)
        act_pin = QAction("🔓 Bỏ ghim tiết này" if ls.is_pinned else "🔒 Ghim khóa tiết này (giữ nguyên khi xếp lại)", self)
        act_pin.triggered.connect(lambda: self._toggle_pin_lesson(ls))
        menu.addAction(act_pin)

        if ls.teacher_id:
            t_obj = self.project.teacher_map().get(ls.teacher_id)
            act_gv = QAction("👁 Xem lịch Giáo viên của tiết này", self)
            act_gv.triggered.connect(lambda: self._jump_to_teacher(ls.teacher_id))
            menu.addAction(act_gv)
            if t_obj:
                sk_gv = slot_key(ls.day, ls.session, ls.period)
                act_lock_gv = QAction(f"⛔ Khóa cứng ô này cho GV {t_obj.name} (bận/nghỉ)", self)
                act_lock_gv.triggered.connect(lambda: self._toggle_teacher_unavail_keys(t_obj, [sk_gv], force_lock=True))
                menu.addAction(act_lock_gv)
        menu.exec(self.tbl_class.viewport().mapToGlobal(pos))

    def _toggle_pin_lesson(self, ls: ScheduledLesson) -> None:
        if ls.is_pinned:
            ls.is_pinned = False
            self.project.pinned_lessons = [
                p for p in self.project.pinned_lessons
                if not (p.assignment_id == ls.assignment_id and p.day == ls.day and p.session == ls.session and p.period == ls.period)
            ]
        else:
            ls.is_pinned = True
            self.project.pinned_lessons.append(
                PinnedLesson(
                    id=new_id("pin"),
                    assignment_id=ls.assignment_id,
                    day=ls.day,
                    session=ls.session,
                    period=ls.period,
                    room=ls.room,
                    is_double_start=(ls.block_size == 2 and ls.block_offset == 0),
                )
            )
        self._render_all()
        self.project_changed.emit()

    def _clear_all_pins(self) -> None:
        self.project.pinned_lessons = []
        if self.project.result:
            for ls in self.project.result.lessons:
                if not ls.is_fixed:
                    ls.is_pinned = False
        self._render_all()
        self.project_changed.emit()

    def _render_teacher_table(self) -> None:
        res = self.project.result
        tid = str(self.cb_teacher.currentData() or "")
        teacher = self.project.teacher_map().get(tid)
        if not teacher:
            self.tbl_teacher.setRowCount(0)
            self.lbl_teacher_info.setText("")
            return
        grid = self.project.school.time_grid
        cls_map = self.project.class_map()
        sp_rows = [(s, p) for s in ("morning", "afternoon") for p in grid.session_periods(s) if any(not grid.is_disabled(d, s, p) for d in grid.days)]
        t_lessons = [ls for ls in (res.lessons if res else []) if ls.teacher_id == tid]
        by_slot: dict[tuple[str, str, int], list[ScheduledLesson]] = {}
        for ls in t_lessons:
            by_slot.setdefault((ls.day, ls.session, ls.period), []).append(ls)

        reg = sum(1 for x in t_lessons if not x.is_fixed)
        days_cnt = len({x.day for x in t_lessons})
        sess_cnt = len({(x.day, x.session) for x in t_lessons})
        unavail = self.project.teacher_unavailable_set(teacher)
        pin_cnt = sum(1 for x in t_lessons if x.is_pinned and not x.is_fixed)
        extra_info = []
        if teacher.leave_priority == 1:
            extra_info.append("⭐ Ưu tiên nghỉ 1 ngày")
        elif teacher.leave_priority == 2 and teacher.preferred_off_days:
            extra_info.append(f"🎯 Ưu tiên nghỉ {', '.join(teacher.preferred_off_days)}")
        elif teacher.leave_priority == 3 and teacher.preferred_off_days:
            extra_info.append(f"🔒 Khóa cứng {', '.join(teacher.preferred_off_days)}")
        if pin_cnt:
            extra_info.append(f"📌 {pin_cnt} tiết ghim")
        if teacher.unavailable_slots:
            extra_info.append(f"⛔ {len(teacher.unavailable_slots)} ô khóa bận")
        self.lbl_teacher_info.setText(
            f"Tổng dạy: {reg} tiết/tuần · {days_cnt} ngày · {sess_cnt} buổi"
            + (f" · {' · '.join(extra_info)}" if extra_info else "")
        )

        self.tbl_teacher.setRowCount(len(sp_rows))
        self.tbl_teacher.setColumnCount(1 + len(grid.days))
        self.tbl_teacher.setHorizontalHeaderLabels(["Buổi / Tiết"] + [DAY_LABELS.get(d, d) for d in grid.days])
        self.tbl_teacher.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)

        for r, (sess, p_num) in enumerate(sp_rows):
            it_l = QTableWidgetItem(f"{SESSION_LABELS[sess]} · T{p_num}")
            it_l.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            it_l.setBackground(QBrush(QColor("#FEF3C7" if sess == "morning" else "#E0F2FE")))
            it_l.setForeground(QBrush(QColor("#0F172A")))
            self.tbl_teacher.setItem(r, 0, it_l)
            self.tbl_teacher.setRowHeight(r, 48)
            for di, day in enumerate(grid.days):
                item = QTableWidgetItem()
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                sk = slot_key(day, sess, p_num)
                items = by_slot.get((day, sess, p_num), [])
                uid = ""
                if items:
                    ls = items[0]
                    uid = ls.lesson_uid
                    c = cls_map.get(ls.class_id)
                    pin_ico = "📌 " if (ls.is_pinned and not ls.is_fixed) else ""
                    cell_txt = f"{ls.label or ls.subject}" if ls.is_fixed else f"{pin_ico}{ls.subject} - {c.name if c else ''}"
                    item.setText(cell_txt)
                    bg = "#E2E8F0" if ls.is_fixed else ("#FEF3C7" if ls.is_pinned else color_for_subject(ls.subject))
                    item.setBackground(QBrush(QColor(bg)))
                    item.setForeground(QBrush(QColor("#0F172A")))
                    item.setToolTip("Đã ghim cứng (nháy đúp hoặc chuột phải để bỏ ghim)" if ls.is_pinned else "Nháy đúp hoặc chuột phải để ghim cứng tiết này")
                elif sk in unavail:
                    item.setText("⛔ Bận cứng")
                    item.setBackground(QBrush(QColor("#FEE2E2")))
                    item.setForeground(QBrush(QColor("#991B1B")))
                    item.setToolTip("Ô đã khóa cứng GV bận/nghỉ (nháy đúp hoặc chuột phải để mở khóa)")
                else:
                    item.setToolTip("Ô trống — nháy đúp hoặc chuột phải để khóa cứng ô bận của GV")
                item.setData(Qt.ItemDataRole.UserRole, {"day": day, "session": sess, "period": p_num, "uid": uid})
                self.tbl_teacher.setItem(r, 1 + di, item)

    def _current_teacher_and_cell(self) -> tuple[object | None, dict | None]:
        tid = str(self.cb_teacher.currentData() or "")
        teacher = self.project.teacher_map().get(tid)
        row, col = self.tbl_teacher.currentRow(), self.tbl_teacher.currentColumn()
        if not teacher or row < 0 or col <= 0:
            return teacher, None
        item = self.tbl_teacher.item(row, col)
        meta = item.data(Qt.ItemDataRole.UserRole) if item else None
        return teacher, meta if isinstance(meta, dict) else None

    def _toggle_teacher_unavail_keys(self, teacher, keys: list[str], force_lock: bool | None = None) -> None:
        un = set(teacher.unavailable_slots)
        if force_lock is None:
            all_locked = all(k in un for k in keys)
            force_lock = not all_locked
        if force_lock:
            un.update(keys)
        else:
            un.difference_update(keys)
        teacher.unavailable_slots = sorted(un)
        self._render_teacher_table()
        self.project_changed.emit()

    def _teacher_toggle_pin_selected(self) -> None:
        teacher, meta = self._current_teacher_and_cell()
        if not teacher or not meta or not meta.get("uid") or not self.project.result:
            QMessageBox.information(self, "Chọn tiết dạy", "Vui lòng chọn một ô đang có tiết dạy của giáo viên để Ghim / Bỏ ghim.")
            return
        ls = next((x for x in self.project.result.lessons if x.lesson_uid == meta["uid"]), None)
        if not ls or ls.is_fixed:
            QMessageBox.information(self, "Không thể ghim", "Tiết cố định (Chào cờ/SHL) đã được khóa sẵn theo khung trường.")
            return
        self._toggle_pin_lesson(ls)

    def _teacher_toggle_unavail_selected(self) -> None:
        teacher, meta = self._current_teacher_and_cell()
        if not teacher or not meta:
            QMessageBox.information(self, "Chọn ô trên lưới", "Vui lòng chọn một ô (Thứ / Tiết) trên lưới TKB giáo viên để Khóa / Mở ô bận.")
            return
        sk = slot_key(meta["day"], meta["session"], int(meta["period"]))
        self._toggle_teacher_unavail_keys(teacher, [sk])

    def _teacher_clear_all_unavail(self) -> None:
        tid = str(self.cb_teacher.currentData() or "")
        teacher = self.project.teacher_map().get(tid)
        if not teacher:
            return
        teacher.unavailable_slots = []
        self._render_teacher_table()
        self.project_changed.emit()

    def _on_teacher_cell_double_clicked(self, row: int, col: int) -> None:
        if col <= 0:
            return
        tid = str(self.cb_teacher.currentData() or "")
        teacher = self.project.teacher_map().get(tid)
        item = self.tbl_teacher.item(row, col)
        meta = item.data(Qt.ItemDataRole.UserRole) if item else None
        if not teacher or not isinstance(meta, dict):
            return
        uid = meta.get("uid") or ""
        if uid and self.project.result:
            ls = next((x for x in self.project.result.lessons if x.lesson_uid == uid), None)
            if ls and not ls.is_fixed:
                self._toggle_pin_lesson(ls)
                return
        sk = slot_key(meta["day"], meta["session"], int(meta["period"]))
        self._toggle_teacher_unavail_keys(teacher, [sk])

    def _on_teacher_context_menu(self, pos) -> None:
        idx = self.tbl_teacher.indexAt(pos)
        if not idx.isValid() or idx.column() <= 0:
            return
        tid = str(self.cb_teacher.currentData() or "")
        teacher = self.project.teacher_map().get(tid)
        item = self.tbl_teacher.item(idx.row(), idx.column())
        meta = item.data(Qt.ItemDataRole.UserRole) if item else None
        if not teacher or not isinstance(meta, dict):
            return
        day = meta["day"]
        sess = meta["session"]
        period = int(meta["period"])
        sk = slot_key(day, sess, period)
        uid = meta.get("uid") or ""
        grid = self.project.school.time_grid
        un = set(teacher.unavailable_slots)

        menu = QMenu(self)
        if uid and self.project.result:
            ls = next((x for x in self.project.result.lessons if x.lesson_uid == uid), None)
            if ls and not ls.is_fixed:
                act_pin = QAction("🔓 Bỏ ghim tiết này" if ls.is_pinned else "📌 Ghim khóa cứng tiết này", self)
                act_pin.triggered.connect(lambda: self._toggle_pin_lesson(ls))
                menu.addAction(act_pin)
            if ls:
                act_cls = QAction("👁 Xem lịch Lớp của tiết này", self)
                act_cls.triggered.connect(lambda: self._jump_to_class(ls.class_id))
                menu.addAction(act_cls)
            menu.addSeparator()

        act_slot = QAction("✅ Mở khóa ô này" if sk in un else "⛔ Khóa cứng ô này (GV bận/nghỉ)", self)
        act_slot.triggered.connect(lambda: self._toggle_teacher_unavail_keys(teacher, [sk]))
        menu.addAction(act_slot)

        sess_keys = [slot_key(day, sess, p) for p in grid.active_session_periods(day, sess)]
        sess_locked = bool(sess_keys) and all(k in un for k in sess_keys)
        s_vn = "Sáng" if sess == "morning" else "Chiều"
        act_sess = QAction(f"🔓 Mở cả buổi {s_vn} {DAY_LABELS.get(day, day)}" if sess_locked else f"🔒 Khóa cứng cả buổi {s_vn} {DAY_LABELS.get(day, day)}", self)
        act_sess.triggered.connect(lambda: self._toggle_teacher_unavail_keys(teacher, sess_keys, force_lock=not sess_locked))
        menu.addAction(act_sess)

        day_keys = [slot_key(day, s, p) for s in ("morning", "afternoon") for p in grid.active_session_periods(day, s)]
        day_locked = bool(day_keys) and all(k in un for k in day_keys)
        act_day = QAction(f"🔓 Mở cả ngày {DAY_LABELS.get(day, day)}" if day_locked else f"🔒 Khóa cứng cả ngày {DAY_LABELS.get(day, day)} (GV nghỉ)", self)
        act_day.triggered.connect(lambda: self._toggle_teacher_unavail_keys(teacher, day_keys, force_lock=not day_locked))
        menu.addAction(act_day)

        menu.addSeparator()
        act_lv1 = QAction("⭐ Đặt GV này: Ưu tiên nghỉ 1 ngày bất kỳ", self)
        act_lv1.triggered.connect(lambda: self._set_teacher_leave_quick(teacher, 1, []))
        menu.addAction(act_lv1)

        act_lv2 = QAction(f"🎯 Đặt GV này: Ưu tiên nghỉ {DAY_LABELS.get(day, day)}", self)
        act_lv2.triggered.connect(lambda: self._set_teacher_leave_quick(teacher, 2, [day]))
        menu.addAction(act_lv2)

        if teacher.leave_priority > 0:
            act_lv0 = QAction("🟢 Bỏ chế độ ưu tiên nghỉ của GV này", self)
            act_lv0.triggered.connect(lambda: self._set_teacher_leave_quick(teacher, 0, []))
            menu.addAction(act_lv0)

        menu.exec(self.tbl_teacher.viewport().mapToGlobal(pos))

    def _set_teacher_leave_quick(self, teacher, mode: int, days: list[str]) -> None:
        teacher.leave_priority = mode
        teacher.preferred_off_days = list(days) if mode in (2, 3) else []
        self._render_teacher_table()
        self.project_changed.emit()

    def _render_room_table(self) -> None:
        res = self.project.result
        rname = str(self.cb_room.currentData() or "")
        if not res or not rname:
            self.tbl_room.setRowCount(0)
            return
        grid = self.project.school.time_grid
        cls_map = self.project.class_map()
        t_map = self.project.teacher_map()
        sp_rows = [(s, p) for s in ("morning", "afternoon") for p in grid.session_periods(s) if any(not grid.is_disabled(d, s, p) for d in grid.days)]
        by_slot: dict[tuple[str, str, int], list[ScheduledLesson]] = {}
        for ls in res.lessons:
            if ls.room == rname and not ls.is_fixed:
                by_slot.setdefault((ls.day, ls.session, ls.period), []).append(ls)

        self.tbl_room.setRowCount(len(sp_rows))
        self.tbl_room.setColumnCount(1 + len(grid.days))
        self.tbl_room.setHorizontalHeaderLabels(["Buổi / Tiết"] + [DAY_LABELS.get(d, d) for d in grid.days])
        self.tbl_room.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        for r, (sess, p_num) in enumerate(sp_rows):
            it_l = QTableWidgetItem(f"{SESSION_LABELS[sess]} · T{p_num}")
            it_l.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            it_l.setBackground(QBrush(QColor("#FEF3C7" if sess == "morning" else "#E0F2FE")))
            it_l.setForeground(QBrush(QColor("#0F172A")))
            self.tbl_room.setItem(r, 0, it_l)
            self.tbl_room.setRowHeight(r, 44)
            for di, day in enumerate(grid.days):
                item = QTableWidgetItem()
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                items = by_slot.get((day, sess, p_num), [])
                if items:
                    lines = [f"Lớp {cls_map[x.class_id].name if x.class_id in cls_map else ''} ({t_map[x.teacher_id].display_short() if x.teacher_id in t_map else ''})" for x in items]
                    item.setText("\n".join(lines))
                    item.setBackground(QBrush(QColor(color_for_subject(items[0].subject))))
                    item.setForeground(QBrush(QColor("#0F172A")))
                self.tbl_room.setItem(r, 1 + di, item)

    def _run_full_audit_now(self) -> None:
        if not self.project.result:
            QMessageBox.information(self, "Chưa có TKB", "Chưa có kết quả Thời khóa biểu để kiểm tra.")
            return
        self.project.result.audit = audit_schedule(self.project, self.project.result.lessons)
        self.project.result.total_required_periods = self.project.total_assigned_periods()
        self.project.result.placed_periods = sum(1 for x in self.project.result.lessons if not x.is_fixed)
        self._render_all()
        a = self.project.result.audit
        QMessageBox.information(
            self,
            "Kết quả Kiểm tra toàn diện",
            f"• Tiết đã xếp: {self.project.result.placed_periods} / {self.project.result.total_required_periods}\n"
            f"• Lỗi cứng: {a.hard_violations}\n"
            f"• Lủng lớp / Trống tiết đầu: {a.class_holes} / {a.class_start_late}\n"
            f"• Lỗ trống GV / Mồ côi GV: {a.teacher_gaps} / {a.teacher_orphans}\n"
            f"• Điểm đẹp tổng thể: {a.score}/100",
        )

    def _render_audit_table(self) -> None:
        res = self.project.result
        if not res:
            self.tbl_audit.setRowCount(0)
            self.tbl_recon.setRowCount(0)
            self.lbl_recon_summary.setText("Chưa có dữ liệu kiểm tra.")
            return

        # 1. Bảng Đối chiếu Phân công vs Đã xếp
        all_recon = build_assignment_reconciliation(self.project, res.lessons)
        total_req = sum(r["required"] for r in all_recon)
        total_pl = sum(r["placed"] for r in all_recon)
        missing_rows = [r for r in all_recon if r["diff"] < 0]
        extra_rows = [r for r in all_recon if r["diff"] > 0]
        missing_p = sum(-r["diff"] for r in missing_rows)
        self.lbl_recon_summary.setText(
            f"Yêu cầu: {total_req}t · Đã xếp: {total_pl}t · Thiếu: {missing_p}t ({len(missing_rows)} dòng) · "
            f"Thừa: {len(extra_rows)} dòng · Lỗi cứng: {res.audit.hard_violations}"
        )

        show_recon = [r for r in all_recon if r["diff"] != 0] if self.chk_only_missing.isChecked() else all_recon
        self._recon_cids = [r["class_id"] for r in show_recon]
        self.tbl_recon.setRowCount(len(show_recon))
        for ri, row in enumerate(show_recon):
            diff_txt = "0" if row["diff"] == 0 else (f"+{row['diff']}" if row["diff"] > 0 else str(row["diff"]))
            vals = [row["class_name"], row["subject"], row["teacher_name"], str(row["required"]), str(row["placed"]), diff_txt, row["status"]]
            for ci, v in enumerate(vals):
                it = QTableWidgetItem(v)
                if ci in (0, 3, 4, 5):
                    it.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                if ci == 6:
                    if row["diff"] == 0:
                        it.setBackground(QBrush(QColor("#DCFCE7")))
                        it.setForeground(QBrush(QColor("#166534")))
                    elif row["diff"] < 0:
                        it.setBackground(QBrush(QColor("#FEE2E2")))
                        it.setForeground(QBrush(QColor("#991B1B")))
                    else:
                        it.setBackground(QBrush(QColor("#FEF3C7")))
                        it.setForeground(QBrush(QColor("#92400E")))
                self.tbl_recon.setItem(ri, ci, it)

        # 2. Bảng Cảnh báo, Lỗi cứng & Tiết chưa xếp
        rows_data: list[tuple[str, str, str, str, str, str]] = []
        cls_map = self.project.class_map()
        t_map = self.project.teacher_map()
        for up in res.unplaced:
            c = cls_map.get(up.class_id)
            t = t_map.get(up.teacher_id)
            msg = f"Chưa xếp được {up.subject} ({up.block_size}t) — Lớp {c.name if c else ''} · GV {t.name if t else ''}: {up.reason}"
            rows_data.append(("error", "Chưa xếp", msg, "", up.class_id, up.teacher_id))
        for it in res.audit.items:
            loc = f"{it.day} {'Sáng' if it.session=='morning' else 'Chiều'} T{it.period}" if it.day else ""
            rows_data.append((it.severity, it.code, it.message, loc, it.class_id, it.teacher_id))

        self._audit_jumps = [(cid, tid) for (_, _, _, _, cid, tid) in rows_data]
        self.tbl_audit.setRowCount(len(rows_data))
        for r, (sev, code, msg, loc, _cid, _tid) in enumerate(rows_data):
            s_lbl = "❌ Lỗi" if sev == "error" else ("⚠️ Cảnh báo" if sev == "warn" else "ℹ️ Ghi chú")
            it0 = QTableWidgetItem(s_lbl)
            if sev == "error":
                it0.setBackground(QBrush(QColor("#FEE2E2")))
                it0.setForeground(QBrush(QColor("#991B1B")))
            elif sev == "warn":
                it0.setBackground(QBrush(QColor("#FEF3C7")))
                it0.setForeground(QBrush(QColor("#92400E")))
            self.tbl_audit.setItem(r, 0, it0)
            self.tbl_audit.setItem(r, 1, QTableWidgetItem(code))
            self.tbl_audit.setItem(r, 2, QTableWidgetItem(msg))
            self.tbl_audit.setItem(r, 3, QTableWidgetItem(loc))

    def _on_recon_jump(self, row: int, _col: int) -> None:
        if 0 <= row < len(getattr(self, "_recon_cids", [])):
            cid = self._recon_cids[row]
            idx = self.cb_class.findData(cid)
            if idx >= 0:
                self.cb_class.setCurrentIndex(idx)
                self.views.setCurrentIndex(1)

    def _on_audit_jump(self, row: int, _col: int) -> None:
        if 0 <= row < len(getattr(self, "_audit_jumps", [])):
            cid, tid = self._audit_jumps[row]
            if cid:
                idx = self.cb_class.findData(cid)
                if idx >= 0:
                    self.cb_class.setCurrentIndex(idx)
                    self.views.setCurrentIndex(1)
                    return
            if tid:
                self._jump_to_teacher(tid)

    def _filter_teacher_combo(self, text: str) -> None:
        q = strip_vn(text)
        prev_t = self.cb_teacher.currentData()
        self.cb_teacher.blockSignals(True)
        self.cb_teacher.clear()
        for tid, lbl, sk in getattr(self, "_all_teacher_choices", []):
            if not q or q in sk:
                self.cb_teacher.addItem(lbl, tid)
        idx = self.cb_teacher.findData(prev_t)
        if idx >= 0:
            self.cb_teacher.setCurrentIndex(idx)
        elif self.cb_teacher.count() > 0:
            self.cb_teacher.setCurrentIndex(0)
        self.cb_teacher.blockSignals(False)
        self._render_teacher_table()

    def _jump_to_teacher(self, tid: str) -> None:
        idx = self.cb_teacher.findData(tid)
        if idx < 0 and hasattr(self, "ed_find_teacher") and self.ed_find_teacher.text():
            self.ed_find_teacher.clear()
            idx = self.cb_teacher.findData(tid)
        if idx >= 0:
            self.cb_teacher.setCurrentIndex(idx)
            self.views.setCurrentIndex(2)

    def _jump_to_class(self, cid: str) -> None:
        idx = self.cb_class.findData(cid)
        if idx >= 0:
            self.cb_class.setCurrentIndex(idx)
            self.views.setCurrentIndex(1)

    # ---- Undo / Redo ----
    def undo(self) -> None:
        if not self._undo_stack or not self.project.result:
            return
        self._redo_stack.append(deepcopy(self.project.result.lessons))
        self.project.result.lessons = self._undo_stack.pop()
        self.project.result.audit = audit_schedule(self.project, self.project.result.lessons)
        self._selected_uid = ""
        self._update_undo_buttons()
        self._render_all()
        self.project_changed.emit()

    def redo(self) -> None:
        if not self._redo_stack or not self.project.result:
            return
        self._undo_stack.append(deepcopy(self.project.result.lessons))
        self.project.result.lessons = self._redo_stack.pop()
        self.project.result.audit = audit_schedule(self.project, self.project.result.lessons)
        self._selected_uid = ""
        self._update_undo_buttons()
        self._render_all()
        self.project_changed.emit()

    def _update_undo_buttons(self) -> None:
        self.btn_undo.setEnabled(bool(self._undo_stack))
        self.btn_redo.setEnabled(bool(self._redo_stack))
