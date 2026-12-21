# -*- coding: utf-8 -*-
import os
import sys
import docx
from docx.shared import Cm, Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import parse_xml, OxmlElement
from docx.oxml.ns import nsdecls, qn

sys.path.insert(0, os.path.abspath(r'TROLYTHIEN\engine'))
from word_math_helper import add_text_with_math, format_run, set_cell_shading, set_table_no_borders

FIG_DIR = os.path.abspath(r'TROLYTHIEN\TEMP\08.12\bo_de_toan6\figs')
OUT_DIR = os.path.abspath(r'TROLYTHIEN\4_DUYET_DE\Ket_qua\08.12\Bo_De_Thi_Toan_6_HKI_2026_2027')
os.makedirs(OUT_DIR, exist_ok=True)

# ==============================================================================
# SHARED WORD FORMATTING HELPERS (NĐ 30/2020 + AGENTS.md #5B9BD5 Header/Footer)
# ==============================================================================
def add_page_number_field(run):
    fldChar1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls('w'))
    instrText = parse_xml(r'<w:instrText %s xml:space="preserve"> PAGE </w:instrText>' % nsdecls('w'))
    fldChar2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls('w'))
    fldChar3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls('w'))
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run._r.append(fldChar3)

def set_table_single_border(table, side="bottom", color="5B9BD5", sz="6"):
    tblPr = table._tbl.tblPr
    borders = {s: 'none' for s in ['top', 'left', 'bottom', 'right', 'insideH', 'insideV']}
    xml = f'<w:tblBorders {nsdecls("w")}>'
    for s in ['top', 'left', 'bottom', 'right', 'insideH', 'insideV']:
        if s == side:
            xml += f'<w:{s} w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        else:
            xml += f'<w:{s} w:val="none"/>'
    xml += '</w:tblBorders>'
    tblPr.append(parse_xml(xml))

def set_table_grid_borders(table, color="595959", sz="4"):
    tblPr = table._tbl.tblPr
    xml = (
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(parse_xml(xml))

def set_cell_margins(cell, top=60, bottom=60, left=100, right=100):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(
        f'<w:tcMar {nsdecls("w")}>'
        f'<w:top w:w="{top}" w:type="dxa"/>'
        f'<w:left w:w="{left}" w:type="dxa"/>'
        f'<w:bottom w:w="{bottom}" w:type="dxa"/>'
        f'<w:right w:w="{right}" w:type="dxa"/>'
        f'</w:tcMar>'
    )
    tcPr.append(tcMar)

def prevent_row_split(row):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))

def repeat_header_row(row):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))

def setup_document(subject_footer="Môn: Toán 6"):
    doc = docx.Document()
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(1.8)
    sec.bottom_margin = Cm(1.8)
    sec.left_margin = Cm(2.0)
    sec.right_margin = Cm(1.8)
    sec.header_distance = Cm(0.8)
    sec.footer_distance = Cm(0.8)

    style = doc.styles['Normal']
    style.font.name = 'Times New Roman'
    style.font.size = Pt(12)
    style.paragraph_format.line_spacing = 1.15
    style.paragraph_format.space_after = Pt(2)

    # Header (#5B9BD5 bottom border)
    hdr = sec.header
    hp = hdr.paragraphs[0]
    hp.paragraph_format.space_after = Pt(0)
    htbl = hdr.add_table(rows=1, cols=2, width=Cm(17.2))
    htbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_single_border(htbl, side="bottom", color="5B9BD5", sz="6")
    htbl.columns[0].width = Cm(8.6)
    htbl.columns[1].width = Cm(8.6)
    p0 = htbl.cell(0, 0).paragraphs[0]
    p0.paragraph_format.space_after = Pt(2)
    r0 = p0.add_run("Trường THCS Trần Phú")
    format_run(r0, size_pt=11)
    p1 = htbl.cell(0, 1).paragraphs[0]
    p1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p1.paragraph_format.space_after = Pt(2)
    r1 = p1.add_run("Giáo viên: Hoàng Tấn Thiên")
    format_run(r1, size_pt=11)
    # Remove extra empty paragraph above header table
    hp._element.getparent().remove(hp._element)

    # Footer (#5B9BD5 top border)
    ftr = sec.footer
    fp = ftr.paragraphs[0]
    fp.paragraph_format.space_after = Pt(0)
    ftbl = ftr.add_table(rows=1, cols=3, width=Cm(17.2))
    ftbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_single_border(ftbl, side="top", color="5B9BD5", sz="6")
    ftbl.columns[0].width = Cm(6.88)
    ftbl.columns[1].width = Cm(4.30)
    ftbl.columns[2].width = Cm(6.02)

    fp0 = ftbl.cell(0, 0).paragraphs[0]
    fp0.paragraph_format.space_before = Pt(2)
    r_f0 = fp0.add_run(subject_footer)
    format_run(r_f0, size_pt=11)

    fp1 = ftbl.cell(0, 1).paragraphs[0]
    fp1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fp1.paragraph_format.space_before = Pt(2)
    r_f1a = fp1.add_run("- Trang ")
    format_run(r_f1a, size_pt=11)
    r_pg = fp1.add_run()
    format_run(r_pg, size_pt=11)
    add_page_number_field(r_pg)
    r_f1b = fp1.add_run("-")
    format_run(r_f1b, size_pt=11)

    fp2 = ftbl.cell(0, 2).paragraphs[0]
    fp2.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    fp2.paragraph_format.space_before = Pt(2)
    r_f2 = fp2.add_run("Năm học: 2026-2027")
    format_run(r_f2, size_pt=11)
    fp._element.getparent().remove(fp._element)

    return doc

