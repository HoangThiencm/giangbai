"""Engine Lịch báo giảng & Gửi Email (tương đương bản Web phancongtochuyenmon.html + baogiang_mail.php).

Chạy 100% cục bộ bằng Python (0 quota AI):
- Ghép Thời khóa biểu (TKB) + Phân phối chương trình (PPCT) theo Ngày bắt đầu Tuần 1.
- Ngày nghỉ lễ / ngoại lệ KHÔNG tiêu thụ tiết PPCT: lịch tự động dồn sang tiết dạy thực tế tiếp theo.
- Xuất đồng thời: Sổ Lịch báo giảng Word (.docx), bảng Excel/CSV (.csv), và lịch Google Calendar/iPhone (.ics).
- Gửi trực tiếp qua Gmail SMTP SSL (cổng 465) kèm bảng HTML đẹp mắt + tệp đính kèm .docx & .ics.
"""
from __future__ import annotations

import csv
import html
import json
import re
import smtplib
import ssl
import unicodedata
import zipfile
from datetime import date, datetime, timedelta
from email.header import Header
from email.mime.application import MIMEApplication
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path
from typing import Any
import xml.etree.ElementTree as ET

from core.config import RUNTIME_DIR
from core.school_profile import load_school_profile

LBG_CONFIG_PATH = RUNTIME_DIR / "lich_bao_giang.json"

_WEEKDAY_VN = {
    0: "Thứ 2",
    1: "Thứ 3",
    2: "Thứ 4",
    3: "Thứ 5",
    4: "Thứ 6",
    5: "Thứ 7",
    6: "Chủ nhật",
}

# Khung giờ chuẩn THCS (dùng khi xuất .ics chế độ kèm khung giờ)
_PERIOD_TIMES: dict[tuple[str, int], tuple[str, str]] = {
    ("sáng", 1): ("070000", "074500"),
    ("sáng", 2): ("075000", "083500"),
    ("sáng", 3): ("085500", "094000"),
    ("sáng", 4): ("094500", "103000"),
    ("sáng", 5): ("103500", "112000"),
    ("chiều", 1): ("131500", "140000"),
    ("chiều", 2): ("140500", "145000"),
    ("chiều", 3): ("151000", "155500"),
    ("chiều", 4): ("160000", "164500"),
    ("chiều", 5): ("165000", "173500"),
}


def _norm_key(text: str) -> str:
    s = unicodedata.normalize("NFD", (text or "").strip().lower())
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    s = s.replace("đ", "d")
    return re.sub(r"\s+", " ", s).strip()


def default_lbg_config() -> dict[str, Any]:
    prof = load_school_profile()
    today = date.today()
    # Mặc định tuần 1 là thứ 2 gần 07/09 của năm học hiện tại
    yr = today.year if today.month >= 8 else today.year - 1
    sep5 = date(yr, 9, 5)
    start_mon = sep5 - timedelta(days=sep5.weekday())
    return {
        "teacher_name": prof.get("to_truong") or "Hoàng Tấn Thiên",
        "school_name": prof.get("ten_truong") or "TRƯỜNG THCS TRẦN PHÚ",
        "department_name": prof.get("ten_to_chuyen_mon") or "TỔ TOÁN – TIN HỌC",
        "school_year": prof.get("nam_hoc") or "2026 - 2027",
        "start_date": start_mon.isoformat(),
        "ics_mode": "allday",  # "allday" | "timed"
        "tkb_text": (
            "# Định dạng mỗi dòng: Thứ (2..7) | Buổi (Sáng/Chiều) | Tiết (1..5) | Lớp | Môn\n"
            "2 | Sáng | 1 | 8A1 | Toán\n"
            "2 | Sáng | 2 | 8A1 | Toán\n"
            "3 | Sáng | 3 | 8A2 | Toán\n"
            "4 | Sáng | 1 | 8A1 | Toán\n"
            "5 | Sáng | 2 | 8A2 | Toán\n"
            "6 | Sáng | 4 | 8A1 | Toán\n"
        ),
        "ppct_text": (
            "# Định dạng mỗi dòng: Lớp (hoặc Khối) | Môn | Tiết PPCT | Tên bài dạy\n"
            "8A1 | Toán | 1 | Bài 1. Đơn thức (Tiết 1)\n"
            "8A1 | Toán | 2 | Bài 1. Đơn thức (Tiết 2)\n"
            "8A1 | Toán | 3 | Bài 2. Đa thức (Tiết 1)\n"
            "8A1 | Toán | 4 | Bài 2. Đa thức (Tiết 2)\n"
            "8A2 | Toán | 1 | Bài 1. Đơn thức (Tiết 1)\n"
            "8A2 | Toán | 2 | Bài 1. Đơn thức (Tiết 2)\n"
        ),
        "holidays_text": (
            "# Mỗi dòng: YYYY-MM-DD (hoặc dd/mm/yyyy) | Lý do (hoặc khoảng: 2026-09-02..2026-09-03 | Nghỉ lễ)\n"
            "2026-09-02 | Nghỉ lễ Quốc khánh\n"
        ),
        "gmail_from": "",
        "gmail_app_password": "",
        "recipients": "",
    }


