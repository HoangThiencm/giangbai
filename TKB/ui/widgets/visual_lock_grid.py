"""Widget tìm kiếm Giáo viên nhanh không dấu & Bảng Lưới Khóa Tiết Trực Quan (Click để khóa/mở)."""

from __future__ import annotations

import unicodedata

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QBrush, QColor
from PySide6.QtWidgets import (
    QComboBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from core.models import DAY_LABELS, SESSION_LABELS, TimeGrid, slot_key


def strip_vn(text: str) -> str:
    """Bỏ dấu tiếng Việt và chuyển chữ thường để tìm kiếm nhanh không dấu."""
    s = (text or "").replace("đ", "d").replace("Đ", "D")
    nf = unicodedata.normalize("NFD", s)
    return "".join(ch for ch in nf if unicodedata.category(ch) != "Mn").lower().strip()


class TeacherSearchPicker(QWidget):
    """Thanh tìm kiếm GV không dấu + Combo chọn GV đồng bộ tức thì."""

    teacher_changed = Signal(str)  # teacher_id

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._all_items: list[tuple[str, str, str]] = []  # (tid, display_label, search_key)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(6)

        self.ed_search = QLineEdit()
        self.ed_search.setPlaceholderText("🔍 Tìm nhanh GV (gõ tên, không cần dấu)...")
        self.ed_search.setClearButtonEnabled(True)
        self.ed_search.setMinimumWidth(190)
        self.ed_search.textChanged.connect(self._on_filter)
        lay.addWidget(self.ed_search, 1)

        self.combo = QComboBox()
        self.combo.setMinimumWidth(210)
        self.combo.currentIndexChanged.connect(self._emit_current)
        lay.addWidget(self.combo, 1)

    def set_teachers(self, items: list[tuple[str, str]], keep_tid: str = "") -> None:
        """items: list of (teacher_id, display_label)."""
        prev = keep_tid or self.current_teacher_id()
        self._all_items = [(tid, lbl, strip_vn(lbl)) for tid, lbl in items]
        self._apply_filter(self.ed_search.text(), preferred_tid=prev)

    def current_teacher_id(self) -> str:
        return str(self.combo.currentData() or "")

    def select_teacher(self, tid: str) -> None:
        # Nếu bộ lọc đang ẩn GV này thì xóa lọc để chọn được ngay
        idx = self.combo.findData(tid)
        if idx < 0 and self.ed_search.text():
            self.ed_search.blockSignals(True)
            self.ed_search.clear()
            self.ed_search.blockSignals(False)
            self._apply_filter("", preferred_tid=tid)
            return
        if idx >= 0:
            self.combo.setCurrentIndex(idx)

    def _on_filter(self, text: str) -> None:
        self._apply_filter(text, preferred_tid=self.current_teacher_id())

    def _apply_filter(self, query: str, preferred_tid: str = "") -> None:
        q = strip_vn(query)
        filtered = [x for x in self._all_items if (not q or q in x[2])]
        self.combo.blockSignals(True)
        self.combo.clear()
        for tid, lbl, _ in filtered:
            self.combo.addItem(lbl, tid)
        idx = self.combo.findData(preferred_tid)
        if idx >= 0:
            self.combo.setCurrentIndex(idx)
        elif self.combo.count() > 0:
            self.combo.setCurrentIndex(0)
        self.combo.blockSignals(False)
        self._emit_current()

    def _emit_current(self) -> None:
        self.teacher_changed.emit(self.current_teacher_id())


class VisualLockGrid(QWidget):
    """Bảng Lưới Khóa Tiết Trực Quan (Click ô = Khóa/Mở · Click cột = Khóa/Mở cả thứ · Click hàng = cả hàng)."""

    slots_changed = Signal(set)

    def __init__(self, lock_label: str = "⛔ Khóa", open_label: str = "✓ Mở", parent=None) -> None:
        super().__init__(parent)
        self._lock_label = lock_label
        self._open_label = open_label
        self._grid: TimeGrid = TimeGrid()
        self._locked: set[str] = set()
        self._lesson_hints: dict[str, str] = {}
        self._rows_spec: list[tuple[str, int]] = []
        self._allow_toggle_disabled: bool = False
        self._build_ui()

    def _build_ui(self) -> None:
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(6)

        tb = QHBoxLayout()
        tb.setSpacing(6)
        hint = QLabel("💡 Click ô để Khóa/Mở · Click tên Thứ để khóa cả ngày · Click Buổi/Tiết để khóa cả hàng")
        hint.setProperty("class", "muted")
        tb.addWidget(hint, 1)

        b_m = QPushButton("🔒 Khóa Sáng")
        b_m.clicked.connect(lambda: self._toggle_session("morning"))
        b_a = QPushButton("🔒 Khóa Chiều")
        b_a.clicked.connect(lambda: self._toggle_session("afternoon"))
        b_clr = QPushButton("🔓 Mở hết")
        b_clr.clicked.connect(self._clear_all)
        for b in (b_m, b_a, b_clr):
            tb.addWidget(b)
        lay.addLayout(tb)

        self.tbl = QTableWidget(0, 1)
        self.tbl.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.tbl.setSelectionMode(QTableWidget.SelectionMode.NoSelection)
        self.tbl.verticalHeader().setVisible(False)
        self.tbl.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tbl.cellClicked.connect(self._on_cell_clicked)
        self.tbl.horizontalHeader().sectionClicked.connect(self._on_col_header_clicked)
        lay.addWidget(self.tbl, 1)

    def set_data(
        self,
        grid: TimeGrid,
        locked_slots: set[str],
        lesson_hints: dict[str, str] | None = None,
        allow_toggle_disabled: bool = False,
    ) -> None:
        self._grid = grid
        self._locked = set(locked_slots)
        self._lesson_hints = dict(lesson_hints or {})
        self._allow_toggle_disabled = allow_toggle_disabled
        if allow_toggle_disabled:
            self._rows_spec = [(s, p) for s in ("morning", "afternoon") for p in grid.session_periods(s)]
        else:
            self._rows_spec = [
                (s, p)
                for s in ("morning", "afternoon")
                for p in grid.session_periods(s)
                if any(not grid.is_disabled(d, s, p) for d in grid.days)
            ]
        self._render()

    def locked_slots(self) -> set[str]:
        return set(self._locked)

    def _render(self) -> None:
        days = self._grid.days
        self.tbl.setRowCount(len(self._rows_spec))
        self.tbl.setColumnCount(1 + len(days))
        self.tbl.setHorizontalHeaderLabels(["Buổi / Tiết"] + [DAY_LABELS.get(d, d) for d in days])
        self.tbl.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)

        for r, (sess, p_num) in enumerate(self._rows_spec):
            it_l = QTableWidgetItem(f"{SESSION_LABELS[sess]} · T{p_num}")
            it_l.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            it_l.setBackground(QBrush(QColor("#FEF3C7" if sess == "morning" else "#E0F2FE")))
            it_l.setForeground(QBrush(QColor("#0F172A")))
            self.tbl.setItem(r, 0, it_l)
            self.tbl.setRowHeight(r, 34)

            for di, day in enumerate(days):
                sk = slot_key(day, sess, p_num)
                it = QTableWidgetItem()
                it.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                if (not self._allow_toggle_disabled) and self._grid.is_disabled(day, sess, p_num):
                    it.setText("⛔ Khóa trường")
                    it.setBackground(QBrush(QColor("#CBD5E1")))
                    it.setForeground(QBrush(QColor("#475569")))
                elif sk in self._locked:
                    it.setText(self._lock_label)
                    it.setBackground(QBrush(QColor("#FEE2E2")))
                    it.setForeground(QBrush(QColor("#991B1B")))
                else:
                    hint_txt = self._lesson_hints.get(sk, "")
                    if hint_txt:
                        it.setText(hint_txt)
                        it.setBackground(QBrush(QColor("#DBEAFE")))
                        it.setForeground(QBrush(QColor("#1E3A8A")))
                    else:
                        it.setText(self._open_label)
                        it.setBackground(QBrush(QColor("#DCFCE7")))
                        it.setForeground(QBrush(QColor("#166534")))
                self.tbl.setItem(r, 1 + di, it)

    def _on_cell_clicked(self, row: int, col: int) -> None:
        if row < 0 or row >= len(self._rows_spec):
            return
        sess, p_num = self._rows_spec[row]
        days = self._grid.days
        if col == 0:
            # Click tiêu đề hàng -> bật/tắt cả hàng ngang
            keys = [
                slot_key(d, sess, p_num)
                for d in days
                if self._allow_toggle_disabled or not self._grid.is_disabled(d, sess, p_num)
            ]
            if all(k in self._locked for k in keys):
                self._locked.difference_update(keys)
            else:
                self._locked.update(keys)
        else:
            day = days[col - 1]
            if (not self._allow_toggle_disabled) and self._grid.is_disabled(day, sess, p_num):
                return
            sk = slot_key(day, sess, p_num)
            if sk in self._locked:
                self._locked.remove(sk)
            else:
                self._locked.add(sk)
        self._render()
        self.slots_changed.emit(set(self._locked))

    def _on_col_header_clicked(self, col: int) -> None:
        if col <= 0 or col > len(self._grid.days):
            return
        day = self._grid.days[col - 1]
        keys = [
            slot_key(day, sess, p_num)
            for sess, p_num in self._rows_spec
            if self._allow_toggle_disabled or not self._grid.is_disabled(day, sess, p_num)
        ]
        if all(k in self._locked for k in keys):
            self._locked.difference_update(keys)
        else:
            self._locked.update(keys)
        self._render()
        self.slots_changed.emit(set(self._locked))

    def _toggle_session(self, target_sess: str) -> None:
        keys = [
            slot_key(d, sess, p_num)
            for d in self._grid.days
            for sess, p_num in self._rows_spec
            if sess == target_sess and (self._allow_toggle_disabled or not self._grid.is_disabled(d, sess, p_num))
        ]
        if all(k in self._locked for k in keys):
            self._locked.difference_update(keys)
        else:
            self._locked.update(keys)
        self._render()
        self.slots_changed.emit(set(self._locked))

    def _clear_all(self) -> None:
        self._locked.clear()
        self._render()
        self.slots_changed.emit(set())