def add_masthead(doc, exam_label, subtitle, duration="90 phút (không kể thời gian giao đề)", include_student_box=True):
    tbl = doc.add_table(rows=1, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_grid_borders(tbl, color="404040", sz="4")
    c0, c1 = tbl.cell(0, 0), tbl.cell(0, 1)
    c0.width = Cm(6.5)
    c1.width = Cm(10.7)
    set_cell_margins(c0, 60, 60, 80, 80)
    set_cell_margins(c1, 60, 60, 80, 80)
    c0.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    c1.vertical_alignment = WD_ALIGN_VERTICAL.CENTER

    p0 = c0.paragraphs[0]
    p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p0.paragraph_format.space_after = Pt(2)
    format_run(p0.add_run("UBND XÃ XUÂN ĐÔNG\n"), size_pt=11, bold=False)
    format_run(p0.add_run("TRƯỜNG THCS TRẦN PHÚ\n"), size_pt=11.5, bold=True)
    format_run(p0.add_run(exam_label), size_pt=11, bold=True, italic=False)

    p1 = c1.paragraphs[0]
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p1.paragraph_format.space_after = Pt(2)
    format_run(p1.add_run("KIỂM TRA ĐÁNH GIÁ CUỐI HỌC KÌ I\n"), size_pt=12.5, bold=True)
    format_run(p1.add_run("Năm học: 2026 – 2027\n"), size_pt=11.5, bold=True)
    format_run(p1.add_run(f"{subtitle}\n"), size_pt=11.5, bold=True)
    format_run(p1.add_run(f"Thời gian làm bài: {duration}"), size_pt=11, italic=True)

    if include_student_box:
        p_sp = doc.add_paragraph()
        p_sp.paragraph_format.space_before = Pt(3)
        p_sp.paragraph_format.space_after = Pt(3)
        r_st = p_sp.add_run("Họ và tên học sinh: .....................................................................   Lớp: 6/....   SBD: ............")
        format_run(r_st, size_pt=11.5)

def add_section_heading(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    format_run(p.add_run(text), size_pt=12, bold=True)
    return p

def add_p_math(container, text, bold_prefix="", size_pt=12, space_before=1.5, space_after=2, indent_cm=0, align=None, italic=False, keep_with_next=False):
    p = container.add_paragraph()
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    if keep_with_next:
        p.paragraph_format.keep_with_next = True
    if indent_cm:
        p.paragraph_format.left_indent = Cm(indent_cm)
    if align is not None:
        p.alignment = align
    if bold_prefix:
        format_run(p.add_run(bold_prefix), size_pt=size_pt, bold=True)
    add_text_with_math(p, text, default_size_pt=size_pt, italic=italic)
    return p

def add_centered_image(container, fig_name, width_cm=13.5):
    p = container.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(3)
    p.add_run().add_picture(os.path.join(FIG_DIR, fig_name), width=Cm(width_cm))
    return p

def add_mcq_options(doc, opts, cols=4):
    """opts: list of 4 tuples [('A.', '...'), ('B.', '...'), ('C.', '...'), ('D.', '...')]"""
    if cols == 4:
        tbl = doc.add_table(rows=1, cols=4)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        set_table_no_borders(tbl)
        w = Cm(4.3)
        for idx, (lbl, txt) in enumerate(opts):
            c = tbl.cell(0, idx)
            c.width = w
            set_cell_margins(c, 15, 25, 40, 40)
            p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(1)
            format_run(p.add_run(lbl + " "), size_pt=12, bold=True)
            add_text_with_math(p, txt, default_size_pt=12)
        prevent_row_split(tbl.rows[0])
    else:
        tbl = doc.add_table(rows=2, cols=2)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        set_table_no_borders(tbl)
        w = Cm(8.6)
        for idx, (lbl, txt) in enumerate(opts):
            c = tbl.cell(idx // 2, idx % 2)
            c.width = w
            set_cell_margins(c, 15, 25, 40, 40)
            p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(1)
            if idx < 2:
                p.paragraph_format.keep_with_next = True
            format_run(p.add_run(lbl + " "), size_pt=12, bold=True)
            add_text_with_math(p, txt, default_size_pt=12)
        for r in tbl.rows:
            prevent_row_split(r)

def add_end_marker(doc):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(2)
    format_run(p.add_run("————— HẾT —————"), size_pt=12, bold=True)
    p2 = doc.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    format_run(p2.add_run("(Học sinh không được sử dụng tài liệu; giám thị không giải thích gì thêm)"), size_pt=10.5, italic=True)

def add_answer_key_section(doc, exam_title, mcq_answers, mcq_pt_each, tl_rows, total_tl_str="7,0"):
    doc.add_page_break()
    p_hd = doc.add_paragraph()
    p_hd.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_hd.paragraph_format.space_after = Pt(2)
    format_run(p_hd.add_run("HƯỚNG DẪN CHẤM VÀ THANG ĐIỂM CHI TIẾT\n"), size_pt=13, bold=True)
    format_run(p_hd.add_run(f"{exam_title} – MÔN TOÁN LỚP 6 – HỌC KÌ I (2026 – 2027)"), size_pt=11.5, bold=True, italic=True)

    # I. MCQ table
    n_mcq = len(mcq_answers)
    mcq_total = n_mcq * mcq_pt_each
    tot_str = f"{mcq_total:.1f}".replace('.', ',')
    each_str = f"{mcq_pt_each:.2f}".replace('.', ',')
    add_section_heading(doc, f"I. PHẦN TRẮC NGHIỆM ({tot_str} điểm — Mỗi câu trả lời đúng được {each_str} điểm)")

    tbl_m = doc.add_table(rows=2, cols=n_mcq + 1)
    tbl_m.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_grid_borders(tbl_m)
    col_w = Cm(15.2 / n_mcq)
    headers = ["Câu"] + [str(i + 1) for i in range(n_mcq)]
    vals = ["Đáp án"] + mcq_answers
    for ci in range(n_mcq + 1):
        c_top = tbl_m.cell(0, ci)
        c_bot = tbl_m.cell(1, ci)
        w = Cm(2.0) if ci == 0 else col_w
        c_top.width = w
        c_bot.width = w
        set_cell_margins(c_top, 45, 45, 30, 30)
        set_cell_margins(c_bot, 45, 45, 30, 30)
        set_cell_shading(c_top, "E8EEF5")
        if ci == 0:
            set_cell_shading(c_bot, "F2F2F2")
        pt = c_top.paragraphs[0]
        pt.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pt.paragraph_format.space_after = Pt(0)
        format_run(pt.add_run(headers[ci]), size_pt=11, bold=True)
        pb = c_bot.paragraphs[0]
        pb.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pb.paragraph_format.space_after = Pt(0)
        format_run(pb.add_run(vals[ci]), size_pt=11.5, bold=True)
    prevent_row_split(tbl_m.rows[0])
    prevent_row_split(tbl_m.rows[1])

    # II. TL detailed barem table
    add_section_heading(doc, f"II. PHẦN TỰ LUẬN ({total_tl_str} điểm)")

    tbl_t = doc.add_table(rows=1, cols=3)
    tbl_t.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_grid_borders(tbl_t)
    widths = [Cm(2.1), Cm(13.1), Cm(2.0)]
    hdr_texts = ["Bài / Ý", "Nội dung đáp án chi tiết", "Điểm"]
    hdr_row = tbl_t.rows[0]
    repeat_header_row(hdr_row)
    prevent_row_split(hdr_row)
    for ci, htxt in enumerate(hdr_texts):
        cell = hdr_row.cells[ci]
        cell.width = widths[ci]
        set_cell_shading(cell, "E8EEF5")
        set_cell_margins(cell, 55, 55, 70, 70)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(0)
        format_run(p.add_run(htxt), size_pt=11.5, bold=True)

    for row_spec in tl_rows:
        # row_spec: (label, steps_list) where steps_list = [(text_or_img, pt_str), ...]
        label, steps = row_spec
        first_row_idx = len(tbl_t.rows)
        for s_idx, (content, pt_str) in enumerate(steps):
            r = tbl_t.add_row()
            prevent_row_split(r)
            for ci in range(3):
                r.cells[ci].width = widths[ci]
                set_cell_margins(r.cells[ci], 45, 45, 70, 70)
                r.cells[ci].vertical_alignment = WD_ALIGN_VERTICAL.CENTER

            # Col 0: label only on first row (merged afterwards)
            if s_idx == 0:
                p0 = r.cells[0].paragraphs[0]
                p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p0.paragraph_format.space_after = Pt(0)
                format_run(p0.add_run(label), size_pt=11, bold=True)

            # Col 1: content (str or tuple ('IMG', fig_name, width_cm, caption))
            c1 = r.cells[1]
            p1 = c1.paragraphs[0]
            p1.paragraph_format.space_after = Pt(1)
            p1.paragraph_format.line_spacing = 1.15
            if isinstance(content, tuple) and content[0] == 'IMG':
                _, fig_name, img_w, cap = content
                if cap:
                    add_text_with_math(p1, cap, default_size_pt=11.5)
                    add_centered_image(c1, fig_name, width_cm=img_w)
                else:
                    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    p1.add_run().add_picture(os.path.join(FIG_DIR, fig_name), width=Cm(img_w))
            else:
                lines = content.split('\n')
                add_text_with_math(p1, lines[0], default_size_pt=11.5)
                for extra in lines[1:]:
                    add_p_math(c1, extra, size_pt=11.5, space_before=1, space_after=1)

            # Col 2: points
            p2 = r.cells[2].paragraphs[0]
            p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p2.paragraph_format.space_after = Pt(0)
            format_run(p2.add_run(pt_str), size_pt=11, bold=True)

        # Merge column 0 across steps of this sub-question
        if len(steps) > 1:
            tbl_t.cell(first_row_idx, 0).merge(tbl_t.cell(first_row_idx + len(steps) - 1, 0))

    # Total row
    rtot = tbl_t.add_row()
    prevent_row_split(rtot)
    rtot.cells[0].merge(rtot.cells[1])
    set_cell_shading(rtot.cells[0], "F2F2F2")
    set_cell_shading(rtot.cells[2], "F2F2F2")
    set_cell_margins(rtot.cells[0], 55, 55, 70, 70)
    set_cell_margins(rtot.cells[2], 55, 55, 70, 70)
    pt0 = rtot.cells[0].paragraphs[0]
    pt0.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    pt0.paragraph_format.space_after = Pt(0)
    format_run(pt0.add_run("TỔNG ĐIỂM PHẦN TỰ LUẬN (Toàn bài: 10,0 điểm)"), size_pt=11.5, bold=True)
    pt2 = rtot.cells[2].paragraphs[0]
    pt2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pt2.paragraph_format.space_after = Pt(0)
    format_run(pt2.add_run(f"{total_tl_str} đ"), size_pt=11.5, bold=True)

    # Note & Signature
    p_note = doc.add_paragraph()
    p_note.paragraph_format.space_before = Pt(5)
    p_note.paragraph_format.space_after = Pt(6)
    format_run(p_note.add_run("Lưu ý chung: "), size_pt=11, bold=True, italic=True)
    format_run(p_note.add_run("Học sinh trình bày theo cách khác nhưng lập luận chặt chẽ, kết quả chính xác vẫn cho điểm tối đa tương ứng từng phần."), size_pt=11, italic=True)

    sig = doc.add_table(rows=1, cols=2)
    sig.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_no_borders(sig)
    sig.columns[0].width = Cm(8.6)
    sig.columns[1].width = Cm(8.6)
    s0 = sig.cell(0, 0).paragraphs[0]
    s0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    format_run(s0.add_run("DUYỆT CỦA TỔ TRƯỞNG CHUYÊN MÔN\n\n\n\n"), size_pt=11.5, bold=True)
    format_run(s0.add_run("Hoàng Tấn Thiên"), size_pt=11.5, bold=True)
    s1 = sig.cell(0, 1).paragraphs[0]
    s1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    format_run(s1.add_run("GIÁO VIÊN RA ĐỀ\n\n\n\n"), size_pt=11.5, bold=True)
    format_run(s1.add_run("..........................................."), size_pt=11.5, italic=True)
    prevent_row_split(sig.rows[0])


# ==============================================================================
# 1. BUILD ĐỀ THI CHÍNH THỨC TOÁN 6
# ==============================================================================
def build_de_chinh_thuc():
    doc = setup_document("Môn: Toán 6")
    add_masthead(doc, "ĐỀ CHÍNH THỨC", "Môn: Toán – Lớp 6")

    add_section_heading(doc, "I. PHẦN TRẮC NGHIỆM (3,0 điểm)")
    add_p_math(doc, "Em hãy khoanh tròn vào chữ cái đứng trước câu trả lời đúng nhất trong mỗi câu sau:", size_pt=11.5, italic=True, space_after=3)

    # 12 MCQs (Balanced 3A - 3B - 3C - 3D: B, C, D, A, B, C, D, A, B, A, D, C)
    add_p_math(doc, r"Số phần tử của tập hợp $B = \{3; 6; 9; 12; 15; 18; 21\}$ là", bold_prefix="Câu 1. ")
    add_mcq_options(doc, [("A.", "$6$."), ("B.", "$7$."), ("C.", "$8$."), ("D.", "$5$.")])

    add_p_math(doc, r"Kết quả của phép tính $(-15) \cdot (-4)$ là", bold_prefix="Câu 2. ")
    add_mcq_options(doc, [("A.", "$-60$."), ("B.", "$-19$."), ("C.", "$60$."), ("D.", "$19$.")])

    add_p_math(doc, r"Trong các số sau, số chia hết cho $9$ là", bold_prefix="Câu 3. ")
    add_mcq_options(doc, [("A.", "$325$."), ("B.", "$418$."), ("C.", "$1204$."), ("D.", "$738$.")])

    add_p_math(doc, r"Số đối của $-27$ là", bold_prefix="Câu 4. ")
    add_mcq_options(doc, [("A.", "$27$."), ("B.", "$-27$."), ("C.", "$72$."), ("D.", "$-72$.")])

    add_p_math(doc, r"Số liền trước của số nguyên $-24$ là", bold_prefix="Câu 5. ")
    add_mcq_options(doc, [("A.", "$-23$."), ("B.", "$-25$."), ("C.", "$23$."), ("D.", "$25$.")])

    add_p_math(doc, r"Kết quả sắp xếp các số nguyên $-11; 5; 0; -4$ theo thứ tự tăng dần là", bold_prefix="Câu 6. ")
    add_mcq_options(doc, [
        ("A.", "$-4; -11; 0; 5$."),
        ("B.", "$5; 0; -4; -11$."),
        ("C.", "$-11; -4; 0; 5$."),
        ("D.", "$0; -4; -11; 5$.")
    ], cols=2)

    add_p_math(doc, "Quan sát bốn hình vẽ sau, hình có tâm đối xứng là", bold_prefix="Câu 7. ")
    add_centered_image(doc, "ct_c7.png", width_cm=14.2)
    add_mcq_options(doc, [("A.", "H1."), ("B.", "H2."), ("C.", "H3."), ("D.", "H4.")])

    add_p_math(doc, "Trong các hình vẽ dưới đây, hình có dạng lục giác đều là", bold_prefix="Câu 8. ")
    add_centered_image(doc, "ct_c8.png", width_cm=14.2)
    add_mcq_options(doc, [("A.", "Hình 1."), ("B.", "Hình 2."), ("C.", "Hình 3."), ("D.", "Hình 4.")])

    add_p_math(doc, "Trong các chữ cái in hoa sau (viết theo nét chuẩn đối xứng), chữ cái không có trục đối xứng là", bold_prefix="Câu 9. ")
    add_mcq_options(doc, [("A.", "Chữ A."), ("B.", "Chữ Z."), ("C.", "Chữ M."), ("D.", "Chữ T.")])

    add_p_math(doc, r"Phân tích số $180$ ra thừa số nguyên tố ta được kết quả là", bold_prefix="Câu 10. ", keep_with_next=True)
    add_mcq_options(doc, [
        ("A.", r"$2^2 \cdot 3^2 \cdot 5$."),
        ("B.", r"$2^3 \cdot 3 \cdot 5$."),
        ("C.", r"$2 \cdot 3^2 \cdot 10$."),
        ("D.", r"$4 \cdot 9 \cdot 5$.")
    ])

    add_p_math(doc, r"Một sân cầu lông hình chữ nhật có chiều dài $14\text{ m}$ và chiều rộng $6\text{ m}$. Chu vi của sân cầu lông đó là", bold_prefix="Câu 11. ")
    add_mcq_options(doc, [
        ("A.", r"$84\text{ m}^2$."),
        ("B.", r"$84\text{ m}$."),
        ("C.", r"$40\text{ m}^2$."),
        ("D.", r"$40\text{ m}$.")
    ])

    add_p_math(doc, r"Nhiệt độ tại một đỉnh núi lúc $18$ giờ là $2^\circ\text{C}$. Đến $23$ giờ, nhiệt độ giảm xuống $7^\circ\text{C}$. Nhiệt độ tại đỉnh núi lúc $23$ giờ là", bold_prefix="Câu 12. ")
    add_mcq_options(doc, [
        ("A.", r"$9^\circ\text{C}$."),
        ("B.", r"$5^\circ\text{C}$."),
        ("C.", r"$-5^\circ\text{C}$."),
        ("D.", r"$-9^\circ\text{C}$.")
    ])

    # II. TỰ LUẬN
    add_section_heading(doc, "II. PHẦN TỰ LUẬN (7,0 điểm)")

    add_p_math(doc, "(1,5 điểm)", bold_prefix="Bài 1. ", space_before=3)
    add_p_math(doc, r"Viết tập hợp $A = \{x \in \mathbb{N} \mid 6 < x \le 12\}$ bằng cách liệt kê các phần tử.", bold_prefix="a) ", indent_cm=0.5)
    add_p_math(doc, r"Sắp xếp các số nguyên sau theo thứ tự tăng dần: $-17; 24; 0; -29; -5; 8$.", bold_prefix="b) ", indent_cm=0.5)
    add_p_math(doc, r"Tìm số đối của các số nguyên sau: $35$ và $-58$.", bold_prefix="c) ", indent_cm=0.5)

    add_p_math(doc, "(2,0 điểm)", bold_prefix="Bài 2. ", space_before=4)
    add_p_math(doc, r"Tính hợp lí: $(-37) \cdot 46 + 37 \cdot (-54) + 200$.", bold_prefix="a) ", indent_cm=0.5)
    add_p_math(doc, r"Thực hiện phép tính: $5^7 : 5^5 + 2^3 \cdot [55 - (11 - 4)^2] - 2026^0$.", bold_prefix="b) ", indent_cm=0.5)
    add_p_math(doc, "Quan sát các hình vẽ sau, hãy cho biết hình nào có trục đối xứng, hình nào có tâm đối xứng?", bold_prefix="c) ", indent_cm=0.5)
    add_centered_image(doc, "ct_b2c.png", width_cm=14.0)
    add_p_math(doc, r"Viết tập hợp $E$ gồm các số nguyên $x$ thỏa mãn $-4 < x \le 2$ bằng cách liệt kê các phần tử, rồi chỉ ra số nguyên nhỏ nhất và số nguyên lớn nhất của tập hợp $E$.", bold_prefix="d) ", indent_cm=0.5)

    add_p_math(doc, r"(1,0 điểm) Câu lạc bộ Đọc sách của một trường THCS quyên góp được một số quyển truyện thiếu nhi trong khoảng từ $320$ đến $400$ quyển. Nếu xếp số truyện đó thành từng bó $10$ quyển, $12$ quyển hoặc $15$ quyển thì đều vừa đủ (không thừa quyển nào). Tính số quyển truyện mà câu lạc bộ đã quyên góp được.", bold_prefix="Bài 3. ", space_before=4)

    add_p_math(doc, r"(1,5 điểm) Một mảnh đất hình chữ nhật $ABCD$ có chiều dài $AB = 20\text{ m}$ và chiều rộng $BC = 12\text{ m}$. Ở giữa mảnh đất, người ta thiết kế một bồn hoa hình thoi $MNPQ$ có độ dài hai đường chéo là $MP = 10\text{ m}$ và $NQ = 6\text{ m}$ (như hình vẽ). Phần đất còn lại xung quanh bồn hoa được lát gạch làm sân chơi.", bold_prefix="Bài 4. ", space_before=4)
    add_centered_image(doc, "ct_b4.png", width_cm=10.5)
    add_p_math(doc, r"Tính chu vi và diện tích của mảnh đất hình chữ nhật $ABCD$.", bold_prefix="a) ", indent_cm=0.5)
    add_p_math(doc, r"Tính diện tích bồn hoa hình thoi $MNPQ$ và diện tích phần đất lát gạch làm sân chơi.", bold_prefix="b) ", indent_cm=0.5)
    add_p_math(doc, r"Biết chi phí lát gạch là $120\text{ }000$ đồng/$\text{m}^2$ và chi phí trồng hoa trong bồn là $80\text{ }000$ đồng/$\text{m}^2$. Tính tổng số tiền cần dùng để hoàn thiện sân chơi và bồn hoa đó.", bold_prefix="c) ", indent_cm=0.5)

    add_p_math(doc, r"(1,0 điểm) Trong cuộc thi “Đấu trường Toán học” gồm $25$ câu hỏi, ban tổ chức quy định cách tính điểm như sau: mỗi câu trả lời đúng được $+5$ điểm, mỗi câu trả lời sai bị $-2$ điểm, mỗi câu không trả lời được $0$ điểm.", bold_prefix="Bài 5. ", space_before=4)
    add_p_math(doc, r"Bạn Lan trả lời đúng $16$ câu, trả lời sai $6$ câu và không trả lời $3$ câu. Tính tổng số điểm bạn Lan đạt được.", bold_prefix="a) ", indent_cm=0.5)
    add_p_math(doc, r"Bạn Minh đã trả lời hết cả $25$ câu (không bỏ qua câu nào) và đạt tổng cộng $69$ điểm. Hỏi bạn Minh đã trả lời đúng bao nhiêu câu và trả lời sai bao nhiêu câu?", bold_prefix="b) ", indent_cm=0.5)

    add_end_marker(doc)

    # Answer key & detailed barem
    mcq_ans = ["B", "C", "D", "A", "B", "C", "D", "A", "B", "A", "D", "C"]
    tl_rows = [
        ("Bài 1a\n(0,5 đ)", [
            (r"$A = \{7; 8; 9; 10; 11; 12\}$", "0,50"),
        ]),
        ("Bài 1b\n(0,5 đ)", [
            (r"Sắp xếp theo thứ tự tăng dần: $-29; -17; -5; 0; 8; 24$.", "0,50"),
        ]),
        ("Bài 1c\n(0,5 đ)", [
            (r"Số đối của $35$ là $-35$.", "0,25"),
            (r"Số đối của $-58$ là $58$.", "0,25"),
        ]),
        ("Bài 2a\n(0,5 đ)", [
            (r"$(-37) \cdot 46 + 37 \cdot (-54) + 200 = 37 \cdot (-46) + 37 \cdot (-54) + 200 = 37 \cdot [(-46) + (-54)] + 200$", "0,25"),
            (r"$= 37 \cdot (-100) + 200 = -3700 + 200 = -3500$", "0,25"),
        ]),
        ("Bài 2b\n(0,5 đ)", [
            (r"$5^7 : 5^5 + 2^3 \cdot [55 - (11 - 4)^2] - 2026^0 = 5^2 + 8 \cdot [55 - 7^2] - 1$", "0,25"),
            (r"$= 25 + 8 \cdot [55 - 49] - 1 = 25 + 8 \cdot 6 - 1 = 25 + 48 - 1 = 72$", "0,25"),
        ]),
        ("Bài 2c\n(0,5 đ)", [
            ("Các hình có trục đối xứng là: Hình A, Hình C, Hình D.", "0,25"),
            ("Các hình có tâm đối xứng là: Hình A, Hình B, Hình D.", "0,25"),
        ]),
        ("Bài 2d\n(0,5 đ)", [
            (r"$E = \{-3; -2; -1; 0; 1; 2\}$", "0,25"),
            (r"Số nguyên nhỏ nhất của tập hợp $E$ là $-3$; số nguyên lớn nhất của tập hợp $E$ là $2$.", "0,25"),
        ]),
        ("Bài 3\n(1,0 đ)", [
            (r"Gọi số quyển truyện câu lạc bộ đã quyên góp được là $x$ ($x \in \mathbb{N}^*$, $320 \le x \le 400$)." + "\n" +
             r"Vì xếp thành từng bó $10; 12; 15$ quyển đều vừa đủ nên $x \vdots 10$, $x \vdots 12$, $x \vdots 15 \Rightarrow x \in \text{BC}(10, 12, 15)$.", "0,25"),
            (r"Ta có: $10 = 2 \cdot 5$; $12 = 2^2 \cdot 3$; $15 = 3 \cdot 5$." + "\n" +
             r"Suy ra $\text{BCNN}(10, 12, 15) = 2^2 \cdot 3 \cdot 5 = 60$.", "0,25"),
            (r"Do đó $\text{BC}(10, 12, 15) = \text{B}(60) = \{0; 60; 120; 180; 240; 300; 360; 420; \dots\}$.", "0,25"),
            (r"Vì $320 \le x \le 400$ nên $x = 360$." + "\n" +
             r"Vậy câu lạc bộ đã quyên góp được $360$ quyển truyện.", "0,25"),
        ]),
        ("Bài 4a\n(0,5 đ)", [
            (r"Chu vi mảnh đất hình chữ nhật $ABCD$ là: $2 \cdot (20 + 12) = 64\text{ (m)}$.", "0,25"),
            (r"Diện tích mảnh đất hình chữ nhật $ABCD$ là: $20 \cdot 12 = 240\text{ (m}^2\text{)}$.", "0,25"),
        ]),
        ("Bài 4b\n(0,5 đ)", [
            (r"Diện tích bồn hoa hình thoi $MNPQ$ là: $\frac{1}{2} \cdot 10 \cdot 6 = 30\text{ (m}^2\text{)}$.", "0,25"),
            (r"Diện tích phần đất lát gạch làm sân chơi là: $240 - 30 = 210\text{ (m}^2\text{)}$.", "0,25"),
        ]),
        ("Bài 4c\n(0,5 đ)", [
            (r"Số tiền lát gạch sân chơi là: $210 \cdot 120\text{ }000 = 25\text{ }200\text{ }000$ (đồng)." + "\n" +
             r"Số tiền trồng hoa trong bồn là: $30 \cdot 80\text{ }000 = 2\text{ }400\text{ }000$ (đồng).", "0,25"),
            (r"Tổng số tiền cần dùng là: $25\text{ }200\text{ }000 + 2\text{ }400\text{ }000 = 27\text{ }600\text{ }000$ (đồng).", "0,25"),
        ]),
        ("Bài 5a\n(0,4 đ)", [
            (r"Tổng số điểm bạn Lan đạt được là:" + "\n" +
             r"$16 \cdot 5 + 6 \cdot (-2) + 3 \cdot 0 = 80 + (-12) + 0 = 68$ (điểm).", "0,40"),
        ]),
        ("Bài 5b\n(0,6 đ)", [
            (r"Giả sử bạn Minh trả lời đúng cả $25$ câu thì tổng số điểm là: $25 \cdot 5 = 125$ (điểm)." + "\n" +
             r"Số điểm thực tế của bạn Minh ít hơn giả sử là: $125 - 69 = 56$ (điểm).", "0,20"),
            (r"Mỗi lần thay $1$ câu trả lời đúng bằng $1$ câu trả lời sai, tổng số điểm bị giảm đi là:" + "\n" +
             r"$5 - (-2) = 7$ (điểm).", "0,20"),
            (r"Số câu bạn Minh trả lời sai là: $56 : 7 = 8$ (câu)." + "\n" +
             r"Số câu bạn Minh trả lời đúng là: $25 - 8 = 17$ (câu)." + "\n" +
             r"Vậy bạn Minh trả lời đúng $17$ câu và trả lời sai $8$ câu.", "0,20"),
        ]),
    ]
    add_answer_key_section(doc, "ĐỀ CHÍNH THỨC", mcq_ans, 0.25, tl_rows, "7,0")

    out_path = os.path.join(OUT_DIR, "De_Thi_Chinh_Thuc_Va_Dap_An_Toan_6_HKI_2026_2027.docx")
    doc.save(out_path)
    print("Saved:", out_path)


# ==============================================================================
# 2. BUILD ĐỀ THI DỰ PHÒNG TOÁN 6
# ==============================================================================
def build_de_du_phong():
    doc = setup_document("Môn: Toán 6")
    add_masthead(doc, "ĐỀ DỰ PHÒNG", "Môn: Toán – Lớp 6")

    add_section_heading(doc, "I. PHẦN TRẮC NGHIỆM (3,0 điểm)")
    add_p_math(doc, "Em hãy khoanh tròn vào chữ cái đứng trước câu trả lời đúng nhất trong mỗi câu sau:", size_pt=11.5, italic=True, space_after=3)

    # 12 MCQs (Non-patterned balanced 3A - 3B - 3C - 3D: C, A, D, B, B, D, C, A, A, B, D, C)
    add_p_math(doc, r"Cho tập hợp $K = \{4; 7; 10; 13; 16\}$. Khẳng định nào sau đây là đúng?", bold_prefix="Câu 1. ", keep_with_next=True)
    add_mcq_options(doc, [("A.", r"$12 \in K$."), ("B.", r"$7 \notin K$."), ("C.", r"$10 \in K$."), ("D.", r"$16 \notin K$.")])

    add_p_math(doc, r"Kết quả của phép tính $(-96) : 8$ là", bold_prefix="Câu 2. ", keep_with_next=True)
    add_mcq_options(doc, [("A.", "$-12$."), ("B.", "$12$."), ("C.", "$-14$."), ("D.", "$14$.")])

    add_p_math(doc, r"Trong các số sau, số chia hết cho cả $2$ và $5$ là", bold_prefix="Câu 3. ", keep_with_next=True)
    add_mcq_options(doc, [("A.", "$235$."), ("B.", "$412$."), ("C.", "$804$."), ("D.", "$670$.")])

    add_p_math(doc, r"Số đối của $34$ là", bold_prefix="Câu 4. ", keep_with_next=True)
    add_mcq_options(doc, [("A.", "$43$."), ("B.", "$-34$."), ("C.", "$34$."), ("D.", "$-43$.")])

    add_p_math(doc, r"Số liền sau của số nguyên $-19$ là", bold_prefix="Câu 5. ", keep_with_next=True)
    add_mcq_options(doc, [("A.", "$-20$."), ("B.", "$-18$."), ("C.", "$18$."), ("D.", "$20$.")])

    add_p_math(doc, r"Kết quả sắp xếp các số nguyên $-8; 3; 0; -14$ theo thứ tự giảm dần là", bold_prefix="Câu 6. ", keep_with_next=True)
    add_mcq_options(doc, [
        ("A.", "$-14; -8; 0; 3$."),
        ("B.", "$-8; -14; 0; 3$."),
        ("C.", "$3; 0; -14; -8$."),
        ("D.", "$3; 0; -8; -14$.")
    ], cols=2)

    add_p_math(doc, "Quan sát bốn hình vẽ sau, hình không có tâm đối xứng là", bold_prefix="Câu 7. ", keep_with_next=True)
    add_centered_image(doc, "dp_c7.png", width_cm=14.2)
    add_mcq_options(doc, [("A.", "H1."), ("B.", "H2."), ("C.", "H3."), ("D.", "H4.")])

    add_p_math(doc, "Trong các hình vẽ dưới đây, hình có dạng tam giác đều là", bold_prefix="Câu 8. ", keep_with_next=True)
    add_centered_image(doc, "dp_c8.png", width_cm=14.2)
    add_mcq_options(doc, [("A.", "Hình 4."), ("B.", "Hình 2."), ("C.", "Hình 3."), ("D.", "Hình 1.")])

    add_p_math(doc, "Trong các chữ cái in hoa sau (viết theo nét chuẩn đối xứng), chữ cái có trục đối xứng là", bold_prefix="Câu 9. ", keep_with_next=True)
    add_mcq_options(doc, [("A.", "Chữ H."), ("B.", "Chữ N."), ("C.", "Chữ S."), ("D.", "Chữ Z.")])

    add_p_math(doc, r"Phân tích số $140$ ra thừa số nguyên tố ta được kết quả là", bold_prefix="Câu 10. ", keep_with_next=True)
    add_mcq_options(doc, [
        ("A.", r"$2 \cdot 5 \cdot 14$."),
        ("B.", r"$2^2 \cdot 5 \cdot 7$."),
        ("C.", r"$2^3 \cdot 5 \cdot 7$."),
        ("D.", r"$4 \cdot 5 \cdot 7$.")
    ])

    add_p_math(doc, r"Một tấm bảng hình bình hành có độ dài một cạnh là $15\text{ cm}$ và chiều cao tương ứng với cạnh đó là $8\text{ cm}$. Diện tích tấm bảng đó là", bold_prefix="Câu 11. ", keep_with_next=True)
    add_mcq_options(doc, [
        ("A.", r"$46\text{ cm}^2$."),
        ("B.", r"$60\text{ cm}^2$."),
        ("C.", r"$120\text{ cm}$."),
        ("D.", r"$120\text{ cm}^2$.")
    ])

    add_p_math(doc, r"Một tàu ngầm đang ở độ sâu $-30\text{ m}$ (so với mực nước biển). Sau đó tàu lặn thêm xuống $15\text{ m}$ nữa. Khi đó tàu ngầm đang ở độ cao nào so với mực nước biển?", bold_prefix="Câu 12. ", keep_with_next=True)
    add_mcq_options(doc, [
        ("A.", r"$-15\text{ m}$."),
        ("B.", r"$15\text{ m}$."),
        ("C.", r"$-45\text{ m}$."),
        ("D.", r"$45\text{ m}$.")
    ])

    # II. TỰ LUẬN
    add_section_heading(doc, "II. PHẦN TỰ LUẬN (7,0 điểm)")

    add_p_math(doc, "(1,5 điểm)", bold_prefix="Bài 1. ", space_before=3)
    add_p_math(doc, r"Viết tập hợp $M = \{x \in \mathbb{N}^* \mid x < 7\}$ bằng cách liệt kê các phần tử.", bold_prefix="a) ", indent_cm=0.5)
    add_p_math(doc, r"Sắp xếp các số nguyên sau theo thứ tự giảm dần: $-34; 15; 0; -9; 21; -62$.", bold_prefix="b) ", indent_cm=0.5)
    add_p_math(doc, r"Tìm số đối của các số nguyên sau: $-49$ và $73$.", bold_prefix="c) ", indent_cm=0.5)

    add_p_math(doc, "(2,0 điểm)", bold_prefix="Bài 2. ", space_before=4)
    add_p_math(doc, r"Tính hợp lí: $(-64) \cdot 28 - 64 \cdot 72 + 400$.", bold_prefix="a) ", indent_cm=0.5)
    add_p_math(doc, r"Thực hiện phép tính: $3^6 : 3^4 + 2^4 \cdot [38 - (9 - 3)^2] - 2027^0$.", bold_prefix="b) ", indent_cm=0.5)
    add_p_math(doc, "Quan sát bốn hình vẽ sau, hãy cho biết hình nào có trục đối xứng, hình nào có tâm đối xứng?", bold_prefix="c) ", indent_cm=0.5)
    add_centered_image(doc, "dp_b2c.png", width_cm=14.0)
    add_p_math(doc, r"Viết tập hợp $P$ gồm các số nguyên $x$ thỏa mãn $-3 \le x < 3$ bằng cách liệt kê các phần tử, rồi tính tổng tất cả các phần tử của tập hợp $P$.", bold_prefix="d) ", indent_cm=0.5)

    add_p_math(doc, r"(1,0 điểm) Chi đội lớp 6A chuẩn bị $84$ quyển vở, $60$ cây bút bi và $36$ chiếc thước kẻ để chia đều thành các phần quà tặng học sinh có hoàn cảnh khó khăn sao cho số vở, bút bi và thước kẻ ở mỗi phần quà là như nhau. Hỏi có thể chia được nhiều nhất bao nhiêu phần quà? Khi đó mỗi phần quà có bao nhiêu quyển vở, cây bút bi và chiếc thước kẻ?", bold_prefix="Bài 3. ", space_before=4)

    add_p_math(doc, r"(1,5 điểm) Một khu vườn hình thang cân $ABCD$ có đáy nhỏ $AB = 12\text{ m}$, đáy lớn $CD = 24\text{ m}$, chiều cao $AH = 8\text{ m}$ và hai cạnh bên $AD = BC = 10\text{ m}$ (như hình vẽ). Bên trong khu vườn, người ta đào một ao cá hình vuông $EFGK$ có cạnh $5\text{ m}$, phần đất còn lại dùng để trồng rau.", bold_prefix="Bài 4. ", space_before=4)
    add_centered_image(doc, "dp_b4.png", width_cm=11.0)
    add_p_math(doc, r"Tính chu vi và diện tích khu vườn hình thang cân $ABCD$.", bold_prefix="a) ", indent_cm=0.5)
    add_p_math(doc, r"Tính diện tích ao cá hình vuông $EFGK$ và diện tích phần đất trồng rau.", bold_prefix="b) ", indent_cm=0.5)
    add_p_math(doc, r"Người ta làm hàng rào bao quanh khu vườn với chi phí $150\text{ }000$ đồng/$\text{m}$ và chi phí mua giống rau là $20\text{ }000$ đồng/$\text{m}^2$. Tính tổng số tiền cần chi trả.", bold_prefix="c) ", indent_cm=0.5)

    add_p_math(doc, r"(1,0 điểm) Tại một xưởng thủ công mĩ nghệ, quy định tính tiền công cho người thợ như sau: mỗi sản phẩm đạt chuẩn được tính $+25\text{ }000$ đồng, mỗi sản phẩm bị lỗi bị trừ $-15\text{ }000$ đồng.", bold_prefix="Bài 5. ", space_before=4, keep_with_next=True)
    add_p_math(doc, r"Tuần qua cô Hoa làm được $40$ sản phẩm đạt chuẩn và $4$ sản phẩm bị lỗi. Tính số tiền công tuần qua cô Hoa nhận được.", bold_prefix="a) ", indent_cm=0.5)
    add_p_math(doc, r"Trong cả tháng, anh Nam làm tổng cộng $120$ sản phẩm và thực lĩnh $2\text{ }400\text{ }000$ đồng tiền công. Hỏi anh Nam đã làm được bao nhiêu sản phẩm đạt chuẩn và bao nhiêu sản phẩm bị lỗi?", bold_prefix="b) ", indent_cm=0.5)

    add_end_marker(doc)

    mcq_ans = ["C", "A", "D", "B", "B", "D", "C", "A", "A", "B", "D", "C"]
    tl_rows = [
        ("Bài 1a\n(0,5 đ)", [
            (r"$M = \{1; 2; 3; 4; 5; 6\}$", "0,50"),
        ]),
        ("Bài 1b\n(0,5 đ)", [
            (r"Sắp xếp theo thứ tự giảm dần: $21; 15; 0; -9; -34; -62$.", "0,50"),
        ]),
        ("Bài 1c\n(0,5 đ)", [
            (r"Số đối của $-49$ là $49$.", "0,25"),
            (r"Số đối của $73$ là $-73$.", "0,25"),
        ]),
        ("Bài 2a\n(0,5 đ)", [
            (r"$(-64) \cdot 28 - 64 \cdot 72 + 400 = (-64) \cdot 28 + (-64) \cdot 72 + 400 = (-64) \cdot (28 + 72) + 400$", "0,25"),
            (r"$= (-64) \cdot 100 + 400 = -6400 + 400 = -6000$", "0,25"),
        ]),
        ("Bài 2b\n(0,5 đ)", [
            (r"$3^6 : 3^4 + 2^4 \cdot [38 - (9 - 3)^2] - 2027^0 = 3^2 + 16 \cdot [38 - 6^2] - 1$", "0,25"),
            (r"$= 9 + 16 \cdot [38 - 36] - 1 = 9 + 16 \cdot 2 - 1 = 9 + 32 - 1 = 40$", "0,25"),
        ]),
        ("Bài 2c\n(0,5 đ)", [
            ("Các hình có trục đối xứng là: Hình 1, Hình 2, Hình 3.", "0,25"),
            ("Các hình có tâm đối xứng là: Hình 2, Hình 3, Hình 4.", "0,25"),
        ]),
        ("Bài 2d\n(0,5 đ)", [
            (r"$P = \{-3; -2; -1; 0; 1; 2\}$", "0,25"),
            (r"Tổng các phần tử của $P$: $(-3) + (-2) + (-1) + 0 + 1 + 2 = (-3) + [(-2) + 2] + [(-1) + 1] + 0 = -3$.", "0,25"),
        ]),
        ("Bài 3\n(1,0 đ)", [
            (r"Gọi số phần quà nhiều nhất có thể chia được là $x$ ($x \in \mathbb{N}^*$)." + "\n" +
             r"Theo đề bài: $84 \vdots x$, $60 \vdots x$, $36 \vdots x$ và $x$ lớn nhất nên $x = \text{ƯCLN}(84, 60, 36)$.", "0,25"),
            (r"Ta có: $84 = 2^2 \cdot 3 \cdot 7$; $60 = 2^2 \cdot 3 \cdot 5$; $36 = 2^2 \cdot 3^2$.", "0,25"),
            (r"Suy ra $x = \text{ƯCLN}(84, 60, 36) = 2^2 \cdot 3 = 12$." + "\n" +
             r"Vậy có thể chia được nhiều nhất $12$ phần quà.", "0,25"),
            (r"Khi đó mỗi phần quà có:" + "\n" +
             r"$84 : 12 = 7$ (quyển vở); $60 : 12 = 5$ (cây bút bi); $36 : 12 = 3$ (chiếc thước kẻ).", "0,25"),
        ]),
        ("Bài 4a\n(0,5 đ)", [
            (r"Chu vi khu vườn hình thang cân $ABCD$ là: $12 + 24 + 10 + 10 = 56\text{ (m)}$.", "0,25"),
            (r"Diện tích khu vườn hình thang cân $ABCD$ là: $\frac{(12 + 24) \cdot 8}{2} = 144\text{ (m}^2\text{)}$.", "0,25"),
        ]),
        ("Bài 4b\n(0,5 đ)", [
            (r"Diện tích ao cá hình vuông $EFGK$ là: $5^2 = 25\text{ (m}^2\text{)}$.", "0,25"),
            (r"Diện tích phần đất trồng rau là: $144 - 25 = 119\text{ (m}^2\text{)}$.", "0,25"),
        ]),
        ("Bài 4c\n(0,5 đ)", [
            (r"Chi phí làm hàng rào là: $56 \cdot 150\text{ }000 = 8\text{ }400\text{ }000$ (đồng)." + "\n" +
             r"Chi phí mua giống rau là: $119 \cdot 20\text{ }000 = 2\text{ }380\text{ }000$ (đồng).", "0,25"),
            (r"Tổng số tiền cần chi trả là: $8\text{ }400\text{ }000 + 2\text{ }380\text{ }000 = 10\text{ }780\text{ }000$ (đồng).", "0,25"),
        ]),
        ("Bài 5a\n(0,4 đ)", [
            (r"Số tiền công tuần qua cô Hoa nhận được là:" + "\n" +
             r"$40 \cdot 25\text{ }000 + 4 \cdot (-15\text{ }000) = 1\text{ }000\text{ }000 - 60\text{ }000 = 940\text{ }000$ (đồng).", "0,40"),
        ]),
        ("Bài 5b\n(0,6 đ)", [
            (r"Giả sử cả $120$ sản phẩm của anh Nam đều đạt chuẩn thì tiền công là: $120 \cdot 25\text{ }000 = 3\text{ }000\text{ }000$ (đồng)." + "\n" +
             r"Số tiền công thực lĩnh ít hơn giả sử là: $3\text{ }000\text{ }000 - 2\text{ }400\text{ }000 = 600\text{ }000$ (đồng).", "0,20"),
            (r"Mỗi lần thay $1$ sản phẩm đạt chuẩn bằng $1$ sản phẩm bị lỗi, tiền công bị giảm đi:" + "\n" +
             r"$25\text{ }000 - (-15\text{ }000) = 40\text{ }000$ (đồng).", "0,20"),
            (r"Số sản phẩm bị lỗi là: $600\text{ }000 : 40\text{ }000 = 15$ (sản phẩm)." + "\n" +
             r"Số sản phẩm đạt chuẩn là: $120 - 15 = 105$ (sản phẩm)." + "\n" +
             r"Vậy anh Nam làm được $105$ sản phẩm đạt chuẩn và $15$ sản phẩm bị lỗi.", "0,20"),
        ]),
    ]
    add_answer_key_section(doc, "ĐỀ DỰ PHÒNG", mcq_ans, 0.25, tl_rows, "7,0")

    out_path = os.path.join(OUT_DIR, "De_Thi_Du_Phong_Va_Dap_An_Toan_6_HKI_2026_2027.docx")
    doc.save(out_path)
    print("Saved:", out_path)


# ==============================================================================
# 3. BUILD ĐỀ DÀNH CHO HỌC SINH HÒA NHẬP TOÁN 6 (6 TN + 3 TL ĐƠN GIẢN)
# ==============================================================================
def build_de_hoa_nhap():
    doc = setup_document("Môn: Toán 6 (Hòa nhập)")
    add_masthead(doc, "ĐỀ DÀNH CHO HS HÒA NHẬP", "Môn: Toán – Lớp 6")

    add_section_heading(doc, "I. PHẦN TRẮC NGHIỆM (3,0 điểm)")
    add_p_math(doc, "Em hãy khoanh tròn vào chữ cái đứng trước câu trả lời đúng nhất trong mỗi câu sau:", size_pt=11.5, italic=True, space_after=3)

    add_p_math(doc, r"Số phần tử của tập hợp $E = \{1; 3; 5; 7; 9\}$ là", bold_prefix="Câu 1. ")
    add_mcq_options(doc, [("A.", "$4$."), ("B.", "$5$."), ("C.", "$6$."), ("D.", "$9$.")])

    add_p_math(doc, r"Trong các số sau, số chia hết cho $5$ là", bold_prefix="Câu 2. ")
    add_mcq_options(doc, [("A.", "$23$."), ("B.", "$41$."), ("C.", "$65$."), ("D.", "$74$.")])

    add_p_math(doc, r"Số đối của số nguyên $-7$ là", bold_prefix="Câu 3. ")
    add_mcq_options(doc, [("A.", "$7$."), ("B.", "$-7$."), ("C.", "$0$."), ("D.", "$17$.")])

    add_p_math(doc, r"Trong các số nguyên $-6; 0; 4; -2$, số nguyên nhỏ nhất là", bold_prefix="Câu 4. ")
    add_mcq_options(doc, [("A.", "$0$."), ("B.", "$4$."), ("C.", "$-2$."), ("D.", "$-6$.")])

    add_p_math(doc, "Trong các hình vẽ dưới đây, hình nào là hình vuông?", bold_prefix="Câu 5. ")
    add_centered_image(doc, "hn_c5.png", width_cm=14.0)
    add_mcq_options(doc, [("A.", "Hình 1."), ("B.", "Hình 2."), ("C.", "Hình 3."), ("D.", "Hình 4.")])

    add_p_math(doc, "Trong các chữ cái in hoa sau (viết theo nét chuẩn đối xứng), chữ cái có trục đối xứng là", bold_prefix="Câu 6. ")
    add_mcq_options(doc, [("A.", "Chữ A."), ("B.", "Chữ N."), ("C.", "Chữ S."), ("D.", "Chữ Z.")])

    # II. TỰ LUẬN (3 câu đơn giản — 7,0 điểm)
    add_section_heading(doc, "II. PHẦN TỰ LUẬN (7,0 điểm)")

    add_p_math(doc, "(2,5 điểm)", bold_prefix="Bài 1. ", space_before=4)
    add_p_math(doc, r"Viết tập hợp $A$ gồm các số tự nhiên nhỏ hơn $6$ bằng cách liệt kê các phần tử.", bold_prefix="a) ", indent_cm=0.5)
    add_p_math(doc, r"Sắp xếp các số nguyên sau theo thứ tự tăng dần: $-4; 3; 0; -8; 5$.", bold_prefix="b) ", indent_cm=0.5)
    add_p_math(doc, r"Tìm số đối của các số $12$ và $-9$.", bold_prefix="c) ", indent_cm=0.5)

    add_p_math(doc, "(2,5 điểm) Thực hiện các phép tính sau:", bold_prefix="Bài 2. ", space_before=4)
    add_p_math(doc, r"$25 + 17 + 75$", bold_prefix="a) ", indent_cm=0.5)
    add_p_math(doc, r"$(-6) + (-4)$", bold_prefix="b) ", indent_cm=0.5)
    add_p_math(doc, r"$3 \cdot (-5) + 20$", bold_prefix="c) ", indent_cm=0.5)

    add_p_math(doc, r"(2,0 điểm) Một mảnh giấy hình chữ nhật $ABCD$ có chiều dài $8\text{ cm}$ và chiều rộng $5\text{ cm}$ (như hình vẽ).", bold_prefix="Bài 3. ", space_before=4, keep_with_next=True)
    add_centered_image(doc, "hn_b3.png", width_cm=8.5)
    add_p_math(doc, "Tính chu vi của mảnh giấy hình chữ nhật đó.", bold_prefix="a) ", indent_cm=0.5)
    add_p_math(doc, "Tính diện tích của mảnh giấy hình chữ nhật đó.", bold_prefix="b) ", indent_cm=0.5)

    add_end_marker(doc)

    mcq_ans = ["B", "C", "A", "D", "B", "A"]
    tl_rows = [
        ("Bài 1a\n(1,0 đ)", [
            (r"$A = \{0; 1; 2; 3; 4; 5\}$", "1,00"),
        ]),
        ("Bài 1b\n(1,0 đ)", [
            (r"Sắp xếp theo thứ tự tăng dần: $-8; -4; 0; 3; 5$.", "1,00"),
        ]),
        ("Bài 1c\n(0,5 đ)", [
            (r"Số đối của $12$ là $-12$.", "0,25"),
            (r"Số đối của $-9$ là $9$.", "0,25"),
        ]),
        ("Bài 2a\n(0,75 đ)", [
            (r"$25 + 17 + 75 = (25 + 75) + 17 = 100 + 17$", "0,50"),
            (r"$= 117$", "0,25"),
        ]),
        ("Bài 2b\n(0,75 đ)", [
            (r"$(-6) + (-4) = -(6 + 4)$", "0,50"),
            (r"$= -10$", "0,25"),
        ]),
        ("Bài 2c\n(1,0 đ)", [
            (r"$3 \cdot (-5) + 20 = -15 + 20$", "0,50"),
            (r"$= 5$", "0,50"),
        ]),
        ("Bài 3a\n(1,0 đ)", [
            (r"Chu vi của mảnh giấy hình chữ nhật là:", "0,25"),
            (r"$2 \cdot (8 + 5) = 2 \cdot 13 = 26\text{ (cm)}$.", "0,75"),
        ]),
        ("Bài 3b\n(1,0 đ)", [
            (r"Diện tích của mảnh giấy hình chữ nhật là:", "0,25"),
            (r"$8 \cdot 5 = 40\text{ (cm}^2\text{)}$.", "0,75"),
        ]),
    ]
    add_answer_key_section(doc, "ĐỀ DÀNH CHO HỌC SINH HÒA NHẬP", mcq_ans, 0.50, tl_rows, "7,0")

    out_path = os.path.join(OUT_DIR, "De_Thi_Hoa_Nhap_Va_Dap_An_Toan_6_HKI_2026_2027.docx")
    doc.save(out_path)
    print("Saved:", out_path)


if __name__ == '__main__':
    build_de_chinh_thuc()
    build_de_du_phong()
    build_de_hoa_nhap()
