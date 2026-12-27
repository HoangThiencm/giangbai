"""Widget lưới Thứ x Tiết click-to-toggle cho Khung giờ trường, Họp tổ & Lịch bận GV."""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QBrush, QColor
from PySide6.QtWidgets import (
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from core.models import DAY_LABELS, SESSION_LABELS, TimeGrid, slot_key


class SlotGridWidget(QWidget):
    """Ma trận Thứ x Tiết trực quan.

    Chế độ `tri_state=False`: 0 = Mở/Học được (Xanh), 1 = Khóa/Bận (Đỏ).
    Chế độ `tri_state=True`:  0 = Rảnh (Xanh), 1 = Bận cứng (Đỏ), 2 = Tránh mềm (Vàng).
    """

    changed = Signal()

    def __init__(self, tri_state: bool = False, title_hint: str = "", parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.tri_state = tri_state
        self._grid: TimeGrid = TimeGrid()
        self._hard_set: set[str] = set()
        self._soft_set: set[str] = set()
        self._school_disabled: set[str] = set()
        self._row_meta: list[tuple[str, int]] = []

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)

        top = QHBoxLayout()
        hint_lbl = QLabel(
            title_hint
            or ("Click từng ô để đổi: Xanh (Rảnh) → Đỏ (Bận cứng) → Vàng (Tránh mềm)" if tri_state else "Click từng ô để Bật / Khóa khung tiết")
        )
        hint_lbl.setProperty("class", "muted")
        top.addWidget(hint_lbl, 1)

        btn_clear = QPushButton("Mở tất cả")
        btn_clear.setFixedHeight(28)
        btn_clear.clicked.connect(self.clear_all)
        top.addWidget(btn_clear)
        layout.addLayout(top)

        self.table = QTableWidget()
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setSelectionMode(QTableWidget.SelectionMode.NoSelection)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.cellClicked.connect(self._on_cell_clicked)
        layout.addWidget(self.table, 1)

    def set_data(
        self,
        time_grid: TimeGrid,
        hard_slots: list[str],
        soft_slots: list[str] | None = None,
        respect_school_disabled: bool = False,
    ) -> None:
        self._grid = time_grid
        self._hard_set = set(hard_slots)
        self._soft_set = set(soft_slots or [])
        self._school_disabled = set(time_grid.disabled_slots) if respect_school_disabled else set()
        self._rebuild()

    def get_slots(self) -> tuple[list[str], list[str]]:
        return sorted(self._hard_set), sorted(self._soft_set)

    def clear_all(self) -> None:
        self._hard_set.clear()
        self._soft_set.clear()
        self._rebuild()
        self.changed.emit()

    def _rebuild(self) -> None:
        self._row_meta = []
        for sess in ("morning", "afternoon"):
            for p in self._grid.session_periods(sess):
                self._row_meta.append((sess, p))

        days = self._grid.days
        self.table.blockSignals(True)
        self.table.setRowCount(len(self._row_meta))
        self.table.setColumnCount(1 + len(days))
        self.table.setHorizontalHeaderLabels(["Buổi / Tiết"] + [DAY_LABELS.get(d, d) for d in days])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)

        for r, (sess, p) in enumerate(self._row_meta):
            lbl_item = QTableWidgetItem(f"{SESSION_LABELS[sess]} · T{p}")
            lbl_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            bg_lbl = QColor("#FEF3C7") if sess == "morning" else QColor("#E0F2FE")
            lbl_item.setBackground(QBrush(bg_lbl))
            lbl_item.setForeground(QBrush(QColor("#0F172A")))
            self.table.setItem(r, 0, lbl_item)
            self.table.setRowHeight(r, 30)

            for c_idx, day in enumerate(days):
                sk = slot_key(day, sess, p)
                item = QTableWidgetItem()
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self._style_cell_item(item, sk)
                self.table.setItem(r, 1 + c_idx, item)
        self.table.blockSignals(False)

    def _style_cell_item(self, item: QTableWidgetItem, sk: str) -> None:
        if sk in self._school_disabled:
            item.setText("Nghỉ trường")
            item.setBackground(QBrush(QColor("#E2E8F0")))
            item.setForeground(QBrush(QColor("#64748B")))
        elif sk in self._hard_set:
            item.setText("Bận / Khóa")
            item.setBackground(QBrush(QColor("#FEE2E2")))
            item.setForeground(QBrush(QColor("#991B1B")))
        elif self.tri_state and sk in self._soft_set:
            item.setText("Tránh nhẹ")
            item.setBackground(QBrush(QColor("#FEF3C7")))
            item.setForeground(QBrush(QColor("#92400E")))
        else:
            item.setText("✓ Mở")
            item.setBackground(QBrush(QColor("#DCFCE7")))
            item.setForeground(QBrush(QColor("#166534")))

    def _on_cell_clicked(self, row: int, col: int) -> None:
        if row < 0 or row >= len(self._row_meta):
            return
        sess, p = self._row_meta[row]
        if col == 0:
            # Click cột Tiết -> bật/tắt cả hàng đó trên mọi thứ
            row_keys = [slot_key(d, sess, p) for d in self._grid.days if slot_key(d, sess, p) not in self._school_disabled]
            all_hard = all(k in self._hard_set for k in row_keys)
            for k in row_keys:
                self._soft_set.discard(k)
                if all_hard:
                    self._hard_set.discard(k)
                else:
                    self._hard_set.add(k)
            self._rebuild()
            self.changed.emit()
            return

        day = self._grid.days[col - 1]
        sk = slot_key(day, sess, p)
        if sk in self._school_disabled:
            return
        if not self.tri_state:
            if sk in self._hard_set:
                self._hard_set.discard(sk)
            else:
                self._hard_set.add(sk)
        else:
            if sk not in self._hard_set and sk not in self._soft_set:
                self._hard_set.add(sk)
            elif sk in self._hard_set:
                self._hard_set.discard(sk)
                self._soft_set.add(sk)
            else:
                self._soft_set.discard(sk)

        item = self.table.item(row, col)
        if item:
            self._style_cell_item(item, sk)
        self.changed.emit()