def load_lbg_config() -> dict[str, Any]:
    cfg = default_lbg_config()
    if LBG_CONFIG_PATH.is_file():
        try:
            saved = json.loads(LBG_CONFIG_PATH.read_text(encoding="utf-8"))
            if isinstance(saved, dict):
                cfg.update(saved)
        except (OSError, json.JSONDecodeError):
            pass
    return cfg


def save_lbg_config(cfg: dict[str, Any]) -> None:
    RUNTIME_DIR.mkdir(parents=True, exist_ok=True)
    LBG_CONFIG_PATH.write_text(
        json.dumps(cfg, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def _parse_date_any(raw: str) -> date | None:
    s = (raw or "").strip()
    if not s:
        return None
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%Y/%m/%d"):
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            continue
    return None


def parse_tkb_text(text: str) -> list[dict[str, Any]]:
    """Phân tích TKB dạng `Thứ | Buổi | Tiết | Lớp | Môn` (hỗ trợ cả Tab hoặc dấu phẩy)."""
    rows: list[dict[str, Any]] = []
    for raw in (text or "").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        sep = "|" if "|" in line else ("\t" if "\t" in line else ",")
        parts = [p.strip() for p in line.split(sep)]
        if len(parts) < 4:
            continue
        m_thu = re.search(r"([2-7])", parts[0])
        if not m_thu:
            continue
        thu = int(m_thu.group(1))
        if len(parts) >= 5:
            buoi = "Chiều" if "chi" in _norm_key(parts[1]) else "Sáng"
            m_tiet = re.search(r"(\d+)", parts[2])
            lop = parts[3]
            mon = parts[4]
        else:
            buoi = "Sáng"
            m_tiet = re.search(r"(\d+)", parts[1])
            lop = parts[2]
            mon = parts[3]
        if not m_tiet or not lop or not mon:
            continue
        rows.append({
            "thu": thu,
            "buoi": buoi,
            "tiet": int(m_tiet.group(1)),
            "lop": lop,
            "mon": mon,
        })
    rows.sort(key=lambda r: (r["thu"], 0 if r["buoi"] == "Sáng" else 1, r["tiet"]))
    return rows


def parse_ppct_text(text: str) -> dict[str, list[dict[str, str]]]:
    """Phân tích PPCT dạng `Lớp/Khối | Môn | Tiết PPCT | Tên bài dạy` -> dict[norm_key -> list]."""
    plans: dict[str, list[dict[str, str]]] = {}
    for raw in (text or "").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        sep = "|" if "|" in line else ("\t" if "\t" in line else ",")
        parts = [p.strip() for p in line.split(sep)]
        if len(parts) < 4:
            continue
        lop_or_grade, mon, tiet_ppct = parts[0], parts[1], parts[2]
        ten_bai = " | ".join(parts[3:]).strip()
        if not lop_or_grade or not mon or not ten_bai:
            continue
        key = f"{_norm_key(lop_or_grade)}|{_norm_key(mon)}"
        plans.setdefault(key, []).append({
            "tiet_ppct": tiet_ppct,
            "ten_bai": ten_bai,
        })
    return plans


def _lookup_ppct_plan(plans: dict[str, list[dict[str, str]]], lop: str, mon: str) -> list[dict[str, str]]:
    """Tìm PPCT theo đúng Lớp|Môn trước; nếu không có thì rơi về Khối (VD 8A1 -> 8 hoặc Khối 8)|Môn."""
    nl = _norm_key(lop)
    nm = _norm_key(mon)
    if f"{nl}|{nm}" in plans:
        return plans[f"{nl}|{nm}"]
    m_grade = re.search(r"(\d+)", nl)
    if m_grade:
        g = m_grade.group(1)
        for cand in (f"{g}|{nm}", f"khoi {g}|{nm}", f"lop {g}|{nm}", f"toan {g}|{nm}"):
            if cand in plans:
                return plans[cand]
    # Fallback theo môn duy nhất nếu chỉ nhập 1 bộ PPCT cho môn đó
    for k, v in plans.items():
        if k.endswith(f"|{nm}"):
            return v
    return []


def parse_holidays_text(text: str) -> dict[date, str]:
    """Trả về dict[date -> lý do nghỉ] (hỗ trợ cả khoảng `YYYY-MM-DD..YYYY-MM-DD`)."""
    hols: dict[date, str] = {}
    for raw in (text or "").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        sep = "|" if "|" in line else ("\t" if "\t" in line else ",")
        parts = [p.strip() for p in line.split(sep)]
        date_part = parts[0]
        reason = parts[1] if len(parts) >= 2 and parts[1] else "Nghỉ lễ / ngoại lệ"
        if ".." in date_part:
            a, b = date_part.split("..", 1)
            d1, d2 = _parse_date_any(a), _parse_date_any(b)
            if d1 and d2 and d1 <= d2:
                cur = d1
                while cur <= d2:
                    hols[cur] = reason
                    cur += timedelta(days=1)
        else:
            d = _parse_date_any(date_part)
            if d:
                hols[d] = reason
    return hols


def import_table_file_to_pipe_text(file_path: Path) -> tuple[bool, str]:
    """Đọc tệp .csv / .xlsx / .docx / .txt thành chuỗi phân cách ` | ` để nạp nhanh TKB hoặc PPCT."""
    if not file_path.is_file():
        return False, "Không tìm thấy tệp đã chọn."
    ext = file_path.suffix.lower()
    rows_out: list[str] = []
    try:
        if ext in {".txt", ".md"}:
            return True, file_path.read_text(encoding="utf-8", errors="replace").strip()
        if ext == ".csv":
            with file_path.open("r", encoding="utf-8-sig", errors="replace", newline="") as f:
                for row in csv.reader(f):
                    cleaned = [c.strip() for c in row]
                    if any(cleaned):
                        rows_out.append(" | ".join(cleaned))
            return True, "\n".join(rows_out)
        if ext == ".docx":
            from docx import Document
            doc = Document(str(file_path))
            for tbl in doc.tables:
                for row in tbl.rows:
                    vals = [re.sub(r"\s+", " ", c.text or "").strip() for c in row.cells]
                    if any(vals):
                        rows_out.append(" | ".join(vals))
            if not rows_out:
                for p in doc.paragraphs:
                    t = (p.text or "").strip()
                    if t:
                        rows_out.append(t)
            return True, "\n".join(rows_out)
        if ext == ".xlsx":
            rows_out = _read_xlsx_as_pipe_lines(file_path)
            return True, "\n".join(rows_out)
        return False, f"Chưa hỗ trợ định dạng {ext}."
    except Exception as exc:
        return False, f"Lỗi đọc tệp: {exc}"


def _read_xlsx_as_pipe_lines(path: Path) -> list[str]:
    """Đọc sheet đầu tiên của .xlsx không cần openpyxl."""
    with zipfile.ZipFile(path, "r") as zf:
        shared: list[str] = []
        if "xl/sharedStrings.xml" in zf.namelist():
            root_ss = ET.fromstring(zf.read("xl/sharedStrings.xml"))
            for si in root_ss.iter():
                if si.tag.endswith("}si") or si.tag == "si":
                    txt = "".join(t.text or "" for t in si.iter() if t.tag.endswith("}t") or t.tag == "t")
                    shared.append(txt)
        sheet_names = sorted(n for n in zf.namelist() if n.startswith("xl/worksheets/sheet") and n.endswith(".xml"))
        if not sheet_names:
            return []
        root_sh = ET.fromstring(zf.read(sheet_names[0]))
        lines: list[str] = []
        for row in root_sh.iter():
            if not (row.tag.endswith("}row") or row.tag == "row"):
                continue
            vals: list[str] = []
            for c in row:
                if not (c.tag.endswith("}c") or c.tag == "c"):
                    continue
                ctype = c.attrib.get("t", "")
                val = ""
                if ctype == "inlineStr":
                    val = "".join(t.text or "" for t in c.iter() if t.tag.endswith("}t") or t.tag == "t")
                else:
                    v_el = next((ch for ch in c if ch.tag.endswith("}v") or ch.tag == "v"), None)
                    if v_el is not None and v_el.text is not None:
                        if ctype == "s":
                            idx = int(v_el.text)
                            val = shared[idx] if 0 <= idx < len(shared) else ""
                        else:
                            val = v_el.text
                vals.append(re.sub(r"\s+", " ", val).strip())
            if any(vals):
                lines.append(" | ".join(vals))
        return lines


def generate_bao_giang_rows(
    start_date: date,
    date_from: date,
    date_to: date,
    tkb_rows: list[dict[str, Any]],
    ppct_plans: dict[str, list[dict[str, str]]],
    holidays: dict[date, str],
) -> list[dict[str, Any]]:
    """Sinh danh sách dòng Lịch báo giảng từ `start_date` đến `date_to`, lọc trả về trong `[date_from, date_to]`.

    Ngày nghỉ KHÔNG tiêu thụ tiết PPCT: con trỏ tiết của mỗi (Lớp, Môn) chỉ tăng vào ngày dạy thực tế.
    """
    if not tkb_rows or date_to < date_from:
        return []
    sim_start = min(start_date, date_from)
    # Chuẩn hóa về đầu tuần thứ 2 của start_date để tính số Tuần học
    week1_monday = start_date - timedelta(days=start_date.weekday())
    # Map thứ (2..7) -> các tiết TKB
    by_thu: dict[int, list[dict[str, Any]]] = {}
    for r in tkb_rows:
        by_thu.setdefault(int(r["thu"]), []).append(r)

    cursors: dict[str, int] = {}
    visible: list[dict[str, Any]] = []
    cur = sim_start
    while cur <= date_to:
        thu_vn = cur.weekday() + 2  # Mon=2..Sat=7, Sun=8
        slots = by_thu.get(thu_vn, [])
        if slots:
            week_no = ((cur - week1_monday).days // 7) + 1
            hol_reason = holidays.get(cur)
            for sl in slots:
                lop = sl["lop"]
                mon = sl["mon"]
                ckey = f"{_norm_key(lop)}|{_norm_key(mon)}"
                if hol_reason:
                    row_obj = {
                        "week": week_no,
                        "date": cur,
                        "date_str": cur.strftime("%d/%m/%Y"),
                        "thu_label": _WEEKDAY_VN.get(cur.weekday(), ""),
                        "buoi": sl["buoi"],
                        "tiet": sl["tiet"],
                        "lop": lop,
                        "mon": mon,
                        "tiet_ppct": "—",
                        "ten_bai": f"[NGHỈ] {hol_reason} (tự dồn tiết sang buổi sau)",
                        "ghi_chu": "Không tiêu thụ tiết PPCT",
                        "is_holiday": True,
                    }
                else:
                    idx = cursors.get(ckey, 0)
                    cursors[ckey] = idx + 1
                    plan = _lookup_ppct_plan(ppct_plans, lop, mon)
                    if idx < len(plan):
                        tiet_ppct = str(plan[idx].get("tiet_ppct") or (idx + 1))
                        ten_bai = str(plan[idx].get("ten_bai") or "")
                        ghi_chu = ""
                    else:
                        tiet_ppct = str(idx + 1)
                        ten_bai = f"(Chưa khai báo PPCT tiết {idx + 1} — {mon} {lop})"
                        ghi_chu = "Bổ sung PPCT"
                    row_obj = {
                        "week": week_no,
                        "date": cur,
                        "date_str": cur.strftime("%d/%m/%Y"),
                        "thu_label": _WEEKDAY_VN.get(cur.weekday(), ""),
                        "buoi": sl["buoi"],
                        "tiet": sl["tiet"],
                        "lop": lop,
                        "mon": mon,
                        "tiet_ppct": tiet_ppct,
                        "ten_bai": ten_bai,
                        "ghi_chu": ghi_chu,
                        "is_holiday": False,
                    }
                if date_from <= cur <= date_to:
                    visible.append(row_obj)
        cur += timedelta(days=1)
    return visible


def export_bao_giang_docx(
    rows: list[dict[str, Any]],
    out_path: Path,
    cfg: dict[str, Any],
    date_from: date,
    date_to: date,
) -> Path:
    from docx import Document
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement, parse_xml
    from docx.oxml.ns import nsdecls, qn
    from docx.shared import Cm, Pt, RGBColor

    doc = Document()
    sec = doc.sections[0]
    sec.top_margin = Cm(1.8)
    sec.bottom_margin = Cm(1.8)
    sec.left_margin = Cm(2.0)
    sec.right_margin = Cm(1.5)

    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(12)

    p_top = doc.add_paragraph()
    p_top.alignment = WD_ALIGN_PARAGRAPH.LEFT
    r_top = p_top.add_run(f"{cfg.get('school_name', 'TRƯỜNG THCS TRẦN PHÚ')} — {cfg.get('department_name', 'TỔ TOÁN – TIN HỌC')}")
    r_top.bold = True
    r_top.font.size = Pt(12)

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_title = p_title.add_run("LỊCH BÁO GIẢNG CÁ NHÂN")
    r_title.bold = True
    r_title.font.size = Pt(15)
    r_title.font.color.rgb = RGBColor(0x1E, 0x3A, 0x8A)

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.add_run(
        f"Giáo viên: {cfg.get('teacher_name', '')}  •  Năm học: {cfg.get('school_year', '')}  •  "
        f"Từ {date_from.strftime('%d/%m/%Y')} đến {date_to.strftime('%d/%m/%Y')}"
    ).italic = True

    headers = ["Tuần", "Thứ / Ngày", "Buổi", "Tiết", "Lớp", "Môn", "Tiết PPCT", "Tên bài dạy", "Ghi chú"]
    widths_cm = [1.2, 2.5, 1.4, 1.1, 1.3, 1.7, 1.5, 5.2, 1.6]
    tbl = doc.add_table(rows=1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.style = "Table Grid"

    hdr_cells = tbl.rows[0].cells
    for i, htxt in enumerate(headers):
        hdr_cells[i].width = Cm(widths_cm[i])
        shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="DBEAFE"/>')
        hdr_cells[i]._tc.get_or_add_tcPr().append(shading)
        p = hdr_cells[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(htxt)
        run.bold = True
        run.font.size = Pt(11)

    for r in rows:
        row_cells = tbl.add_row().cells
        vals = [
            f"T{r['week']}",
            f"{r['thu_label']}\n{r['date_str']}",
            r["buoi"],
            str(r["tiet"]),
            r["lop"],
            r["mon"],
            str(r["tiet_ppct"]),
            r["ten_bai"],
            r["ghi_chu"],
        ]
        for i, val in enumerate(vals):
            row_cells[i].width = Cm(widths_cm[i])
            if r.get("is_holiday"):
                shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="FEF2F2"/>')
                row_cells[i]._tc.get_or_add_tcPr().append(shading)
            p = row_cells[i].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if i in (7, 8) else WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(val)
            run.font.size = Pt(11)
            if r.get("is_holiday") and i == 7:
                run.font.color.rgb = RGBColor(0xB9, 0x1C, 0x1C)
                run.italic = True

        # Ngăn cắt ngang hàng khi sang trang
        trPr = tbl.rows[-1]._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:cantSplit"))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(out_path))
    return out_path


def export_bao_giang_csv(rows: list[dict[str, Any]], out_path: Path) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Tuần", "Thứ", "Ngày", "Buổi", "Tiết", "Lớp", "Môn", "Tiết PPCT", "Tên bài dạy", "Ghi chú"])
        for r in rows:
            w.writerow([
                r["week"], r["thu_label"], r["date_str"], r["buoi"], r["tiet"],
                r["lop"], r["mon"], r["tiet_ppct"], r["ten_bai"], r["ghi_chu"],
            ])
    return out_path


def build_bao_giang_ics(rows: list[dict[str, Any]], cfg: dict[str, Any], mode: str = "allday") -> str:
    """Tạo nội dung tệp .ics chuẩn RFC 5545 để nhập vào Google Calendar / iPhone Calendar."""
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//TroLyHoangThien//LichBaoGiang//VI",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
    ]
    stamp = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
    for idx, r in enumerate(rows, start=1):
        if r.get("is_holiday"):
            continue
        d: date = r["date"]
        uid = f"lbg-{d.strftime('%Y%m%d')}-{idx}@trolyhoangthien.local"
        summary = f"Tiết {r['tiet']} ({r['buoi']}) - {r['lop']} {r['mon']}: {r['ten_bai']}"
        desc = f"Tuần {r['week']} | Tiết PPCT: {r['tiet_ppct']} | GV: {cfg.get('teacher_name', '')}"
        lines.append("BEGIN:VEVENT")
        lines.append(f"UID:{uid}")
        lines.append(f"DTSTAMP:{stamp}")
        if mode == "timed":
            st, en = _PERIOD_TIMES.get((r["buoi"].lower(), int(r["tiet"])), ("070000", "074500"))
            lines.append(f"DTSTART;TZID=Asia/Ho_Chi_Minh:{d.strftime('%Y%m%d')}T{st}")
            lines.append(f"DTEND;TZID=Asia/Ho_Chi_Minh:{d.strftime('%Y%m%d')}T{en}")
        else:
            lines.append(f"DTSTART;VALUE=DATE:{d.strftime('%Y%m%d')}")
            lines.append(f"DTEND;VALUE=DATE:{(d + timedelta(days=1)).strftime('%Y%m%d')}")
        lines.append(f"SUMMARY:{summary.replace(',', ' ').replace(';', ' ')}")
        lines.append(f"DESCRIPTION:{desc.replace(',', ' ').replace(';', ' ')}")
        lines.append("END:VEVENT")
    lines.append("END:VCALENDAR")
    return "\r\n".join(lines) + "\r\n"


def build_bao_giang_email_html(
    rows: list[dict[str, Any]],
    cfg: dict[str, Any],
    date_from: date,
    date_to: date,
) -> str:
    trs: list[str] = []
    for r in rows:
        bg = "#fef2f2" if r.get("is_holiday") else "#ffffff"
        trs.append(
            f"<tr style='background:{bg};'>"
            f"<td style='padding:6px 8px;border:1px solid #cbd5e1;text-align:center;'>T{r['week']}</td>"
            f"<td style='padding:6px 8px;border:1px solid #cbd5e1;text-align:center;'>{html.escape(r['thu_label'])}<br>{html.escape(r['date_str'])}</td>"
            f"<td style='padding:6px 8px;border:1px solid #cbd5e1;text-align:center;'>{html.escape(r['buoi'])} - T{r['tiet']}</td>"
            f"<td style='padding:6px 8px;border:1px solid #cbd5e1;text-align:center;font-weight:600;'>{html.escape(r['lop'])}</td>"
            f"<td style='padding:6px 8px;border:1px solid #cbd5e1;text-align:center;'>{html.escape(r['mon'])}</td>"
            f"<td style='padding:6px 8px;border:1px solid #cbd5e1;text-align:center;'>{html.escape(str(r['tiet_ppct']))}</td>"
            f"<td style='padding:6px 8px;border:1px solid #cbd5e1;'>{html.escape(r['ten_bai'])}</td>"
            f"</tr>"
        )
    return (
        "<div style='font-family:Segoe UI,Arial,sans-serif;font-size:14px;color:#0f172a;'>"
        f"<h2 style='color:#1e3a8a;margin-bottom:4px;'>LỊCH BÁO GIẢNG CÁ NHÂN</h2>"
        f"<p style='margin-top:0;color:#475569;'>Giáo viên: <b>{html.escape(cfg.get('teacher_name', ''))}</b> • "
        f"{html.escape(cfg.get('school_name', ''))} • Từ <b>{date_from.strftime('%d/%m/%Y')}</b> đến <b>{date_to.strftime('%d/%m/%Y')}</b></p>"
        "<table style='border-collapse:collapse;width:100%;font-size:13px;'>"
        "<thead><tr style='background:#dbeafe;color:#1e3a8a;'>"
        "<th style='padding:7px;border:1px solid #93c5fd;'>Tuần</th>"
        "<th style='padding:7px;border:1px solid #93c5fd;'>Thứ / Ngày</th>"
        "<th style='padding:7px;border:1px solid #93c5fd;'>Buổi / Tiết</th>"
        "<th style='padding:7px;border:1px solid #93c5fd;'>Lớp</th>"
        "<th style='padding:7px;border:1px solid #93c5fd;'>Môn</th>"
        "<th style='padding:7px;border:1px solid #93c5fd;'>PPCT</th>"
        "<th style='padding:7px;border:1px solid #93c5fd;'>Tên bài dạy</th>"
        "</tr></thead>"
        f"<tbody>{''.join(trs)}</tbody></table>"
        "<p style='color:#64748b;font-size:12px;margin-top:12px;'>Tệp Word (.docx) và Lịch Google Calendar (.ics) được đính kèm trong email này.</p>"
        "</div>"
    )


def send_bao_giang_email(
    gmail_from: str,
    gmail_app_password: str,
    recipients_raw: str,
    subject: str,
    plain_body: str,
    html_body: str,
    docx_path: Path | None = None,
    ics_text: str = "",
) -> tuple[bool, str]:
    """Gửi email trực tiếp qua Gmail SMTP SSL (smtp.gmail.com:465) giống hệt api/baogiang_mail.php."""
    sender = (gmail_from or "").strip()
    app_pw = re.sub(r"\s+", "", gmail_app_password or "")
    recips = [e.strip() for e in re.split(r"[;,\s]+", recipients_raw or "") if "@" in e]
    if not sender or "@" not in sender:
        return False, "Chưa nhập địa chỉ Gmail gửi hợp lệ."
    if len(app_pw) < 16:
        return False, "Gmail App Password phải đủ 16 ký tự (lấy tại Google Account → Bảo mật → Mật khẩu ứng dụng)."
    if not recips:
        recips = [sender]

    msg = MIMEMultipart("mixed")
    msg["From"] = sender
    msg["To"] = ", ".join(recips)
    msg["Subject"] = str(Header(subject, "utf-8"))

    alt = MIMEMultipart("alternative")
    alt.attach(MIMEText(plain_body, "plain", "utf-8"))
    alt.attach(MIMEText(html_body, "html", "utf-8"))
    msg.attach(alt)

    if docx_path is not None and docx_path.is_file():
        part = MIMEApplication(
            docx_path.read_bytes(),
            _subtype="vnd.openxmlformats-officedocument.wordprocessingml.document",
        )
        part.add_header("Content-Disposition", "attachment", filename=docx_path.name)
        msg.attach(part)

    if ics_text.strip():
        ics_part = MIMEText(ics_text, "calendar", "utf-8")
        ics_part.add_header("Content-Disposition", "attachment", filename="lich_bao_giang.ics")
        msg.attach(ics_part)

    try:
        ctx = ssl.create_default_context()
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=25, context=ctx) as server:
            server.login(sender, app_pw)
            server.sendmail(sender, recips, msg.as_string())
        return True, f"Đã gửi Lịch báo giảng thành công tới: {', '.join(recips)}"
    except smtplib.SMTPAuthenticationError:
        return False, "Gmail từ chối xác thực. Vui lòng kiểm tra lại Gmail và App Password 16 ký tự (không phải mật khẩu đăng nhập thường)."
    except Exception as exc:
        return False, f"Lỗi gửi email qua Gmail SMTP: {exc}"
