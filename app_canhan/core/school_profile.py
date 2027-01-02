"""Quản lý Hồ sơ Tổ chuyên môn & Năm học (nạp/xuất JSON dùng chung cho tất cả các tab)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from core.config import RUNTIME_DIR, TROLYTHIEN_DIR

PROFILE_FILE = RUNTIME_DIR / "school_profile.json"

DEFAULT_SCHOOL_PROFILE: dict[str, Any] = {
    "nam_hoc": "2026 - 2027",
    "co_quan_chu_quan": "UBND XÃ XUÂN ĐÔNG",
    "ten_truong": "TRƯỜNG THCS TRẦN PHÚ",
    "dia_danh": "Xuân Đông",
    "hieu_truong": "Bùi Ngọc Nam",
    "pho_hieu_truong": "Nguyễn Ngọc Nam, Đinh Văn Đông",
    "ten_to_chuyen_mon": "TỔ TOÁN – TIN HỌC",
    "to_truong": "Hoàng Tấn Thiên",
    "to_pho": "Trần Sáng",
    "thu_ky_to": "Lê Thị Bình",
    "thu_muc_phu_luc": str(TROLYTHIEN_DIR / "3_DUYET_GIAO_AN" / "Dau_vao"),
    "danh_sach_giao_vien": [
        {
            "ho_ten": "Hoàng Tấn Thiên",
            "gioi_tinh": "Nam",
            "chuc_vu": "Tổ trưởng",
            "mon_day": "Toán, Tin học",
            "lop_phu_trach": "Toán: 61, 91, 92; Tin học: 61",
            "ghi_chu": "TTCM (giảm trừ 3 tiết); phụ trách Chuyển đổi số (giảm trừ 3 tiết); bồi dưỡng HSG Toán (Số học và XSTK); dạy AI lớp 91, 92; Chủ nhiệm CLB Toán học – STEM; phụ trách chung CLB Tin học không chuyên.",
        },
        {
            "ho_ten": "Trần Sáng",
            "gioi_tinh": "Nam",
            "chuc_vu": "Tổ phó",
            "mon_day": "Toán",
            "lop_phu_trach": "Toán: 66, 95, 96, 97",
            "ghi_chu": "TPCM (giảm trừ 1 tiết); Chủ nhiệm lớp 97; bồi dưỡng HSG Toán (Đại số); Phó Chủ nhiệm CLB Toán học – STEM (phụ trách Khối 9); phụ trách đề cương Toán 9.",
        },
        {
            "ho_ten": "Đinh Văn Đông",
            "gioi_tinh": "Nam",
            "chuc_vu": "Phó Hiệu trưởng",
            "mon_day": "HĐTN-HN",
            "lop_phu_trach": "HĐTN: 86",
            "ghi_chu": "Phó Hiệu trưởng sinh hoạt tổ Toán – Tin học; chuyên môn Toán; phụ trách Cơ sở 2.",
        },
        {
            "ho_ten": "Hồ Đăng Danh",
            "gioi_tinh": "Nam",
            "chuc_vu": "Giáo viên",
            "mon_day": "Toán",
            "lop_phu_trach": "Toán: 63, 64, 93, 94",
            "ghi_chu": "Bồi dưỡng HSG Toán (Hình học).",
        },
        {
            "ho_ten": "Hoàng Xuân Ánh",
            "gioi_tinh": "Nam",
            "chuc_vu": "Giáo viên",
            "mon_day": "Toán, HĐTN-HN",
            "lop_phu_trach": "Toán: 72, 73, 74; HĐTN: 63, 64",
            "ghi_chu": "Dạy AI khối 7; phụ trách CLB Toán học – STEM khối 7; Phó Chủ nhiệm CLB Tin học không chuyên; phụ trách đề cương, ma trận Toán 7.",
        },
        {
            "ho_ten": "Trần Long Hải",
            "gioi_tinh": "Nam",
            "chuc_vu": "Giáo viên",
            "mon_day": "Toán, HĐTN-HN",
            "lop_phu_trach": "Toán: 83, 84, 85, 86; HĐTN: 83",
            "ghi_chu": "Chủ nhiệm lớp 83.",
        },
        {
            "ho_ten": "Lê Thị Bình",
            "gioi_tinh": "Nữ",
            "chuc_vu": "Thư ký tổ",
            "mon_day": "Toán, HĐTN-HN",
            "lop_phu_trach": "Toán: 71, 81, 82; HĐTN: 71",
            "ghi_chu": "Chủ nhiệm lớp 71; Thư ký tổ; phụ trách CLB Toán học – STEM khối 8; phụ trách đề cương, ma trận Toán 8.",
        },
        {
            "ho_ten": "Nguyễn Thị Thảo",
            "gioi_tinh": "Nữ",
            "chuc_vu": "Giáo viên",
            "mon_day": "Toán, HĐTN-HN",
            "lop_phu_trach": "Toán: 62, 75, 76; HĐTN: 62",
            "ghi_chu": "Chủ nhiệm lớp 62; phụ trách CLB Toán học – STEM khối 6; phụ trách đề cương, ma trận Toán 6.",
        },
        {
            "ho_ten": "Nguyễn Văn Tính",
            "gioi_tinh": "Nam",
            "chuc_vu": "Giáo viên",
            "mon_day": "Toán, HĐTN-HN",
            "lop_phu_trach": "Toán: 65; HĐTN: 65, 66, 75, 76",
            "ghi_chu": "Giảng dạy Toán 65 và HĐTN các lớp 65, 66, 75, 76.",
        },
        {
            "ho_ten": "Dương Quang Tùng",
            "gioi_tinh": "Nam",
            "chuc_vu": "Giáo viên",
            "mon_day": "Tin học",
            "lop_phu_trach": "Tin học: 62, 63, 64, 65, 66, 71, 72, 73, 74, 75, 76, 81, 82, 83, 84, 91, 92, 93, 94",
            "ghi_chu": "Quản lý phòng máy tính (giảm trừ 3 tiết); Chủ nhiệm CLB Tin học không chuyên; phụ trách dạy AI (nhà trường không có thi HSG Tin học).",
        },
    ],
    "ghi_chu_nam_hoc": "Áp dụng mô hình chính quyền 2 cấp (UBND xã Xuân Đông — Trường THCS Trần Phú); bộ sách Kết nối tri thức với cuộc sống. Tổ gồm 10/10 thành viên (01 PHT sinh hoạt tổ, 09 GV trực tiếp giảng dạy); duy trì 02 CLB (CLB Toán học – STEM và CLB Tin học không chuyên); bồi dưỡng HSG Toán 3 mảng (không có thi HSG Tin học); biên bản họp tổ ký 02 chữ ký (Thư ký – Tổ trưởng).",
}


def load_school_profile() -> dict[str, Any]:
    RUNTIME_DIR.mkdir(parents=True, exist_ok=True)
    data = json.loads(json.dumps(DEFAULT_SCHOOL_PROFILE, ensure_ascii=False))
    if PROFILE_FILE.is_file():
        try:
            saved = json.loads(PROFILE_FILE.read_text(encoding="utf-8-sig"))
            if isinstance(saved, dict):
                data.update(saved)
        except (OSError, json.JSONDecodeError):
            pass
    return data


def save_school_profile(profile: dict[str, Any]) -> dict[str, Any]:
    merged = load_school_profile()
    merged.update(profile)
    RUNTIME_DIR.mkdir(parents=True, exist_ok=True)
    PROFILE_FILE.write_text(
        json.dumps(merged, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return merged


def export_school_profile_template(target_path: Path) -> Path:
    """Xuất tệp JSON mẫu (ưu tiên dữ liệu đang nạp hiện tại) để giáo viên chỉnh sửa rồi nạp lại."""
    current = load_school_profile()
    target_path.parent.mkdir(parents=True, exist_ok=True)
    target_path.write_text(
        json.dumps(current, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return target_path


def import_school_profile_json(json_path: Path) -> tuple[bool, str, dict[str, Any]]:
    """Đọc, kiểm tra cấu trúc và nạp tệp JSON Hồ sơ Tổ & Năm học."""
    if not json_path.is_file():
        return False, f"Không tìm thấy tệp: {json_path}", {}
    try:
        raw = json.loads(json_path.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError) as exc:
        return False, f"Tệp JSON không hợp lệ: {exc}", {}
    if not isinstance(raw, dict):
        return False, "Cấu trúc JSON gốc phải là một đối tượng `{ ... }`.", {}

    gv_list = raw.get("danh_sach_giao_vien")
    if gv_list is not None and not isinstance(gv_list, list):
        return False, "Trường `danh_sach_giao_vien` phải là danh sách mảng `[ ... ]`.", {}

    saved = save_school_profile(raw)
    n_gv = len(saved.get("danh_sach_giao_vien") or [])
    summary = (
        f"Đã nạp Hồ sơ: {saved.get('ten_truong', '')} — {saved.get('ten_to_chuyen_mon', '')} "
        f"(Năm học {saved.get('nam_hoc', '')}, {n_gv} giáo viên)."
    )
    return True, summary, saved


def format_profile_context(profile: dict[str, Any] | None = None) -> str:
    """Tạo khối ngữ cảnh gọn để tự động đính vào các prompt hành chính/KHBD/duyệt hồ sơ."""
    p = profile if isinstance(profile, dict) else load_school_profile()
    gv_list = p.get("danh_sach_giao_vien") or []
    gv_lines: list[str] = []
    for gv in gv_list[:30]:
        if isinstance(gv, dict):
            name = str(gv.get("ho_ten") or "").strip()
            if not name:
                continue
            gender = str(gv.get("gioi_tinh") or "").strip()
            xung_ho = "Thầy" if gender.lower() in {"nam", "male", "thầy", "thay"} else (
                "Cô" if gender.lower() in {"nữ", "nu", "female", "cô", "co"} else "Thầy/Cô"
            )
            role = str(gv.get("chuc_vu") or "").strip()
            subj = str(gv.get("mon_day") or "").strip()
            cls = str(gv.get("lop_phu_trach") or "").strip()
            note = str(gv.get("ghi_chu") or "").strip()
            parts = [x for x in (f"Xưng hô: {xung_ho}", role, subj, f"Lớp {cls}" if cls else "", note) if x]
            gv_lines.append(f"  - {name}" + (f" ({' | '.join(parts)})" if parts else ""))
        elif isinstance(gv, str) and gv.strip():
            gv_lines.append(f"  - {gv.strip()}")
    gv_block = "\n".join(gv_lines) if gv_lines else "  (Chưa khai báo danh sách GV)"
    return (
        "\nHỒ SƠ TỔ CHUYÊN MÔN & NĂM HỌC (DỮ LIỆU CHÍNH THỨC — DÙNG ĐÚNG TÊN, TUYỆT ĐỐI KHÔNG BỊA):\n"
        f"- Cơ quan chủ quản: {p.get('co_quan_chu_quan', '')} | Trường: {p.get('ten_truong', '')} | Địa danh: {p.get('dia_danh', '')}\n"
        f"- Năm học: {p.get('nam_hoc', '')} | Hiệu trưởng: {p.get('hieu_truong', '')}"
        + (f" | Phó Hiệu trưởng: {p.get('pho_hieu_truong', '')}" if p.get("pho_hieu_truong") else "")
        + "\n"
        f"- Tổ chuyên môn: {p.get('ten_to_chuyen_mon', '')} | Tổ trưởng: {p.get('to_truong', '')}"
        + (f" | Tổ phó: {p.get('to_pho', '')}" if p.get("to_pho") else "")
        + (f" | Thư ký: {p.get('thu_ky_to', '')}" if p.get("thu_ky_to") else "")
        + "\n"
        f"- Danh sách giáo viên & phân công ({len(gv_lines)} GV):\n{gv_block}\n"
        + (f"- Lưu ý năm học: {p.get('ghi_chu_nam_hoc', '')}\n" if p.get("ghi_chu_nam_hoc") else "")
    )
