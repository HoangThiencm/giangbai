"""Hộp thoại Tài khoản, Danh sách Model & Hạn mức sử dụng (Quota) Antigravity CLI (ACLI)."""

from __future__ import annotations

from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QBrush, QColor
from PySide6.QtWidgets import (
    QDialog,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
)

from core.ai_runner import (
    check_agy_status,
    fetch_agy_usage,
    find_agy,
    logout_agy,
    open_agy_install,
    open_agy_login,
    switch_agy_account,
)

# Giữ tham chiếu tạm cho QThread tách khỏi dialog khi đóng đột ngột (tránh lỗi QThread destroyed)
_DETACHED_THREADS: list[QThread] = []


class _AcliInfoWorker(QThread):
    loaded = Signal(bool, bool, str, list, bool, list, str)

    def run(self) -> None:
        installed, logged_in, email_or_detail, models = check_agy_status(timeout=30.0)
        if installed and logged_in:
            u_ok, u_rows, u_err = fetch_agy_usage(timeout=20.0)
        else:
            u_ok, u_rows, u_err = False, [], ""
        self.loaded.emit(installed, logged_in, email_or_detail, models, u_ok, u_rows, u_err)


class AcliAccountDialog(QDialog):
    """Hiển thị Email đăng nhập, Danh sách Model và Bảng Hạn mức (Quota 5h & Tuần) của ACLI."""

    account_updated = Signal(str)  # email hoặc ""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._worker: _AcliInfoWorker | None = None
        self.setWindowTitle("Tài khoản & Hạn mức Antigravity CLI (ACLI)")
        self.resize(820, 580)
        self._build_ui()
        self.refresh_info()

    def _build_ui(self) -> None:
        lay = QVBoxLayout(self)
        lay.setContentsMargins(16, 14, 16, 14)
        lay.setSpacing(12)

        # Card 1: Trạng thái tài khoản
        card_acc = QFrame()
        card_acc.setProperty("class", "card")
        al = QVBoxLayout(card_acc)
        al.setContentsMargins(14, 12, 14, 12)
        al.setSpacing(8)

        row1 = QHBoxLayout()
        self.lbl_status = QLabel("⏳ Đang kiểm tra trạng thái tài khoản ACLI (agy.exe)...")
        self.lbl_status.setStyleSheet("font-size: 14px; font-weight: 700; color: #0F172A;")
        row1.addWidget(self.lbl_status, 1)

        self.btn_refresh = QPushButton("🔄 Làm mới")
        self.btn_refresh.setProperty("class", "primary")
        self.btn_refresh.clicked.connect(self.refresh_info)
        row1.addWidget(self.btn_refresh)
        al.addLayout(row1)

        self.lbl_path = QLabel(f"Đường dẫn agy.exe: {find_agy() or 'Chưa tìm thấy'}")
        self.lbl_path.setProperty("class", "muted")
        al.addWidget(self.lbl_path)

        btn_row = QHBoxLayout()
        btn_login = QPushButton("🔐 Đăng nhập (agy login)")
        btn_login.clicked.connect(self._do_login)
        btn_switch = QPushButton("🔄 Đổi tài khoản")
        btn_switch.clicked.connect(self._do_switch)
        btn_logout = QPushButton("🚪 Đăng xuất")
        btn_logout.setProperty("class", "danger")
        btn_logout.clicked.connect(self._do_logout)
        btn_install = QPushButton("⬇ Cài đặt agy.exe")
        btn_install.clicked.connect(self._do_install)
        for b in (btn_login, btn_switch, btn_logout, btn_install):
            btn_row.addWidget(b)
        btn_row.addStretch(1)
        al.addLayout(btn_row)
        lay.addWidget(card_acc)

        # Card 2: Bảng Hạn mức sử dụng (Quota)
        lbl_q = QLabel("📊 Hạn mức sử dụng (Quota 5 giờ & Tuần — giờ hồi lại theo giờ Việt Nam UTC+7)")
        lbl_q.setStyleSheet("font-weight: 700; color: #0F6B5C;")
        lay.addWidget(lbl_q)

        self.tbl_usage = QTableWidget(0, 4)
        self.tbl_usage.setHorizontalHeaderLabels(["Nhóm Model", "Loại hạn mức", "Còn lại", "Thời điểm hồi lại (VN)"])
        self.tbl_usage.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.tbl_usage.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.tbl_usage.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        self.tbl_usage.setColumnWidth(2, 180)
        self.tbl_usage.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        self.tbl_usage.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.tbl_usage.setMinimumHeight(170)
        lay.addWidget(self.tbl_usage)

        # Card 3: Danh sách Model được phép dùng
        lbl_m = QLabel("🤖 Danh sách Model khả dụng trên tài khoản này")
        lbl_m.setStyleSheet("font-weight: 700; color: #0F6B5C;")
        lay.addWidget(lbl_m)

        self.tbl_models = QTableWidget(0, 2)
        self.tbl_models.setHorizontalHeaderLabels(["Mã Model (ID)", "Tên hiển thị"])
        self.tbl_models.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.tbl_models.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.tbl_models.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.tbl_models.setMinimumHeight(130)
        lay.addWidget(self.tbl_models, 1)

        foot = QHBoxLayout()
        note = QLabel("Lưu ý: Phiên đăng nhập ACLI dùng chung với Antigravity Windows trên cùng tài khoản Windows.")
        note.setProperty("class", "muted")
        foot.addWidget(note, 1)
        btn_close = QPushButton("Đóng")
        btn_close.clicked.connect(self.accept)
        foot.addWidget(btn_close)
        lay.addLayout(foot)

    def refresh_info(self) -> None:
        if self._worker and self._worker.isRunning():
            return
        self.btn_refresh.setEnabled(False)
        self.lbl_status.setText("⏳ Đang tải thông tin Email, Model & Hạn mức ACLI...")
        self.lbl_path.setText(f"Đường dẫn agy.exe: {find_agy() or 'Chưa tìm thấy'}")
        self._worker = _AcliInfoWorker(self)
        self._worker.loaded.connect(self._on_loaded)
        self._worker.start()

    def _on_loaded(
        self,
        installed: bool,
        logged_in: bool,
        email_or_detail: str,
        models: list,
        u_ok: bool,
        u_rows: list,
        u_err: str,
    ) -> None:
        self.btn_refresh.setEnabled(True)
        if not installed:
            self.lbl_status.setText("❌ Chưa cài đặt Antigravity CLI (agy.exe)")
            self.lbl_status.setStyleSheet("font-size: 14px; font-weight: 700; color: #BE123C;")
            self.tbl_usage.setRowCount(0)
            self.tbl_models.setRowCount(0)
            self.account_updated.emit("")
            return
        if not logged_in:
            self.lbl_status.setText(f"⚠️ Chưa đăng nhập ACLI ({email_or_detail[:80]})")
            self.lbl_status.setStyleSheet("font-size: 14px; font-weight: 700; color: #B45309;")
            self.tbl_usage.setRowCount(0)
            self.tbl_models.setRowCount(0)
            self.account_updated.emit("")
            return

        self.lbl_status.setText(f"✅ Đang đăng nhập: {email_or_detail}  ·  {len(models)} model khả dụng")
        self.lbl_status.setStyleSheet("font-size: 14px; font-weight: 700; color: #0F6B5C;")
        self.account_updated.emit(email_or_detail)

        # Bảng Hạn mức
        self.tbl_usage.setRowCount(len(u_rows))
        for r, row in enumerate(u_rows):
            self.tbl_usage.setRowHeight(r, 34)
            self.tbl_usage.setItem(r, 0, QTableWidgetItem(str(row.get("group", ""))))
            it1 = QTableWidgetItem(str(row.get("limit_type", "")))
            it1.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.tbl_usage.setItem(r, 1, it1)

            rem = int(row.get("remaining", 0))
            bar = QProgressBar()
            bar.setRange(0, 100)
            bar.setValue(rem)
            bar.setFormat(f"{rem}% còn lại")
            chunk_color = "#10B981" if rem >= 50 else ("#F59E0B" if rem >= 20 else "#EF4444")
            bar.setStyleSheet(
                f"QProgressBar {{ border: 1px solid #E2E8F0; border-radius: 6px; text-align: center; background: #F1F5F9; height: 22px; }}"
                f"QProgressBar::chunk {{ background: {chunk_color}; border-radius: 5px; }}"
            )
            self.tbl_usage.setCellWidget(r, 2, bar)

            it3 = QTableWidgetItem(str(row.get("reset_vn", "") or row.get("reset_iso", "")))
            it3.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.tbl_usage.setItem(r, 3, it3)

        # Bảng Models
        self.tbl_models.setRowCount(len(models))
        for r, (mid, dname) in enumerate(models):
            self.tbl_models.setItem(r, 0, QTableWidgetItem(str(mid)))
            self.tbl_models.setItem(r, 1, QTableWidgetItem(str(dname)))

    def _do_login(self) -> None:
        ok, msg = open_agy_login()
        QMessageBox.information(self, "Đăng nhập ACLI", msg) if ok else QMessageBox.warning(self, "Đăng nhập ACLI", msg)

    def _do_switch(self) -> None:
        ok, msg = switch_agy_account()
        QMessageBox.information(self, "Đổi tài khoản ACLI", msg) if ok else QMessageBox.warning(self, "Đổi tài khoản ACLI", msg)

    def _do_logout(self) -> None:
        ok, msg = logout_agy()
        QMessageBox.information(self, "Đăng xuất ACLI", msg or "Đã đăng xuất.") if ok else QMessageBox.warning(self, "Đăng xuất ACLI", msg)
        self.refresh_info()

    def _do_install(self) -> None:
        open_agy_install()
        QMessageBox.information(self, "Cài đặt ACLI", "Đã mở PowerShell cài đặt agy.exe. Sau khi xong hãy bấm 'Làm mới'.")

    def closeEvent(self, event) -> None:
        # Tách QThread an toàn nếu người dùng đóng hộp thoại khi agy usage/models đang chạy
        if self._worker and self._worker.isRunning():
            w = self._worker
            try:
                w.loaded.disconnect()
            except Exception:
                pass
            w.setParent(None)
            _DETACHED_THREADS.append(w)
            w.finished.connect(lambda: _DETACHED_THREADS.remove(w) if w in _DETACHED_THREADS else None)
            self._worker = None
        super().closeEvent(event)
