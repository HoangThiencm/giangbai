"""Hộp thoại kiểm tra cài đặt & đăng nhập Antigravity CLI (chỉ hiện khi chưa cài hoặc chưa đăng nhập)."""

from __future__ import annotations

from PySide6.QtCore import QThread, Qt, Signal
from PySide6.QtWidgets import (
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
)

from core.agy_runner import check_agy_status, open_agy_install, open_agy_login


_ORPHAN_SETUP_THREADS: set[QThread] = set()


class _RecheckThread(QThread):
    done = Signal(bool, bool, str, object)

    def run(self) -> None:
        self.done.emit(*check_agy_status())


class AcliSetupDialog(QDialog):
    """Chỉ mở khi máy chưa cài agy.exe hoặc chưa đăng nhập ACLI."""

    setup_completed = Signal(bool, bool, str, object)

    def __init__(self, installed: bool, logged_in: bool, detail: str = "", parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Thiết lập Antigravity CLI (ACLI)")
        self.setMinimumWidth(520)
        self._installed = installed
        self._logged_in = logged_in
        self._recheck: _RecheckThread | None = None

        root = QVBoxLayout(self)
        root.setContentsMargins(20, 18, 20, 18)
        root.setSpacing(12)

        title = QLabel("Kiểm tra cài đặt & đăng nhập ACLI")
        title.setObjectName("pageTitle")
        hint = QLabel(
            "Ứng dụng dùng Antigravity CLI (agy.exe) để chạy AI. "
            "Hoàn thành 2 bước dưới đây rồi bấm Kiểm tra lại (nếu đã sẵn sàng thì hộp thoại sẽ tự đóng)."
        )
        hint.setObjectName("pageHint")
        hint.setWordWrap(True)
        root.addWidget(title)
        root.addWidget(hint)

        # Bước 1: Cài đặt
        card1 = QFrame()
        card1.setObjectName("subCard")
        c1 = QHBoxLayout(card1)
        c1.setContentsMargins(14, 12, 14, 12)
        self.lbl_step1 = QLabel()
        self.lbl_step1.setWordWrap(True)
        self.btn_install = QPushButton("Cài đặt ACLI")
        self.btn_install.setObjectName("primaryButton")
        self.btn_install.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_install.clicked.connect(open_agy_install)
        c1.addWidget(self.lbl_step1, 1)
        c1.addWidget(self.btn_install)
        root.addWidget(card1)

        # Bước 2: Đăng nhập
        card2 = QFrame()
        card2.setObjectName("subCard")
        c2 = QHBoxLayout(card2)
        c2.setContentsMargins(14, 12, 14, 12)
        self.lbl_step2 = QLabel()
        self.lbl_step2.setWordWrap(True)
        self.btn_login = QPushButton("Đăng nhập ACLI")
        self.btn_login.setObjectName("primaryButton")
        self.btn_login.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_login.clicked.connect(self._on_login)
        c2.addWidget(self.lbl_step2, 1)
        c2.addWidget(self.btn_login)
        root.addWidget(card2)

        self.lbl_detail = QLabel(detail or "")
        self.lbl_detail.setObjectName("mutedLabel")
        self.lbl_detail.setWordWrap(True)
        root.addWidget(self.lbl_detail)

        # Bottom buttons
        row_btn = QHBoxLayout()
        self.btn_recheck = QPushButton("Kiểm tra lại")
        self.btn_recheck.setObjectName("successButton")
        self.btn_recheck.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_recheck.clicked.connect(self._run_recheck)

        btn_skip = QPushButton("Để sau")
        btn_skip.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_skip.clicked.connect(self.reject)

        row_btn.addStretch(1)
        row_btn.addWidget(btn_skip)
        row_btn.addWidget(self.btn_recheck)
        root.addLayout(row_btn)

        self._refresh_state(installed, logged_in, detail)

    def _refresh_state(self, installed: bool, logged_in: bool, detail: str) -> None:
        self._installed = installed
        self._logged_in = logged_in
        if installed:
            self.lbl_step1.setText("✓ Bước 1: Đã cài đặt Antigravity CLI (agy.exe).")
            self.btn_install.setEnabled(False)
        else:
            self.lbl_step1.setText("✗ Bước 1: Chưa cài đặt Antigravity CLI (agy.exe).")
            self.btn_install.setEnabled(True)

        if installed and logged_in:
            self.lbl_step2.setText("✓ Bước 2: Đã đăng nhập tài khoản ACLI.")
            self.btn_login.setEnabled(False)
        elif installed:
            self.lbl_step2.setText("✗ Bước 2: Chưa đăng nhập ACLI. Bấm Đăng nhập rồi xác thực Google.")
            self.btn_login.setEnabled(True)
        else:
            self.lbl_step2.setText("• Bước 2: Hoàn thành Bước 1 trước khi đăng nhập.")
            self.btn_login.setEnabled(False)

        self.lbl_detail.setText(detail[:260] if detail else "")

    def _on_login(self) -> None:
        ok, msg = open_agy_login()
        if not ok:
            QMessageBox.warning(self, "Chưa thể đăng nhập", msg)
        else:
            self.lbl_detail.setText(msg + " Sau khi đăng nhập xong trong cửa sổ lệnh, hãy bấm Kiểm tra lại.")

    def _run_recheck(self) -> None:
        if self._recheck is not None and self._recheck.isRunning():
            return
        self.btn_recheck.setEnabled(False)
        self.btn_recheck.setText("Đang kiểm tra...")
        self._recheck = _RecheckThread(self)
        self._recheck.done.connect(self._on_recheck_done)
        self._recheck.start()

    def done(self, r: int) -> None:
        t = self._recheck
        if t is not None and t.isRunning():
            try:
                t.disconnect()
            except Exception:
                pass
            t.setParent(None)
            _ORPHAN_SETUP_THREADS.add(t)
            t.finished.connect(lambda th=t: _ORPHAN_SETUP_THREADS.discard(th))
        self._recheck = None
        super().done(r)

    def _on_recheck_done(self, installed: bool, logged_in: bool, info: str, models: list) -> None:
        self.btn_recheck.setEnabled(True)
        self.btn_recheck.setText("Kiểm tra lại")
        self._refresh_state(installed, logged_in, "" if (installed and logged_in) else info)
        if installed and logged_in:
            self.setup_completed.emit(installed, logged_in, info, models)
            self.accept()
