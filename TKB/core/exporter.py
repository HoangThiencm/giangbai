"""Bộ xuất ấn phẩm Thời khóa biểu ra Excel (.xlsx) và Word (.docx) chuẩn mẫu in ấn nhà trường.

Quy chuẩn thể hiện:
- Không ghi nhãn điểm chính / điểm phụ ([ĐC], [ĐP]) vào ô lịch.
- Lịch Giáo viên ghi gọn `Môn - Lớp` (VD: `Toán - 93`, `SHL`), không ghi chữ `Lớp 93`.
- TKB Toàn trường xuất 2 trang riêng biệt (BUỔI SÁNG + BUỔI CHIỀU) đúng mẫu bảng tin; tự động chuyển khổ A3 ngang khi > 14 lớp (<= 14 lớp dùng A4 ngang).
- TKB từng Lớp & từng Giáo viên xuất 1 phiếu/trang A4 ngang chuẩn mẫu.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from docx import Document
from docx.enum.section import WD_ORIENT, WD_SECTION_START
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls
from docx.shared import Cm, Pt, RGBColor
import xlsxwriter

from core.models import (
    DAY_LABELS,
    SESSION_LABELS,
    ClassInfo,
    ScheduledLesson,
    Teacher,
    TkbProject,
)

_MAROON = (153, 27, 27)   # #991B1B
_NAVY = (30, 58, 138)     # #1E3A8A
_BLACK = (15, 23, 42)     # #0F172A


def _extract_batch_number(batch_name: str) -> str:
    """Rút gọn số đợt: VD 'Học kỳ I - Số 16 (2 Điểm trường)' -> 'Số 16'."""
    m = re.search(r"(?:Số|Đợt)\s*(\d+)", batch_name or "", flags=re.IGNORECASE)
    if m:
        return f"Số {m.group(1)}"
    return (batch_name or "Số 1").strip()


def _format_effective_vn(eff: str) -> str:
    s = (eff or "").strip()
    if not s:
        return ""
    m = re.match(r"^(\d{1,2})[/\-](\d{1,2})[/\-](\d{4})$", s)
    if m:
        return f"Thực hiện từ ngày {int(m.group(1)):02d} tháng {int(m.group(2)):02d} năm {m.group(3)}"
    return f"Thực hiện từ ngày {s}"


def _gvcn_full_name(cls: ClassInfo, t_map: dict[str, Teacher]) -> str:
    # Nếu ghi chú lớp có 'GVCN: Họ Tên Đầy Đủ' thì ưu tiên dùng họ tên đầy đủ
    m = re.search(r"GVCN:\s*(.+)", cls.note or "")
    if m and m.group(1).strip():
        return m.group(1).strip()
    gvcn = t_map.get(cls.homeroom_teacher_id)
    if gvcn:
        if gvcn.note and len(gvcn.note.split()) >= 2 and "khóa" not in gvcn.note.lower():
            return gvcn.note.strip()
        return gvcn.name
    return ""


def _gvcn_short_name(cls: ClassInfo, t_map: dict[str, Teacher]) -> str:
    gvcn = t_map.get(cls.homeroom_teacher_id)
    if gvcn:
        return gvcn.display_short()
    full = _gvcn_full_name(cls, t_map)
    return full.split()[-1] if full else ""


def _sorted_classes(project: TkbProject) -> list[ClassInfo]:
    return sorted(
        project.classes,
        key=lambda c: (int(c.grade) if c.grade.isdigit() else 99, c.name),
    )


def _session_period_slots_5(grid, sess: str) -> list[tuple[int, int | None]]:
    """Ánh xạ 5 hàng tiết chuẩn (1..5) -> period thực tế trong TimeGrid.
    VD: Sáng 1..5 -> [(1,1),(2,2),(3,3),(4,4),(5,5)].
    Chiều 2..4 -> [(1,None),(2,2),(3,3),(4,4),(5,None)] (khớp đúng 5 hàng chiều mẫu Word!).
    Chiều 6..10 -> [(1,6),(2,7),(3,8),(4,9),(5,10)].
    Chiều 7..10 -> [(1,None),(2,7),(3,8),(4,9),(5,10)].
    """
    plist = grid.session_periods(sess)
    if not plist:
        return [(i, None) for i in range(1, 6)]
    if sess == "morning":
        if max(plist) <= 5 and min(plist) >= 1:
            return [(i, i if i in plist else None) for i in range(1, 6)]
        return [(idx + 1, p) for idx, p in enumerate(plist)]
    # Afternoon
    if max(plist) <= 5 and min(plist) >= 1:
        return [(i, i if i in plist else None) for i in range(1, 6)]
    if min(plist) >= 6 and max(plist) <= 10:
        return [(i, (i + 5) if (i + 5) in plist else None) for i in range(1, 6)]
    return [(idx + 1, p) for idx, p in enumerate(plist)]


def _lesson_text_for_class(ls: ScheduledLesson | None, t_map: dict[str, Teacher]) -> str:
    if not ls:
        return ""
    if ls.is_fixed:
        return ls.label or ls.subject
    t = t_map.get(ls.teacher_id)
    t_name = t.display_short() if t else ""
    return f"{ls.subject} - {t_name}" if t_name else ls.subject


def _lesson_text_for_teacher(ls: ScheduledLesson | None, cls_map: dict[str, ClassInfo]) -> str:
    if not ls:
        return ""
    if ls.is_fixed:
        return ls.label or ls.subject
    c = cls_map.get(ls.class_id)
    cname = c.name if c else ""
    return f"{ls.subject} - {cname}" if cname else ls.subject


# ---------------------------------------------------------------------------
# 1. Xuất Excel (.xlsx): Sáng + Chiều chuẩn mẫu A3/A4 + Theo Lớp + Theo GV + Thống kê
# ---------------------------------------------------------------------------

def export_excel(project: TkbProject, file_path: str | Path) -> Path:
    if not project.result:
        raise ValueError("Chưa có kết quả Thời khóa biểu để xuất.")
    p = Path(file_path)
    p.parent.mkdir(parents=True, exist_ok=True)

    wb = xlsxwriter.Workbook(str(p))
    wb.set_properties({"title": f"TKB - {project.school.school_name}", "author": "Ứng dụng Xếp TKB"})

    font = "Times New Roman"
    lessons = project.result.lessons
    cls_map = project.class_map()
    t_map = project.teacher_map()
    grid = project.school.time_grid
    classes_sorted = _sorted_classes(project)
    use_a3 = len(classes_sorted) > 14
    batch_short = _extract_batch_number(project.school.batch_name)
    sem_txt = getattr(project.school, "semester", "Học kỳ I") or "Học kỳ I"
    eff_vn = _format_effective_vn(project.school.effective_date)

    by_cls_slot: dict[tuple[str, str, str, int], ScheduledLesson] = {}
    by_teacher_slot: dict[tuple[str, str, str, int], list[ScheduledLesson]] = {}
    by_room_slot: dict[tuple[str, str, str, int], list[ScheduledLesson]] = {}
    for ls in lessons:
        by_cls_slot[(ls.class_id, ls.day, ls.session, ls.period)] = ls
        if ls.teacher_id:
            by_teacher_slot.setdefault((ls.teacher_id, ls.day, ls.session, ls.period), []).append(ls)
        if ls.room and not ls.is_fixed:
            by_room_slot.setdefault((ls.room, ls.day, ls.session, ls.period), []).append(ls)

    # Formats chuẩn mẫu bảng tin đỏ nâu + xanh navy
    fmt_school_l = wb.add_format({"font_name": font, "font_size": 10, "bold": True, "font_color": "#991B1B", "align": "left", "valign": "vcenter"})
    fmt_m_title = wb.add_format({"font_name": font, "font_size": 16, "bold": True, "font_color": "#991B1B", "align": "center", "valign": "vcenter"})
    fmt_m_sess = wb.add_format({"font_name": font, "font_size": 12, "bold": True, "font_color": "#991B1B", "align": "center", "valign": "vcenter"})
    fmt_m_eff = wb.add_format({"font_name": font, "font_size": 10, "bold": True, "italic": True, "underline": 1, "font_color": "#991B1B", "align": "center", "valign": "vcenter"})
    fmt_m_hdr = wb.add_format({"font_name": font, "font_size": 8.5, "bold": True, "font_color": "#991B1B", "align": "center", "valign": "vcenter", "border": 1, "text_wrap": True})
    fmt_m_day = wb.add_format({"font_name": font, "font_size": 13, "bold": True, "font_color": "#991B1B", "align": "center", "valign": "vcenter", "border": 1})
    fmt_m_per = wb.add_format({"font_name": font, "font_size": 8.5, "font_color": "#991B1B", "align": "center", "valign": "vcenter", "top": 4, "bottom": 4, "left": 1, "right": 1})
    fmt_m_per_last = wb.add_format({"font_name": font, "font_size": 8.5, "font_color": "#991B1B", "align": "center", "valign": "vcenter", "top": 4, "bottom": 1, "left": 1, "right": 1})
    fmt_m_cell = wb.add_format({"font_name": font, "font_size": 8.0, "font_color": "#1E3A8A", "align": "center", "valign": "vcenter", "top": 4, "bottom": 4, "left": 1, "right": 1, "text_wrap": True})
    fmt_m_cell_last = wb.add_format({"font_name": font, "font_size": 8.0, "font_color": "#1E3A8A", "align": "center", "valign": "vcenter", "top": 4, "bottom": 1, "left": 1, "right": 1, "text_wrap": True})
    fmt_m_fixed = wb.add_format({"font_name": font, "font_size": 8.0, "bold": True, "font_color": "#0F172A", "align": "center", "valign": "vcenter", "top": 4, "bottom": 4, "left": 1, "right": 1})

    fmt_hdr = wb.add_format({"font_name": font, "font_size": 11, "bold": True, "align": "center", "valign": "vcenter", "border": 1, "bg_color": "#F1F5F9"})
    fmt_section = wb.add_format({"font_name": font, "font_size": 12, "bold": True, "align": "left", "valign": "vcenter", "bg_color": "#F1F5F9", "border": 1})
    fmt_cell_c = wb.add_format({"font_name": font, "font_size": 10.5, "align": "center", "valign": "vcenter", "border": 1, "text_wrap": True})
    fmt_cell_b = wb.add_format({"font_name": font, "font_size": 10.5, "bold": True, "align": "center", "valign": "vcenter", "border": 1, "text_wrap": True})
    fmt_cell_l = wb.add_format({"font_name": font, "font_size": 10.5, "align": "left", "valign": "vcenter", "border": 1, "text_wrap": True})

    days_6 = ["T2", "T3", "T4", "T5", "T6", "T7"]

    # ===== SHEET 1 & 2: TKB TOÀN TRƯỜNG BUỔI SÁNG & BUỔI CHIỀU (CHUẨN MẪU A3/A4) =====
    for sess_key, sheet_name, sess_title in [
        ("morning", "TKB_ToanTruong_Sang", "BUỔI SÁNG"),
        ("afternoon", "TKB_ToanTruong_Chieu", "BUỔI CHIỀU"),
    ]:
        ws = wb.add_worksheet(sheet_name)
        ws.set_landscape()
        ws.set_paper(8 if use_a3 else 9)  # 8 = A3, 9 = A4
        ws.fit_to_pages(1, 1)
        ws.set_margins(left=0.25, right=0.25, top=0.3, bottom=0.3)

        last_col = max(3, 1 + len(classes_sorted))
        ws.merge_range(0, 0, 0, min(4, last_col), project.school.school_name, fmt_school_l)
        ws.merge_range(1, 0, 1, min(4, last_col), f"Năm học {project.school.school_year}", fmt_school_l)
        ws.merge_range(2, 0, 2, min(4, last_col), sem_txt, fmt_school_l)

        title_start = min(5, last_col) if last_col >= 6 else 0
        ws.merge_range(0, title_start, 0, last_col, f"THỜI KHOÁ BIỂU {batch_short.lower()}", fmt_m_title)
        ws.merge_range(1, title_start, 1, last_col, sess_title, fmt_m_sess)
        if eff_vn:
            ws.merge_range(2, title_start, 2, last_col, eff_vn, fmt_m_eff)
        ws.set_row(0, 22)
        ws.set_row(1, 18)
        ws.set_row(2, 16)

        ws.write(3, 0, "THỨ", fmt_m_hdr)
        ws.write(3, 1, "TIẾT", fmt_m_hdr)
        ws.set_column(0, 0, 4.5)
        ws.set_column(1, 1, 4.2)
        for ci, cls in enumerate(classes_sorted):
            col = 2 + ci
            gv_s = _gvcn_short_name(cls, t_map)
            hdr_lbl = f"{cls.name}\n({gv_s})" if gv_s else cls.name
            ws.write(3, col, hdr_lbl, fmt_m_hdr)
            ws.set_column(col, col, 10.5)
        ws.set_row(3, 28)

        slots_5 = _session_period_slots_5(grid, sess_key)
        r_cur = 4
        for d_num, day in enumerate(days_6, start=2):
            day_start = r_cur
            for idx_p, (disp_p, actual_p) in enumerate(slots_5):
                is_last = idx_p == len(slots_5) - 1
                ws.write(r_cur, 1, disp_p, fmt_m_per_last if is_last else fmt_m_per)
                ws.set_row(r_cur, 15.5)
                for ci, cls in enumerate(classes_sorted):
                    col = 2 + ci
                    ls = by_cls_slot.get((cls.id, day, sess_key, actual_p)) if actual_p is not None else None
                    txt = _lesson_text_for_class(ls, t_map)
                    if ls and ls.is_fixed:
                        ws.write(r_cur, col, txt, fmt_m_fixed)
                    else:
                        ws.write(r_cur, col, txt, fmt_m_cell_last if is_last else fmt_m_cell)
                r_cur += 1
            ws.merge_range(day_start, 0, r_cur - 1, 0, d_num, fmt_m_day)
        ws.freeze_panes(4, 2)

    # ===== SHEET 3: TKB THEO TỪNG LỚP =====
    ws_cls = wb.add_worksheet("TKB_TheoLop")
    ws_cls.set_landscape()
    ws_cls.set_paper(9)  # A4
    ws_cls.fit_to_pages(1, 0)
    ws_cls.set_column(0, 0, 8)
    for di in range(len(days_6)):
        ws_cls.set_column(1 + di, 1 + di, 18)
    r2 = 0
    for cls in classes_sorted:
        gvcn_full = _gvcn_full_name(cls, t_map)
        ws_cls.merge_range(r2, 0, r2, len(days_6), f"THỜI KHOÁ BIỂU LỚP {cls.name}  |  GVCN: {gvcn_full or '—'}  |  {batch_short}", fmt_section)
        ws_cls.set_row(r2, 22)
        r2 += 1
        for sess_key, sess_lbl in (("morning", "Buổi sáng"), ("afternoon", "Buổi chiều")):
            ws_cls.write(r2, 0, sess_lbl, fmt_hdr)
            for di, d in enumerate(days_6):
                ws_cls.write(r2, 1 + di, DAY_LABELS.get(d, d).upper(), fmt_hdr)
            ws_cls.set_row(r2, 19)
            r2 += 1
            for disp_p, actual_p in _session_period_slots_5(grid, sess_key):
                ws_cls.write(r2, 0, disp_p, fmt_cell_b)
                ws_cls.set_row(r2, 20)
                for di, d in enumerate(days_6):
                    ls = by_cls_slot.get((cls.id, d, sess_key, actual_p)) if actual_p is not None else None
                    txt = _lesson_text_for_class(ls, t_map)
                    ws_cls.write(r2, 1 + di, txt, fmt_cell_b if (ls and ls.is_fixed) else fmt_cell_c)
                r2 += 1
        r2 += 1

    # ===== SHEET 4: TKB THEO TỪNG GIÁO VIÊN (DẠNG `Toán - 93`, KHÔNG GHI `Lớp`, KHÔNG `[ĐC]`) =====
    ws_gv = wb.add_worksheet("TKB_TheoGiaoVien")
    ws_gv.set_landscape()
    ws_gv.set_paper(9)  # A4
    ws_gv.fit_to_pages(1, 0)
    ws_gv.set_column(0, 0, 8)
    for di in range(len(days_6)):
        ws_gv.set_column(1 + di, 1 + di, 18)
    r3 = 0
    for teacher in sorted(project.teachers, key=lambda t: t.name):
        t_lessons = [ls for ls in lessons if ls.teacher_id == teacher.id]
        if not t_lessons:
            continue
        reg_cnt = sum(1 for x in t_lessons if not x.is_fixed)
        ws_gv.merge_range(r3, 0, r3, len(days_6), f"THỜI KHOÁ BIỂU — Giáo viên {teacher.name}  |  Tổng: {reg_cnt} tiết/tuần  |  {batch_short}", fmt_section)
        ws_gv.set_row(r3, 22)
        r3 += 1
        for sess_key, sess_lbl in (("morning", "Buổi sáng"), ("afternoon", "Buổi chiều")):
            ws_gv.write(r3, 0, sess_lbl, fmt_hdr)
            for di, d in enumerate(days_6):
                ws_gv.write(r3, 1 + di, DAY_LABELS.get(d, d).upper(), fmt_hdr)
            ws_gv.set_row(r3, 19)
            r3 += 1
            for disp_p, actual_p in _session_period_slots_5(grid, sess_key):
                ws_gv.write(r3, 0, disp_p, fmt_cell_b)
                ws_gv.set_row(r3, 20)
                for di, d in enumerate(days_6):
                    items = by_teacher_slot.get((teacher.id, d, sess_key, actual_p), []) if actual_p is not None else []
                    ls = items[0] if items else None
                    txt = _lesson_text_for_teacher(ls, cls_map)
                    ws_gv.write(r3, 1 + di, txt, fmt_cell_b if (ls and ls.is_fixed) else fmt_cell_c)
                r3 += 1
        r3 += 1

    # ===== SHEET 5: BÁO CÁO CHẤT LƯỢNG =====
    ws4 = wb.add_worksheet("BaoCao_ChatLuong")
    ws4.set_column(0, 0, 32)
    ws4.set_column(1, 1, 24)
    a = project.result.audit
    ws4.merge_range(0, 0, 0, 1, "BÁO CÁO CHẤT LƯỢNG THỜI KHÓA BIỂU", fmt_section)
    for idx_r, (k, v) in enumerate([
        ("Điểm chất lượng tổng thể", f"{a.score} / 100"),
        ("Tỉ lệ xếp đủ tiết", f"{project.result.placed_periods} / {project.result.total_required_periods} tiết ({project.result.status})"),
        ("Vi phạm ràng buộc cứng", str(a.hard_violations)),
        ("Số tiết lủng của lớp", str(a.class_holes)),
        ("Số lỗ trống của giáo viên", str(a.teacher_gaps)),
        ("Số buổi mồ côi 1 tiết GV", str(a.teacher_orphans)),
    ], start=1):
        ws4.write(idx_r, 0, k, fmt_hdr)
        ws4.write(idx_r, 1, v, fmt_cell_l)

    wb.close()
    return p


# ---------------------------------------------------------------------------
# 2. Hỗ trợ định dạng Word (.docx)
# ---------------------------------------------------------------------------

def _set_table_borders(table: Any, color: str = "000000", sz: str = "4", inside_h_val: str = "single", inside_h_sz: str = "4") -> None:
    tbl_pr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="{inside_h_val}" w:sz="{inside_h_sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'</w:tblBorders>'
    )
    tbl_pr.append(borders)


def _set_table_no_borders(table: Any) -> None:
    tbl_pr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="none"/><w:left w:val="none"/><w:bottom w:val="none"/>'
        '<w:right w:val="none"/><w:insideH w:val="none"/><w:insideV w:val="none"/>'
        '</w:tblBorders>'
    )
    tbl_pr.append(borders)


def _set_cell_bottom_solid(cell: Any, color: str = "000000", sz: str = "6") -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_borders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'<w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'</w:tcBorders>'
    )
    tc_pr.append(tc_borders)


def _set_cell_margins(table: Any, top: int = 20, bottom: int = 20, left: int = 35, right: int = 35) -> None:
    tbl_pr = table._tbl.tblPr
    mar = parse_xml(
        f'<w:tblCellMar {nsdecls("w")}>'
        f'<w:top w:w="{top}" w:type="dxa"/>'
        f'<w:bottom w:w="{bottom}" w:type="dxa"/>'
        f'<w:left w:w="{left}" w:type="dxa"/>'
        f'<w:right w:w="{right}" w:type="dxa"/>'
        f'</w:tblCellMar>'
    )
    tbl_pr.append(mar)


def _write_cell(
    cell: Any,
    text: str,
    bold: bool = False,
    italic: bool = False,
    underline: bool = False,
    size: float = 10.0,
    align: Any = WD_ALIGN_PARAGRAPH.CENTER,
    color_rgb: tuple[int, int, int] = _BLACK,
) -> None:
    cell.text = ""
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    p = cell.paragraphs[0]
    p.alignment = align
    p.paragraph_format.space_before = Pt(0.5)
    p.paragraph_format.space_after = Pt(0.5)
    p.paragraph_format.line_spacing = 1.0
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    run.underline = underline
    run.font.color.rgb = RGBColor(*color_rgb)


def _configure_section(sec, use_a3: bool = False) -> None:
    sec.orientation = WD_ORIENT.LANDSCAPE
    if use_a3:
        sec.page_width, sec.page_height = Cm(42.0), Cm(29.7)
        sec.top_margin = Cm(0.7)
        sec.bottom_margin = Cm(0.7)
        sec.left_margin = Cm(0.7)
        sec.right_margin = Cm(0.7)
    else:
        sec.page_width, sec.page_height = Cm(29.7), Cm(21.0)
        sec.top_margin = Cm(1.0)
        sec.bottom_margin = Cm(1.0)
        sec.left_margin = Cm(1.1)
        sec.right_margin = Cm(1.1)


def _add_divider_line(doc: Document) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(4)
    p_pr = p._p.get_or_add_pPr()
    p_bdr = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="6" w:space="1" w:color="334155"/></w:pBdr>')
    p_pr.append(p_bdr)


def _add_master_session_page(
    doc: Document,
    project: TkbProject,
    sess_key: str,
    sess_title: str,
    classes_sorted: list[ClassInfo],
    by_cls_slot: dict[tuple[str, str, str, int], ScheduledLesson],
    t_map: dict[str, Teacher],
    use_a3: bool,
) -> None:
    """Vẽ 1 trang TKB Toàn trường chuẩn mẫu (BUỔI SÁNG hoặc BUỔI CHIỀU) trên A3 hoặc A4 ngang."""
    grid = project.school.time_grid
    batch_short = _extract_batch_number(project.school.batch_name)
    sem_txt = getattr(project.school, "semester", "Học kỳ I") or "Học kỳ I"
    eff_vn = _format_effective_vn(project.school.effective_date)
    days_6 = ["T2", "T3", "T4", "T5", "T6", "T7"]

    # Header 3 cột không viền giống hệt ảnh mẫu
    htbl = doc.add_table(rows=1, cols=3)
    _set_table_no_borders(htbl)
    _set_cell_margins(htbl, top=0, bottom=20, left=20, right=20)
    c0, c1, c2 = htbl.rows[0].cells
    _write_cell(
        c0,
        f"{project.school.school_name}\nNăm học {project.school.school_year}\n{sem_txt}",
        bold=True, size=10 if use_a3 else 9.5, align=WD_ALIGN_PARAGRAPH.LEFT, color_rgb=_MAROON,
    )
    c1.text = ""
    c1.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    p1 = c1.paragraphs[0]
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p1.paragraph_format.space_after = Pt(1)
    r_main = p1.add_run(f"THỜI KHOÁ BIỂU {batch_short.lower()}")
    r_main.bold = True
    r_main.font.name = "Times New Roman"
    r_main.font.size = Pt(16 if use_a3 else 14)
    r_main.font.color.rgb = RGBColor(*_MAROON)

    p2 = c1.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p2.paragraph_format.space_after = Pt(1)
    r_s = p2.add_run(sess_title)
    r_s.bold = True
    r_s.font.name = "Times New Roman"
    r_s.font.size = Pt(12 if use_a3 else 11)
    r_s.font.color.rgb = RGBColor(*_MAROON)

    if eff_vn:
        p3 = c1.add_paragraph()
        p3.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p3.paragraph_format.space_after = Pt(2)
        r_e = p3.add_run(eff_vn)
        r_e.bold = True
        r_e.underline = True
        r_e.font.name = "Times New Roman"
        r_e.font.size = Pt(10 if use_a3 else 9)
        r_e.font.color.rgb = RGBColor(*_MAROON)
    _write_cell(c2, "", size=9)

    slots_5 = _session_period_slots_5(grid, sess_key)
    total_rows = 1 + len(days_6) * len(slots_5)
    tbl = doc.add_table(rows=total_rows, cols=2 + len(classes_sorted))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    _set_table_borders(tbl, color="334155", sz="6", inside_h_val="dotted", inside_h_sz="4")
    _set_cell_margins(tbl, top=14, bottom=14, left=18, right=18)

    # Cỡ chữ tự co theo số lớp
    n_cls = len(classes_sorted)
    hdr_pt = 7.5 if n_cls > 18 else (8.5 if n_cls > 12 else 9.5)
    cell_pt = 6.8 if n_cls > 22 else (7.5 if n_cls > 16 else 8.8)

    # Hàng tiêu đề: THỨ | TIẾT | 61\n(Nguyệt) | ...
    _write_cell(tbl.rows[0].cells[0], "THỨ", bold=True, size=hdr_pt, color_rgb=_MAROON)
    _write_cell(tbl.rows[0].cells[1], "TIẾT", bold=True, size=hdr_pt, color_rgb=_MAROON)
    _set_cell_bottom_solid(tbl.rows[0].cells[0], color="000000", sz="8")
    _set_cell_bottom_solid(tbl.rows[0].cells[1], color="000000", sz="8")
    for ci, cls in enumerate(classes_sorted):
        gv_s = _gvcn_short_name(cls, t_map)
        hdr_lbl = f"{cls.name}\n({gv_s})" if gv_s else cls.name
        cell = tbl.rows[0].cells[2 + ci]
        _write_cell(cell, hdr_lbl, bold=True, size=hdr_pt, color_rgb=_MAROON)
        _set_cell_bottom_solid(cell, color="000000", sz="8")

    # Điền dữ liệu từng thứ (gộp dọc cột THỨ)
    r_cur = 1
    for d_num, day in enumerate(days_6, start=2):
        day_start = r_cur
        for idx_p, (disp_p, actual_p) in enumerate(slots_5):
            is_last = idx_p == len(slots_5) - 1
            rc = tbl.rows[r_cur].cells
            _write_cell(rc[1], str(disp_p), bold=False, size=hdr_pt, color_rgb=_MAROON)
            if is_last:
                _set_cell_bottom_solid(rc[1], color="000000", sz="6")
            for ci, cls in enumerate(classes_sorted):
                ls = by_cls_slot.get((cls.id, day, sess_key, actual_p)) if actual_p is not None else None
                txt = _lesson_text_for_class(ls, t_map)
                cell = rc[2 + ci]
                _write_cell(
                    cell,
                    txt,
                    bold=bool(ls and ls.is_fixed),
                    size=cell_pt,
                    color_rgb=_BLACK if (ls and ls.is_fixed) else _NAVY,
                )
                if is_last:
                    _set_cell_bottom_solid(cell, color="000000", sz="6")
            r_cur += 1
        # Gộp dọc cột THỨ
        top_c = tbl.rows[day_start].cells[0]
        bot_c = tbl.rows[r_cur - 1].cells[0]
        top_c.merge(bot_c)
        _write_cell(top_c, str(d_num), bold=True, size=12 if use_a3 else 11, color_rgb=_MAROON)
        _set_cell_bottom_solid(top_c, color="000000", sz="6")


def _add_single_card_page(
    doc: Document,
    project: TkbProject,
    center_subject_title: str,
    right_bottom_line: str,
    grid,
    cell_text_fn,
) -> None:
    """Vẽ 1 phiếu TKB A4 ngang chuẩn mẫu (dùng chung cho 1 Lớp hoặc 1 Giáo viên)."""
    batch_short = _extract_batch_number(project.school.batch_name)
    sem_txt = getattr(project.school, "semester", "Học kỳ I") or "Học kỳ I"
    eff_vn = _format_effective_vn(project.school.effective_date)
    days_6 = ["T2", "T3", "T4", "T5", "T6", "T7"]

    # Khung tiêu đề 3 ô giống hệt mẫu TKB_GV & TKB_Lop
    htbl = doc.add_table(rows=1, cols=3)
    htbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    _set_table_borders(htbl, color="000000", sz="6")
    _set_cell_margins(htbl, top=40, bottom=40, left=80, right=80)
    c0, c1, c2 = htbl.rows[0].cells

    _write_cell(
        c0,
        f"{project.school.school_name}\nNăm học {project.school.school_year}\n{sem_txt}",
        bold=False, size=11, align=WD_ALIGN_PARAGRAPH.LEFT,
    )

    c1.text = ""
    c1.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    p1 = c1.paragraphs[0]
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p1.paragraph_format.space_after = Pt(2)
    r1 = p1.add_run("THỜI KHOÁ BIỂU")
    r1.bold = True
    r1.font.name = "Times New Roman"
    r1.font.size = Pt(18)

    p2 = c1.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p2.paragraph_format.space_after = Pt(2)
    r2 = p2.add_run(center_subject_title)
    r2.bold = True
    r2.font.name = "Times New Roman"
    r2.font.size = Pt(15)

    if eff_vn:
        p3 = c1.add_paragraph()
        p3.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p3.paragraph_format.space_after = Pt(1)
        r3 = p3.add_run(f"({eff_vn})")
        r3.italic = True
        r3.font.name = "Times New Roman"
        r3.font.size = Pt(11)

    c2.text = ""
    c2.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    pr1 = c2.paragraphs[0]
    pr1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    pr1.paragraph_format.space_after = Pt(6)
    rr1 = pr1.add_run(batch_short)
    rr1.bold = True
    rr1.font.name = "Times New Roman"
    rr1.font.size = Pt(14)
    if right_bottom_line:
        pr2 = c2.add_paragraph()
        pr2.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        pr2.paragraph_format.space_before = Pt(8)
        rr2 = pr2.add_run(right_bottom_line)
        rr2.bold = True
        rr2.font.name = "Times New Roman"
        rr2.font.size = Pt(12)

    _add_divider_line(doc)

    # 2 bảng Buổi sáng & Buổi chiều riêng biệt (6 cột THỨ 2 .. THỨ 7, 5 hàng tiết)
    for sess_key, sess_title in (("morning", "Buổi sáng"), ("afternoon", "Buổi chiều")):
        p_lbl = doc.add_paragraph()
        p_lbl.paragraph_format.space_before = Pt(6)
        p_lbl.paragraph_format.space_after = Pt(3)
        rl = p_lbl.add_run(sess_title)
        rl.bold = True
        rl.font.name = "Times New Roman"
        rl.font.size = Pt(13)

        slots_5 = _session_period_slots_5(grid, sess_key)
        tbl = doc.add_table(rows=1 + len(slots_5), cols=len(days_6))
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        _set_table_borders(tbl, color="000000", sz="4")
        _set_cell_margins(tbl, top=35, bottom=35, left=45, right=45)

        for di, d in enumerate(days_6):
            _write_cell(tbl.rows[0].cells[di], DAY_LABELS.get(d, d).upper(), bold=True, size=11)
        for ri, (_disp_p, actual_p) in enumerate(slots_5, start=1):
            rc = tbl.rows[ri].cells
            for di, d in enumerate(days_6):
                txt, is_bold = cell_text_fn(d, sess_key, actual_p)
                _write_cell(rc[di], txt, bold=is_bold, size=10.5)


def export_word(project: TkbProject, file_path: str | Path, mode: str = "master") -> Path:
    """Xuất Word (.docx):
    - 'master': TKB Toàn trường 2 trang (Sáng + Chiều), tự động khổ A3 ngang nếu > 14 lớp (A4 ngang nếu <= 14 lớp).
    - 'classes': Phiếu TKB từng Lớp (1 lớp/trang A4 ngang chuẩn mẫu, có GVCN).
    - 'teachers' / 'teachers_tranphu': Phiếu TKB từng Giáo viên (1 GV/trang A4 ngang chuẩn mẫu, dạng `Toán - 93`).
    - 'all': Trọn bộ gộp (Toàn trường A3/A4 + Từng Lớp A4 + Từng GV A4).
    """
    if not project.result:
        raise ValueError("Chưa có kết quả Thời khóa biểu để xuất.")
    p = Path(file_path)
    p.parent.mkdir(parents=True, exist_ok=True)

    lessons = project.result.lessons
    cls_map = project.class_map()
    t_map = project.teacher_map()
    grid = project.school.time_grid
    classes_sorted = _sorted_classes(project)
    use_a3 = len(classes_sorted) > 14

    by_cls_slot = {(ls.class_id, ls.day, ls.session, ls.period): ls for ls in lessons}
    by_teacher_slot: dict[tuple[str, str, str, int], list[ScheduledLesson]] = {}
    for ls in lessons:
        if ls.teacher_id:
            by_teacher_slot.setdefault((ls.teacher_id, ls.day, ls.session, ls.period), []).append(ls)

    doc = Document()

    # 1. Toàn trường (2 trang: Buổi sáng + Buổi chiều, tự động A3 nếu > 14 lớp)
    if mode in ("master", "all"):
        _configure_section(doc.sections[0], use_a3=use_a3)
        _add_master_session_page(doc, project, "morning", "BUỔI SÁNG", classes_sorted, by_cls_slot, t_map, use_a3)
        doc.add_page_break()
        _add_master_session_page(doc, project, "afternoon", "BUỔI CHIỀU", classes_sorted, by_cls_slot, t_map, use_a3)

    # 2. Từng Lớp (1 lớp / 1 trang A4 ngang chuẩn mẫu)
    if mode in ("classes", "all"):
        if mode == "all":
            new_sec = doc.add_section(WD_SECTION_START.NEW_PAGE)
            _configure_section(new_sec, use_a3=False)
        else:
            _configure_section(doc.sections[0], use_a3=False)

        for ci, cls in enumerate(classes_sorted):
            if ci > 0:
                doc.add_page_break()
            gvcn_full = _gvcn_full_name(cls, t_map)
            right_line = f"GVCN: {gvcn_full}" if gvcn_full else ""

            def _cls_cell(d: str, s: str, actual_p: int | None, _cid=cls.id):
                if actual_p is None:
                    return "", False
                ls = by_cls_slot.get((_cid, d, s, actual_p))
                return _lesson_text_for_class(ls, t_map), bool(ls and ls.is_fixed)

            _add_single_card_page(doc, project, f"Lớp {cls.name}", right_line, grid, _cls_cell)

    # 3. Từng Giáo viên (1 GV / 1 trang A4 ngang chuẩn mẫu, dạng `Toán - 93`)
    if mode in ("teachers", "teachers_tranphu", "all"):
        if mode == "all":
            new_sec = doc.add_section(WD_SECTION_START.NEW_PAGE)
            _configure_section(new_sec, use_a3=False)
        else:
            _configure_section(doc.sections[0], use_a3=False)

        teachers_active = [
            t for t in sorted(project.teachers, key=lambda x: x.name)
            if any(ls.teacher_id == t.id for ls in lessons)
        ]
        for ti, teacher in enumerate(teachers_active):
            if ti > 0:
                doc.add_page_break()

            def _gv_cell(d: str, s: str, actual_p: int | None, _tid=teacher.id):
                if actual_p is None:
                    return "", False
                items = by_teacher_slot.get((_tid, d, s, actual_p), [])
                ls = items[0] if items else None
                return _lesson_text_for_teacher(ls, cls_map), bool(ls and ls.is_fixed)

            _add_single_card_page(doc, project, f"Giáo viên {teacher.name}", "", grid, _gv_cell)

    doc.save(str(p))
    return p


def export_vnedu_smas_excel(project: TkbProject, file_path: str | Path) -> Path:
    """Xuất tệp Excel dạng bảng phẳng chuẩn liên thông nhập ngược lên VNEDU / SMAS."""
    if not project.result:
        raise ValueError("Chưa có kết quả Thời khóa biểu để xuất.")
    p = Path(file_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    wb = xlsxwriter.Workbook(str(p))
    ws = wb.add_worksheet("Import_VNEDU_SMAS")
    hdr = wb.add_format({"bold": True, "bg_color": "#0F6B5C", "font_color": "#FFFFFF", "border": 1, "align": "center", "valign": "vcenter", "font_name": "Times New Roman", "font_size": 11})
    cell = wb.add_format({"border": 1, "valign": "vcenter", "font_name": "Times New Roman", "font_size": 11})
    cell_c = wb.add_format({"border": 1, "align": "center", "valign": "vcenter", "font_name": "Times New Roman", "font_size": 11})

    headers = ["Lớp", "Thứ", "Buổi", "Tiết", "Môn học", "Giáo viên", "Phòng học"]
    widths = [10, 10, 10, 8, 18, 22, 14]
    for ci, (h, w) in enumerate(zip(headers, widths)):
        ws.write(0, ci, h, hdr)
        ws.set_column(ci, ci, w)

    cls_map = project.class_map()
    t_map = project.teacher_map()
    day_order = {d: i for i, d in enumerate(project.school.time_grid.days)}
    ordered = sorted(
        project.result.lessons,
        key=lambda x: (
            cls_map[x.class_id].name if x.class_id in cls_map else x.class_id,
            day_order.get(x.day, 99),
            0 if x.session == "morning" else 1,
            x.period,
        ),
    )
    for ri, ls in enumerate(ordered, start=1):
        c = cls_map.get(ls.class_id)
        t = t_map.get(ls.teacher_id)
        ws.write(ri, 0, c.name if c else ls.class_id, cell_c)
        ws.write(ri, 1, DAY_LABELS.get(ls.day, ls.day), cell_c)
        ws.write(ri, 2, SESSION_LABELS.get(ls.session, ls.session), cell_c)
        ws.write(ri, 3, ls.period, cell_c)
        ws.write(ri, 4, ls.label or ls.subject, cell)
        ws.write(ri, 5, t.name if t else "", cell)
        ws.write(ri, 6, ls.room or (c.home_room if c else ""), cell_c)

    wb.close()
    return p
