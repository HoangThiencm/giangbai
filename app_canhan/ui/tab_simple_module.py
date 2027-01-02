"""Màn hình căn giữa tinh gọn cho Mục 1 (KHBD), Mục 2 (Báo cáo KTNB), Mục 3 (Biên bản họp tổ), Mục 4 (Tạo Bài tập)."""

from __future__ import annotations

from pathlib import Path
from typing import Callable

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QCheckBox,
    QFileDialog,
    QFrame,
    QGraphicsDropShadowEffect,
    QHBoxLayout,
    QLabel,
    QPlainTextEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from core.config import load_settings, module_output_dir, save_settings
from ui.common_widgets import PathPicker


def _add_card_shadow(widget: QWidget) -> None:
    shadow = QGraphicsDropShadowEffect(widget)
    shadow.setBlurRadius(22)
    shadow.setOffset(0, 4)
    shadow.setColor(QColor(15, 23, 42, 18))
    widget.setGraphicsEffect(shadow)


class SimpleModuleTab(QWidget):
    """Tab căn giữa cân đối (max-width 880px) cho các mục 1..4 & 8."""

    request_run = Signal(str, str, str)  # prompt, output_dir, task_label
    request_run_dirs = Signal(str, str, str, list)  # prompt, output_dir, task_label, extra_dirs

    def __init__(
        self,
        slug: str,
        title: str,
        subtitle: str,
        button_label: str,
        dialog_cls,
        prompt_builder: Callable[[dict, str, Path, str], str],
        input_label: str = "Bước 1 — Chọn File hoặc Thư mục đầu vào",
        extra_ref_label: str = "",
        extra_ref_setting_key: str = "",
        extra_ref_default: str = "",
        extra_prev_label: str = "",
        extra_prev_setting_key: str = "",
        extra_prev_placeholder: str = "Để trống nếu là đợt khởi đầu; chọn file ket_qua_duyet_khbd_*.json tháng trước...",
        allow_attachments: bool = False,
        attachments_label: str = "",
        merge_checkbox_label: str = "",
        inclusive_checkbox_label: str = "",
        parent=None,
    ) -> None:
        super().__init__(parent)
        self.slug = slug
        self.title = title
        self.dialog_cls = dialog_cls
        self.prompt_builder = prompt_builder
        self._extra_ref_setting_key = extra_ref_setting_key
        self._extra_prev_setting_key = extra_prev_setting_key
        self.ref_picker: PathPicker | None = None
        self.prev_picker: PathPicker | None = None
        self.attached_paths: list[str] = []
        self._lbl_attach_list: QLabel | None = None
        self.chk_merge_main: QCheckBox | None = None
        self.chk_inclusive_main: QCheckBox | None = None
        self._saved_info: dict | None = None

        cfg = load_settings()
        use_two_cols = bool(
            extra_ref_label or extra_prev_label or allow_attachments or merge_checkbox_label or inclusive_checkbox_label
        )

        outer = QHBoxLayout(self)
        outer.setContentsMargins(32, 10, 32, 8)

        container = QWidget()
        if not use_two_cols:
            container.setMaximumWidth(960)
            container.setMinimumWidth(680)
            outer.addStretch(1)
            outer.addWidget(container, 6)
            outer.addStretch(1)
        else:
            container.setMaximumWidth(1680)
            outer.addWidget(container, 1)
        root = QVBoxLayout(container)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(8)

        lbl_title = QLabel(title)
        lbl_title.setObjectName("pageTitle")
        lbl_sub = QLabel(subtitle)
        lbl_sub.setObjectName("pageHint")
        lbl_sub.setWordWrap(True)
        root.addWidget(lbl_title)
        root.addWidget(lbl_sub)

        card = QFrame()
        card.setObjectName("card")
        _add_card_shadow(card)
        cl = QVBoxLayout(card)
        cl.setContentsMargins(20, 14, 20, 14)
        cl.setSpacing(12)

        self.input_picker = PathPicker(
            label=input_label,
            initial=cfg.get("last_input_path", ""),
            allow_file=True,
            allow_folder=True,
        )

        step_num = 2
        if extra_ref_label:
            ref_init = cfg.get(extra_ref_setting_key, "") if extra_ref_setting_key else ""
            if not ref_init:
                ref_init = extra_ref_default
            self.ref_picker = PathPicker(
                label=extra_ref_label,
                initial=ref_init,
                allow_file=True,
                allow_folder=True,
                placeholder="Chọn thư mục chứa PPCT, Phụ lục 1/2/3/4 & tài liệu đối chiếu...",
            )
            step_num += 1

        if extra_prev_label:
            prev_init = cfg.get(extra_prev_setting_key, "") if extra_prev_setting_key else ""
            self.prev_picker = PathPicker(
                label=extra_prev_label,
                initial=prev_init,
                allow_file=True,
                allow_folder=False,
                file_filter="Hồ sơ kỳ trước (*.json *.docx *.md);;Tất cả (*.*)",
                placeholder=extra_prev_placeholder,
            )
            step_num += 1

        step_out = f"Bước {step_num}"
        step_note = f"Bước {step_num + 1}"

        self.output_picker = PathPicker(
            label=f"{step_out} — Chọn Thư mục xuất kết quả",
            initial=str(module_output_dir(slug, cfg.get("last_output_dir", ""))),
            allow_file=False,
            allow_folder=True,
            placeholder="Chọn thư mục lưu file xuất ra...",
        )

        lbl_note = QLabel(f"{step_note} — Ghi chú / Yêu cầu bổ sung (không bắt buộc)")
        lbl_note.setObjectName("fieldLabel")

        self.notes = QPlainTextEdit()
        self.notes.setPlaceholderText("Dán thêm dữ kiện, lưu ý sư phạm hoặc yêu cầu đặc biệt cho ACLI...")
        self.notes.setMinimumHeight(76)
        self.notes.setMaximumHeight(105)

        if use_two_cols:
            cols = QHBoxLayout()
            cols.setSpacing(24)

            left_box = QFrame()
            left_box.setObjectName("subCard")
            left_col = QVBoxLayout(left_box)
            left_col.setContentsMargins(16, 12, 16, 12)
            left_col.setSpacing(10)

            has_four_pickers = self.prev_picker is not None
            lbl_left_hdr = QLabel(
                "📂 NGUỒN DỮ LIỆU & ĐỐI CHIẾU" if has_four_pickers else "📂 NGUỒN DỮ LIỆU & THƯ MỤC XUẤT"
            )
            lbl_left_hdr.setStyleSheet(
                "background: transparent; font-size: 12.5px; font-weight: 800; letter-spacing: 0.6px; color: #4f46e5;"
            )
            left_col.addWidget(lbl_left_hdr)
            left_col.addWidget(self.input_picker)
            if self.ref_picker is not None:
                left_col.addWidget(self.ref_picker)
            if self.prev_picker is not None:
                left_col.addWidget(self.prev_picker)
            if not has_four_pickers:
                left_col.addWidget(self.output_picker)
            left_col.addStretch(1)

            right_box = QFrame()
            right_box.setObjectName("subCard")
            right_col = QVBoxLayout(right_box)
            right_col.setContentsMargins(16, 12, 16, 12)
            right_col.setSpacing(10)

            lbl_right_hdr = QLabel(
                "📤 THƯ MỤC XUẤT & GHI CHÚ BỔ SUNG" if has_four_pickers else "✨ TÙY CHỌN MỞ RỘNG & GHI CHÚ"
            )
            lbl_right_hdr.setStyleSheet(
                "background: transparent; font-size: 12.5px; font-weight: 800; letter-spacing: 0.6px; color: #0d9488;"
            )
            right_col.addWidget(lbl_right_hdr)
            if has_four_pickers:
                right_col.addWidget(self.output_picker)

            if allow_attachments:
                att_title = QLabel(
                    attachments_label or "Tài liệu đính kèm mở rộng (tùy chọn)"
                )
                att_title.setObjectName("fieldLabel")
                att_title.setWordWrap(True)
                right_col.addWidget(att_title)

                att_row = QHBoxLayout()
                att_row.setSpacing(8)
                btn_add_files = QPushButton("📎 Thêm file...")
                btn_add_files.setMinimumHeight(34)
                btn_add_files.setCursor(Qt.CursorShape.PointingHandCursor)
                btn_add_files.clicked.connect(self._on_add_attach_files)
                btn_add_dir = QPushButton("📁 Thêm thư mục")
                btn_add_dir.setMinimumHeight(34)
                btn_add_dir.setCursor(Qt.CursorShape.PointingHandCursor)
                btn_add_dir.clicked.connect(self._on_add_attach_dir)
                btn_clear_att = QPushButton("✕ Xóa hết")
                btn_clear_att.setMinimumHeight(34)
                btn_clear_att.setCursor(Qt.CursorShape.PointingHandCursor)
                btn_clear_att.clicked.connect(self._on_clear_attachments)
                att_row.addWidget(btn_add_files)
                att_row.addWidget(btn_add_dir)
                att_row.addWidget(btn_clear_att)
                att_row.addStretch(1)
                right_col.addLayout(att_row)

                self._lbl_attach_list = QLabel("Chưa đính kèm tài liệu mở rộng nào.")
                self._lbl_attach_list.setObjectName("mutedLabel")
                self._lbl_attach_list.setWordWrap(True)
                right_col.addWidget(self._lbl_attach_list)

            if merge_checkbox_label:
                self.chk_merge_main = QCheckBox(merge_checkbox_label.replace("&", "&&"))
                self.chk_merge_main.setChecked(True)
                self.chk_merge_main.setToolTip(
                    "Ghép tất cả các bài đã chọn thành 1 tệp Word (.docx) hoàn chỉnh, có ngắt trang từng bài và chèn biểu mẫu ký duyệt cuối file (TỔ CHUYÊN MÔN | GIÁO VIÊN | BAN GIÁM HIỆU)."
                )
                self.chk_merge_main.setStyleSheet("font-weight: 600; color: #1e3a8a; padding: 3px 0;")
                right_col.addWidget(self.chk_merge_main)

            if inclusive_checkbox_label:
                self.chk_inclusive_main = QCheckBox(inclusive_checkbox_label.replace("&", "&&"))
                self.chk_inclusive_main.setChecked(False)
                self.chk_inclusive_main.setToolTip(
                    "Khi tích chọn, AI sẽ tự bổ sung mục tiêu và hoạt động hỗ trợ riêng cho Học sinh hòa nhập trong cả Mục I (Mục tiêu) và Mục III (Tiến trình dạy học)."
                )
                self.chk_inclusive_main.setStyleSheet("font-weight: 600; color: #0f766e; padding: 3px 0;")
                right_col.addWidget(self.chk_inclusive_main)

            right_col.addWidget(lbl_note)
            right_col.addWidget(self.notes)
            right_col.addStretch(1)

            cols.addWidget(left_box, 12)
            cols.addWidget(right_box, 10)
            cl.addLayout(cols)
        else:
            cl.addWidget(self.input_picker)
            cl.addWidget(self.output_picker)
            cl.addWidget(lbl_note)
            cl.addWidget(self.notes)

        action_row = QHBoxLayout()
        action_row.setSpacing(10)
        self._lbl_info_status = QLabel("Dùng thông tin mặc định (bấm «Thêm thông tin» nếu muốn chỉnh).")
        self._lbl_info_status.setObjectName("mutedLabel")

        self.info_btn = QPushButton("⚙ Thêm thông tin")
        self.info_btn.setMinimumHeight(40)
        self.info_btn.setMinimumWidth(165)
        self.info_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.info_btn.setToolTip("Mở hộp thoại để chỉnh chi tiết môn, lớp, giáo viên, khoảng tuần, đánh số trang...")
        self.info_btn.clicked.connect(self._on_edit_info_clicked)

        self.run_btn = QPushButton(button_label.replace("&", "&&"))
        self.run_btn.setObjectName("primaryButton")
        self.run_btn.setMinimumHeight(40)
        self.run_btn.setMinimumWidth(185)
        self.run_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.run_btn.clicked.connect(self._on_run_clicked)

        action_row.addWidget(self._lbl_info_status, 1)
        action_row.addWidget(self.info_btn)
        action_row.addWidget(self.run_btn)
        cl.addLayout(action_row)

        root.addWidget(card)
        root.addStretch(1)

    def _refresh_attach_label(self) -> None:
        if self._lbl_attach_list is None:
            return
        if not self.attached_paths:
            self._lbl_attach_list.setText("Chưa đính kèm tài liệu mở rộng nào.")
            self._lbl_attach_list.setStyleSheet("")
            return
        names = [Path(p).name for p in self.attached_paths]
        preview = ", ".join(names[:4]) + (f" (+{len(names) - 4} tệp)" if len(names) > 4 else "")
        self._lbl_attach_list.setText(f"Đã đính kèm ({len(names)}): {preview}")
        self._lbl_attach_list.setStyleSheet("color: #1d4ed8; font-weight: 600;")

    def _on_add_attach_files(self) -> None:
        files, _ = QFileDialog.getOpenFileNames(
            self,
            "Chọn tệp đính kèm mở rộng (Đề thi, Đề cương, Ma trận, Phiếu bài tập...)",
            "",
            "Tài liệu (*.docx *.pdf *.tex *.xlsx *.txt *.png *.jpg);;Tất cả (*.*)",
        )
        for f in files:
            if f and f not in self.attached_paths:
                self.attached_paths.append(f)
        self._refresh_attach_label()

    def _on_add_attach_dir(self) -> None:
        d = QFileDialog.getExistingDirectory(self, "Chọn thư mục tài liệu mở rộng")
        if d and d not in self.attached_paths:
            self.attached_paths.append(d)
        self._refresh_attach_label()

    def _on_clear_attachments(self) -> None:
        self.attached_paths.clear()
        self._refresh_attach_label()

    def _create_dialog(self, inp: str):
        merge_pref = self.chk_merge_main.isChecked() if self.chk_merge_main is not None else True
        try:
            return self.dialog_cls(self, input_path=inp, merge_default=merge_pref)
        except TypeError:
            try:
                return self.dialog_cls(self, input_path=inp)
            except TypeError:
                return self.dialog_cls(self)

    def _on_edit_info_clicked(self) -> None:
        inp = self.input_picker.path()
        dlg = self._create_dialog(inp)
        if dlg.exec() != dlg.DialogCode.Accepted:
            return
        self._saved_info = dlg.values()
        if self.chk_merge_main is not None and "noi_thanh_1_file" in self._saved_info:
            self.chk_merge_main.setChecked(bool(self._saved_info.get("noi_thanh_1_file")))
        self._lbl_info_status.setText("✓ Đã lưu thông tin tùy chỉnh — bấm nút xanh bên phải để thực hiện.")
        self._lbl_info_status.setStyleSheet("color: #15803d; font-weight: 600;")

    def _on_run_clicked(self) -> None:
        inp = self.input_picker.path()
        if self._saved_info is not None:
            info = dict(self._saved_info)
        else:
            dlg = self._create_dialog(inp)
            info = dlg.values()
        if self.chk_merge_main is not None:
            info["noi_thanh_1_file"] = self.chk_merge_main.isChecked()
        if self.chk_inclusive_main is not None:
            info["co_hs_hoa_nhap"] = self.chk_inclusive_main.isChecked()
        out_dir = module_output_dir(self.slug, self.output_picker.path())
        updates = {
            "last_input_path": inp,
            "last_output_dir": str(out_dir.parent if out_dir.name == self.slug else out_dir),
        }
        extra_dirs: list[str] = []
        if inp and Path(inp).exists():
            p_in = Path(inp)
            extra_dirs.append(str(p_in.resolve() if p_in.is_dir() else p_in.resolve().parent))
        if self.ref_picker is not None:
            ref_path = self.ref_picker.path()
            info["ref_dir"] = ref_path
            if self._extra_ref_setting_key and ref_path:
                updates[self._extra_ref_setting_key] = ref_path
            if ref_path and Path(ref_path).exists():
                p_ref = Path(ref_path)
                d_ref = str(p_ref.resolve() if p_ref.is_dir() else p_ref.resolve().parent)
                if d_ref not in extra_dirs:
                    extra_dirs.append(d_ref)
        if self.prev_picker is not None:
            prev_main = self.prev_picker.path()
            if prev_main:
                info["file_dot_truoc"] = prev_main
            if self._extra_prev_setting_key:
                updates[self._extra_prev_setting_key] = prev_main
        prev_file = str(info.get("file_dot_truoc") or "").strip()
        if prev_file and Path(prev_file).exists():
            p_prev = Path(prev_file)
            d_prev = str(p_prev.resolve() if p_prev.is_dir() else p_prev.resolve().parent)
            if d_prev not in extra_dirs:
                extra_dirs.append(d_prev)
        if self.attached_paths:
            info["extra_attachments"] = list(self.attached_paths)
            for ap in self.attached_paths:
                if ap and Path(ap).exists():
                    pa = Path(ap)
                    da = str(pa.resolve() if pa.is_dir() else pa.resolve().parent)
                    if da not in extra_dirs:
                        extra_dirs.append(da)
        save_settings(updates)
        prompt = self.prompt_builder(info, inp, out_dir, self.notes.toPlainText())
        self.request_run_dirs.emit(prompt, str(out_dir), self.title, extra_dirs)
