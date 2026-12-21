# -*- coding: utf-8 -*-
import os
import sys
import docx
from docx.shared import Cm, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL

sys.path.insert(0, os.path.abspath(r'TROLYTHIEN\TEMP\08.12\bo_de_toan6'))
import build_toan6_exams as T

T.FIG_DIR = os.path.abspath(r'TROLYTHIEN\TEMP\08.12\bo_de_toan9\figs')
OUT_DIR = os.path.abspath(r'TROLYTHIEN\4_DUYET_DE\Ket_qua\08.12\Bo_De_Thi_Toan_9_HKI_2026_2027')
os.makedirs(OUT_DIR, exist_ok=True)

def setup_compact_doc_9(subject_footer="Môn: Toán 9"):
    doc = T.setup_document(subject_footer)
    sec = doc.sections[0]
    sec.top_margin = Cm(1.25)
    sec.bottom_margin = Cm(1.25)
    sec.left_margin = Cm(1.5)
    sec.right_margin = Cm(1.5)
    sec.header_distance = Cm(0.55)
    sec.footer_distance = Cm(0.55)
    # Resize header & footer tables to 18.0 cm (21.0 - 1.5 - 1.5)
    htbl = sec.header.tables[0]
    htbl.columns[0].width = Cm(9.0)
    htbl.columns[1].width = Cm(9.0)
    ftbl = sec.footer.tables[0]
    ftbl.columns[0].width = Cm(7.2)
    ftbl.columns[1].width = Cm(4.5)
    ftbl.columns[2].width = Cm(6.3)
    style = doc.styles['Normal']
    style.font.size = Pt(11)
    style.paragraph_format.line_spacing = 1.08
    style.paragraph_format.space_after = Pt(1)
    return doc

def add_masthead_9_compact(doc, exam_label):
    tbl = doc.add_table(rows=1, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    T.set_table_grid_borders(tbl, color="404040", sz="4")
    c0, c1 = tbl.cell(0, 0), tbl.cell(0, 1)
    c0.width = Cm(6.6)
    c1.width = Cm(11.4)
    T.set_cell_margins(c0, 35, 35, 60, 60)
    T.set_cell_margins(c1, 35, 35, 60, 60)
    c0.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    c1.vertical_alignment = WD_ALIGN_VERTICAL.CENTER

    p0 = c0.paragraphs[0]
    p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p0.paragraph_format.space_after = Pt(0)
    p0.paragraph_format.line_spacing = 1.05
    T.format_run(p0.add_run("UBND XÃ XUÂN ĐÔNG\n"), size_pt=10.5)
    T.format_run(p0.add_run("TRƯỜNG THCS TRẦN PHÚ\n"), size_pt=11, bold=True)
    T.format_run(p0.add_run(exam_label), size_pt=10.5, bold=True)

    p1 = c1.paragraphs[0]
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p1.paragraph_format.space_after = Pt(0)
    p1.paragraph_format.line_spacing = 1.05
    T.format_run(p1.add_run("KIỂM TRA ĐÁNH GIÁ CUỐI HỌC KÌ I – NĂM HỌC 2026 – 2027\n"), size_pt=11.5, bold=True)
    T.format_run(p1.add_run("Môn: Toán – Lớp 9  |  "), size_pt=11, bold=True)
    T.format_run(p1.add_run("Thời gian: 90 phút (không kể thời gian giao đề)"), size_pt=10.5, italic=True)

    p_st = doc.add_paragraph()
    p_st.paragraph_format.space_before = Pt(2)
    p_st.paragraph_format.space_after = Pt(2)
    T.format_run(p_st.add_run("Họ và tên học sinh: ........................................................................   Lớp: 9/....   SBD: ............"), size_pt=11)

def add_sec_hd(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(1.5)
    p.paragraph_format.keep_with_next = True
    T.format_run(p.add_run(text), size_pt=11.5, bold=True)
    return p

def add_p(container, text, bold_prefix="", size_pt=11, sb=1, sa=1, indent_cm=0, italic=False, keep_with_next=False):
    p = container.add_paragraph()
    p.paragraph_format.line_spacing = 1.08
    p.paragraph_format.space_before = Pt(sb)
    p.paragraph_format.space_after = Pt(sa)
    if keep_with_next:
        p.paragraph_format.keep_with_next = True
    if indent_cm:
        p.paragraph_format.left_indent = Cm(indent_cm)
    if bold_prefix:
        T.format_run(p.add_run(bold_prefix), size_pt=size_pt, bold=True)
    T.add_text_with_math(p, text, default_size_pt=size_pt, italic=italic)
    return p

def add_mcq_compact(container, opts, cols=4, total_w_cm=18.0, size_pt=11):
    if cols == 4:
        tbl = container.add_table(rows=1, cols=4)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        T.set_table_no_borders(tbl)
        w = Cm(total_w_cm / 4)
        for idx, (lbl, txt) in enumerate(opts):
            c = tbl.cell(0, idx)
            c.width = w
            T.set_cell_margins(c, 8, 12, 25, 25)
            p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.05
            T.format_run(p.add_run(lbl + " "), size_pt=size_pt, bold=True)
            T.add_text_with_math(p, txt, default_size_pt=size_pt)
        T.prevent_row_split(tbl.rows[0])
    else:
        tbl = container.add_table(rows=2, cols=2)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        T.set_table_no_borders(tbl)
        w = Cm(total_w_cm / 2)
        for idx, (lbl, txt) in enumerate(opts):
            c = tbl.cell(idx // 2, idx % 2)
            c.width = w
            T.set_cell_margins(c, 8, 12, 25, 25)
            p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.05
            if idx < 2:
                p.paragraph_format.keep_with_next = True
            T.format_run(p.add_run(lbl + " "), size_pt=size_pt, bold=True)
            T.add_text_with_math(p, txt, default_size_pt=size_pt)
        for r in tbl.rows:
            T.prevent_row_split(r)

def add_mcq_with_side_fig(doc, prefix, stem, opts, fig_name, fig_w_cm=3.8, opt_cols=2):
    tbl = doc.add_table(rows=1, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    T.set_table_no_borders(tbl)
    T.prevent_row_split(tbl.rows[0])
    left_w = 18.0 - (fig_w_cm + 0.6)
    c0, c1 = tbl.cell(0, 0), tbl.cell(0, 1)
    c0.width = Cm(left_w)
    c1.width = Cm(fig_w_cm + 0.6)
    c0.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    c1.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    T.set_cell_margins(c0, 10, 10, 0, 40)
    T.set_cell_margins(c1, 10, 10, 20, 0)

    p0 = c0.paragraphs[0]
    p0.paragraph_format.line_spacing = 1.08
    p0.paragraph_format.space_after = Pt(2)
    T.format_run(p0.add_run(prefix), size_pt=11, bold=True)
    T.add_text_with_math(p0, stem, default_size_pt=11)
    add_mcq_compact(c0, opts, cols=opt_cols, total_w_cm=left_w - 0.1, size_pt=11)

    p1 = c1.paragraphs[0]
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p1.paragraph_format.space_after = Pt(0)
    p1.add_run().add_picture(os.path.join(T.FIG_DIR, fig_name), width=Cm(fig_w_cm))

def add_problem_with_side_fig(doc, prefix, stem, subitems, fig_name, fig_w_cm=5.6):
    tbl = doc.add_table(rows=1, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    T.set_table_no_borders(tbl)
    T.prevent_row_split(tbl.rows[0])
    left_w = 18.0 - (fig_w_cm + 0.5)
    c0, c1 = tbl.cell(0, 0), tbl.cell(0, 1)
    c0.width = Cm(left_w)
    c1.width = Cm(fig_w_cm + 0.5)
    c0.vertical_alignment = WD_ALIGN_VERTICAL.TOP
    c1.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    T.set_cell_margins(c0, 15, 15, 0, 50)
    T.set_cell_margins(c1, 15, 15, 20, 0)

    p0 = c0.paragraphs[0]
    p0.paragraph_format.line_spacing = 1.08
    p0.paragraph_format.space_after = Pt(1.5)
    T.format_run(p0.add_run(prefix), size_pt=11, bold=True)
    T.add_text_with_math(p0, stem, default_size_pt=11)
    for spref, stxt in subitems:
        add_p(c0, stxt, bold_prefix=spref, size_pt=11, sb=1, sa=1, indent_cm=0.35)

    p1 = c1.paragraphs[0]
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p1.paragraph_format.space_after = Pt(0)
    p1.add_run().add_picture(os.path.join(T.FIG_DIR, fig_name), width=Cm(fig_w_cm))

def add_3col_row(doc, items):
    tbl = doc.add_table(rows=1, cols=3)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    T.set_table_no_borders(tbl)
    T.prevent_row_split(tbl.rows[0])
    widths = [Cm(6.4), Cm(5.6), Cm(6.0)]
    for idx, (pref, txt) in enumerate(items):
        c = tbl.cell(0, idx)
        c.width = widths[idx]
        c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        T.set_cell_margins(c, 10, 12, 30, 30)
        p = c.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        T.format_run(p.add_run(pref), size_pt=11, bold=True)
        T.add_text_with_math(p, txt, default_size_pt=11)

def add_end_compact(doc):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(1)
    T.format_run(p.add_run("————— HẾT —————"), size_pt=11, bold=True)
    p2 = doc.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p2.paragraph_format.space_after = Pt(0)
    T.format_run(p2.add_run("(Học sinh không được sử dụng tài liệu; giám thị không giải thích gì thêm)"), size_pt=10, italic=True)

def add_answer_key_9(doc, exam_title, mcq_answers, mcq_pt_each, tl_rows, total_tl_str="7,0"):
    doc.add_page_break()
    p_hd = doc.add_paragraph()
    p_hd.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_hd.paragraph_format.space_after = Pt(2)
    T.format_run(p_hd.add_run("HƯỚNG DẪN CHẤM VÀ THANG ĐIỂM CHI TIẾT\n"), size_pt=12.5, bold=True)
    T.format_run(p_hd.add_run(f"{exam_title} – MÔN TOÁN LỚP 9 – HỌC KÌ I (2026 – 2027)"), size_pt=11, bold=True, italic=True)

    n_mcq = len(mcq_answers)
    mcq_total = n_mcq * mcq_pt_each
    tot_str = f"{mcq_total:.1f}".replace('.', ',')
    each_str = f"{mcq_pt_each:.2f}".replace('.', ',')
    add_sec_hd(doc, f"I. PHẦN TRẮC NGHIỆM ({tot_str} điểm — Mỗi câu trả lời đúng được {each_str} điểm)")

    tbl_m = doc.add_table(rows=2, cols=n_mcq + 1)
    tbl_m.alignment = WD_TABLE_ALIGNMENT.CENTER
    T.set_table_grid_borders(tbl_m)
    col_w = Cm(16.0 / n_mcq)
    headers = ["Câu"] + [str(i + 1) for i in range(n_mcq)]
    vals = ["Đáp án"] + mcq_answers
    for ci in range(n_mcq + 1):
        c_top, c_bot = tbl_m.cell(0, ci), tbl_m.cell(1, ci)
        w = Cm(2.0) if ci == 0 else col_w
        c_top.width = w
        c_bot.width = w
        T.set_cell_margins(c_top, 35, 35, 20, 20)
        T.set_cell_margins(c_bot, 35, 35, 20, 20)
        T.set_cell_shading(c_top, "E8EEF5")
        if ci == 0:
            T.set_cell_shading(c_bot, "F2F2F2")
        pt = c_top.paragraphs[0]
        pt.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pt.paragraph_format.space_after = Pt(0)
        T.format_run(pt.add_run(headers[ci]), size_pt=10.5, bold=True)
        pb = c_bot.paragraphs[0]
        pb.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pb.paragraph_format.space_after = Pt(0)
        T.format_run(pb.add_run(vals[ci]), size_pt=11, bold=True)
    T.prevent_row_split(tbl_m.rows[0])
    T.prevent_row_split(tbl_m.rows[1])

    add_sec_hd(doc, f"II. PHẦN TỰ LUẬN ({total_tl_str} điểm)")

    tbl_t = doc.add_table(rows=1, cols=3)
    tbl_t.alignment = WD_TABLE_ALIGNMENT.CENTER
    T.set_table_grid_borders(tbl_t)
    widths = [Cm(2.1), Cm(14.0), Cm(1.9)]
    hdr_row = tbl_t.rows[0]
    T.repeat_header_row(hdr_row)
    T.prevent_row_split(hdr_row)
    for ci, htxt in enumerate(["Bài / Ý", "Nội dung đáp án chi tiết", "Điểm"]):
        cell = hdr_row.cells[ci]
        cell.width = widths[ci]
        T.set_cell_shading(cell, "E8EEF5")
        T.set_cell_margins(cell, 45, 45, 60, 60)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(0)
        T.format_run(p.add_run(htxt), size_pt=11, bold=True)

    for label, steps in tl_rows:
        first_row_idx = len(tbl_t.rows)
        for s_idx, (content, pt_str) in enumerate(steps):
            r = tbl_t.add_row()
            T.prevent_row_split(r)
            for ci in range(3):
                r.cells[ci].width = widths[ci]
                T.set_cell_margins(r.cells[ci], 35, 35, 60, 60)
                r.cells[ci].vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            if s_idx == 0:
                p0 = r.cells[0].paragraphs[0]
                p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p0.paragraph_format.space_after = Pt(0)
                T.format_run(p0.add_run(label), size_pt=10.5, bold=True)
            c1 = r.cells[1]
            p1 = c1.paragraphs[0]
            p1.paragraph_format.space_after = Pt(1)
            p1.paragraph_format.line_spacing = 1.1
            lines = content.split('\n')
            T.add_text_with_math(p1, lines[0], default_size_pt=11)
            for extra in lines[1:]:
                add_p(c1, extra, size_pt=11, sb=0.5, sa=0.5)
            p2 = r.cells[2].paragraphs[0]
            p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p2.paragraph_format.space_after = Pt(0)
            T.format_run(p2.add_run(pt_str), size_pt=10.5, bold=True)
        if len(steps) > 1:
            tbl_t.cell(first_row_idx, 0).merge(tbl_t.cell(first_row_idx + len(steps) - 1, 0))

    rtot = tbl_t.add_row()
    T.prevent_row_split(rtot)
    rtot.cells[0].merge(rtot.cells[1])
    T.set_cell_shading(rtot.cells[0], "F2F2F2")
    T.set_cell_shading(rtot.cells[2], "F2F2F2")
    T.set_cell_margins(rtot.cells[0], 45, 45, 60, 60)
    T.set_cell_margins(rtot.cells[2], 45, 45, 60, 60)
    pt0 = rtot.cells[0].paragraphs[0]
    pt0.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    pt0.paragraph_format.space_after = Pt(0)
    T.format_run(pt0.add_run("TỔNG ĐIỂM PHẦN TỰ LUẬN (Toàn bài: 10,0 điểm)"), size_pt=11, bold=True)
    pt2 = rtot.cells[2].paragraphs[0]
    pt2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pt2.paragraph_format.space_after = Pt(0)
    T.format_run(pt2.add_run(f"{total_tl_str} đ"), size_pt=11, bold=True)

    p_note = doc.add_paragraph()
    p_note.paragraph_format.space_before = Pt(4)
    p_note.paragraph_format.space_after = Pt(5)
    T.format_run(p_note.add_run("Lưu ý chung: "), size_pt=10.5, bold=True, italic=True)
    T.format_run(p_note.add_run("Học sinh giải theo cách khác nhưng lập luận chặt chẽ, kết quả chính xác vẫn cho điểm tối đa tương ứng từng phần. Bài hình học không vẽ hình hoặc vẽ hình sai cơ bản không chấm điểm."), size_pt=10.5, italic=True)

    sig = doc.add_table(rows=1, cols=2)
    sig.alignment = WD_TABLE_ALIGNMENT.CENTER
    T.set_table_no_borders(sig)
    sig.columns[0].width = Cm(9.0)
    sig.columns[1].width = Cm(9.0)
    s0 = sig.cell(0, 0).paragraphs[0]
    s0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    T.format_run(s0.add_run("DUYỆT CỦA TỔ TRƯỞNG CHUYÊN MÔN\n\n\n"), size_pt=11, bold=True)
    T.format_run(s0.add_run("Hoàng Tấn Thiên"), size_pt=11, bold=True)
    s1 = sig.cell(0, 1).paragraphs[0]
    s1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    T.format_run(s1.add_run("GIÁO VIÊN RA ĐỀ\n\n\n"), size_pt=11, bold=True)
    T.format_run(s1.add_run("..........................................."), size_pt=11, italic=True)
    T.prevent_row_split(sig.rows[0])


# ==============================================================================
# 1. ĐỀ THI CHÍNH THỨC TOÁN 9 (GỌN TRONG ĐÚNG 2 TRANG A4!)
# ==============================================================================
def build_t9_chinh_thuc():
    doc = setup_compact_doc_9("Môn: Toán 9")
    add_masthead_9_compact(doc, "ĐỀ CHÍNH THỨC")

    add_sec_hd(doc, "I. PHẦN TRẮC NGHIỆM (3,0 điểm) — Khoanh tròn chữ cái trước câu trả lời đúng nhất:")

    add_p(doc, r"Điều kiện xác định của phương trình $\frac{3}{x - 5} + \frac{1}{x + 2} = 2$ là", bold_prefix="Câu 1. ", keep_with_next=True)
    add_mcq_compact(doc, [
        ("A.", r"$x \ne 5$."),
        ("B.", r"$x \ne 5$ và $x \ne -2$."),
        ("C.", r"$x \ne -5$ và $x \ne 2$."),
        ("D.", r"$x \ne -2$.")
    ], cols=4)

    add_p(doc, "Phương trình nào sau đây là phương trình bậc nhất hai ẩn?", bold_prefix="Câu 2. ", keep_with_next=True)
    add_mcq_compact(doc, [
        ("A.", r"$x^2 + 2y = 1$."),
        ("B.", r"$0x + 0y = 4$."),
        ("C.", r"$xy - y = 3$."),
        ("D.", r"$3x - 2y = 5$.")
    ], cols=4)

    add_p(doc, r"Cặp số $(2; -1)$ là nghiệm của hệ phương trình nào sau đây?", bold_prefix="Câu 3. ", keep_with_next=True)
    add_mcq_compact(doc, [
        ("A.", r"$\begin{cases} x + y = 1 \\ 2x - y = 5 \end{cases}$"),
        ("B.", r"$\begin{cases} x - y = 1 \\ 2x + y = 5 \end{cases}$"),
        ("C.", r"$\begin{cases} x + y = 3 \\ x - y = 1 \end{cases}$"),
        ("D.", r"$\begin{cases} 2x + y = 1 \\ x - 2y = 0 \end{cases}$")
    ], cols=4)

    add_p(doc, r"Cho hai số thực $a, b$ thỏa mãn $a < b$. Khẳng định nào sau đây là sai?", bold_prefix="Câu 4. ", keep_with_next=True)
    add_mcq_compact(doc, [
        ("A.", r"$a + 5 < b + 5$."),
        ("B.", r"$3a < 3b$."),
        ("C.", r"$-2a < -2b$."),
        ("D.", r"$a - 4 < b - 4$.")
    ], cols=4)

    add_p(doc, r"Nghiệm của bất phương trình $3x - 9 > 0$ là", bold_prefix="Câu 5. ", keep_with_next=True)
    add_mcq_compact(doc, [("A.", r"$x > 3$."), ("B.", r"$x < 3$."), ("C.", r"$x \ge 3$."), ("D.", r"$x > -3$.")], cols=4)

    add_p(doc, r"Căn bậc ba của $-64$ là", bold_prefix="Câu 6. ", keep_with_next=True)
    add_mcq_compact(doc, [("A.", "$4$."), ("B.", "$8$."), ("C.", "$-8$."), ("D.", "$-4$.")], cols=4)

    add_p(doc, r"Điều kiện xác định của căn thức $\sqrt{2x - 6}$ là", bold_prefix="Câu 7. ", keep_with_next=True)
    add_mcq_compact(doc, [("A.", r"$x > 3$."), ("B.", r"$x \ge 3$."), ("C.", r"$x \le 3$."), ("D.", r"$x \ge -3$.")], cols=4)

    add_p(doc, r"Giá trị của biểu thức $\sqrt{(3 - \sqrt{10})^2}$ là", bold_prefix="Câu 8. ", keep_with_next=True)
    add_mcq_compact(doc, [("A.", r"$3 - \sqrt{10}$."), ("B.", r"$3 + \sqrt{10}$."), ("C.", r"$\sqrt{10} - 3$."), ("D.", r"$1$.")], cols=4)

    add_mcq_with_side_fig(
        doc, "Câu 9. ",
        r"Cho tam giác $MNP$ vuông tại $M$ có độ dài các cạnh như hình vẽ bên. Giá trị của $\sin P$ bằng",
        [("A.", r"$\frac{4}{5}$."), ("B.", r"$\frac{3}{4}$."), ("C.", r"$\frac{3}{5}$."), ("D.", r"$\frac{4}{3}$.")],
        "t9_ct_c9.png", fig_w_cm=3.6, opt_cols=4
    )

    add_p(doc, r"Cho hai góc nhọn $\alpha$ và $\beta$ phụ nhau ($\alpha + \beta = 90^\circ$). Khẳng định nào sau đây là đúng?", bold_prefix="Câu 10. ", keep_with_next=True)
    add_mcq_compact(doc, [
        ("A.", r"$\sin\alpha = \cos\beta$."),
        ("B.", r"$\sin\alpha = \sin\beta$."),
        ("C.", r"$\tan\alpha = \tan\beta$."),
        ("D.", r"$\cos\alpha = \cos\beta$.")
    ], cols=4)

    add_mcq_with_side_fig(
        doc, "Câu 11. ",
        r"Cho đường tròn $(O; 5\text{ cm})$ và góc ở tâm $\widehat{AOB} = 120^\circ$ (như hình vẽ bên). Số đo cung nhỏ $\wideparen{AB}$ bằng",
        [("A.", r"$60^\circ$."), ("B.", r"$240^\circ$."), ("C.", r"$90^\circ$."), ("D.", r"$120^\circ$.")],
        "t9_ct_c11.png", fig_w_cm=3.1, opt_cols=4
    )

    add_p(doc, r"Cho hai đường tròn $(O; 7\text{ cm})$ và $(O'; 4\text{ cm})$ có khoảng cách hai tâm $OO' = 9\text{ cm}$. Vị trí tương đối của hai đường tròn đó là", bold_prefix="Câu 12. ", keep_with_next=True)
    add_mcq_compact(doc, [
        ("A.", "Tiếp xúc ngoài."),
        ("B.", "Cắt nhau."),
        ("C.", "Tiếp xúc trong."),
        ("D.", "Ở ngoài nhau.")
    ], cols=4)

    # II. TỰ LUẬN
    add_sec_hd(doc, "II. PHẦN TỰ LUẬN (7,0 điểm)")

    add_p(doc, "(1,5 điểm) Giải các phương trình, hệ phương trình và bất phương trình sau:", bold_prefix="Bài 1. ", sb=2, sa=1, keep_with_next=True)
    add_3col_row(doc, [
        ("a) ", r"$\frac{2}{x - 3} + \frac{1}{x + 3} = \frac{18}{x^2 - 9}$"),
        ("b) ", r"$\begin{cases} 2x + 3y = 11 \\ 3x - y = 11 \end{cases}$"),
        ("c) ", r"$4x - 5 \le 2(x + 3) + 1$"),
    ])

    add_p(doc, "(1,5 điểm)", bold_prefix="Bài 2. ", sb=2, sa=1, keep_with_next=True)
    add_p(doc, r"Tính giá trị của biểu thức: $A = \sqrt{48} - 2\sqrt{27} + \sqrt{75} - \sqrt[3]{27}$.", bold_prefix="a) ", indent_cm=0.35)
    add_p(doc, r"Rút gọn biểu thức: $P = \left(\frac{3}{\sqrt{x} - 1} + \frac{3}{\sqrt{x} + 1}\right) \cdot \frac{\sqrt{x} - 1}{\sqrt{x}}$ với $x > 0$ và $x \ne 1$.", bold_prefix="b) ", indent_cm=0.35)
    add_p(doc, r"Tìm tất cả các giá trị nguyên của $x$ để biểu thức $P$ nhận giá trị nguyên.", bold_prefix="c) ", indent_cm=0.35)

    add_p(doc, r"(1,0 điểm) Một xưởng may dự định sản xuất hai loại đồng phục học sinh gồm áo sơ mi và quần tây. Theo kế hoạch ban đầu, tổng số sản phẩm của cả hai loại là $500$ chiếc. Thực tế khi triển khai, do cải tiến dây chuyền nên số áo sơ mi làm vượt mức $10\%$ và số quần tây làm vượt mức $15\%$ so với kế hoạch, vì vậy cả xưởng đã hoàn thành tổng cộng $560$ sản phẩm.", bold_prefix="Bài 3. ", sb=3, sa=1, keep_with_next=True)
    add_p(doc, "Tính số áo sơ mi và số quần tây xưởng dự định sản xuất theo kế hoạch ban đầu.", bold_prefix="a) ", indent_cm=0.35)
    add_p(doc, r"Biết giá bán niêm yết mỗi chiếc áo sơ mi là $150\text{ }000$ đồng và mỗi chiếc quần tây là $200\text{ }000$ đồng. Nhà trường đặt mua toàn bộ số sản phẩm xưởng đã làm được ở thực tế. Xưởng áp dụng chính sách giảm $10\%$ cho phần tiền mua vượt quá $50\text{ }000\text{ }000$ đồng (phần $50\text{ }000\text{ }000$ đồng đầu tiên tính nguyên giá). Tính tổng số tiền thực tế nhà trường phải thanh toán.", bold_prefix="b) ", indent_cm=0.35)

    add_problem_with_side_fig(
        doc, "Bài 4. ",
        r"(2,0 điểm) Cho đường tròn $(O; 6\text{ cm})$ và điểm $M$ nằm ngoài đường tròn sao cho $OM = 12\text{ cm}$. Từ $M$, kẻ hai tiếp tuyến $MA, MB$ đến đường tròn $(O)$ ($A, B$ là các tiếp điểm). Gọi $H$ là giao điểm của $OM$ và $AB$ (hình vẽ).",
        [
            ("a) ", r"Chứng minh bốn điểm $M, A, O, B$ cùng thuộc một đường tròn. Xác định tâm và bán kính của đường tròn đó."),
            ("b) ", r"Chứng minh $OM \perp AB$ tại $H$ và tính độ dài các đoạn thẳng $MA$, $OH$, $AB$."),
            ("c) ", r"Tính chu vi và diện tích của tam giác $MAB$."),
        ],
        "t9_ct_b4.png", fig_w_cm=5.8
    )

    add_problem_with_side_fig(
        doc, "Bài 5. ",
        r"(1,0 điểm) Một ngọn hải đăng cao $AB = 45\text{ m}$ đặt thẳng đứng so với mực nước biển ($B$ là chân hải đăng). Một tàu du lịch đi thẳng về phía $B$. Tại $C$, người trên tàu nhìn lên đỉnh $A$ với góc nâng $\widehat{ACB} = 30^\circ$. Sau $2$ phút đi đều, tàu đến $D$ (giữa $B$ và $C$) nhìn lên $A$ với góc nâng $\widehat{ADB} = 45^\circ$ (hình vẽ).",
        [
            ("a) ", r"Tính khoảng cách $BD$ và $BC$ (làm tròn đến chữ số thập phân thứ nhất nếu cần)."),
            ("b) ", r"Tính vận tốc trung bình của tàu ($\text{m/phút}$, làm tròn đến chữ số thập phân thứ nhất). Biết quanh $B$ có vùng đá ngầm hình tròn tâm $B$, bán kính $R = 25\text{ m}$ và đèn hải đăng quét cảnh báo theo hình quạt tròn góc ở tâm $120^\circ$ hướng ra phía tàu. Tính diện tích mặt biển trong vùng đá ngầm được đèn quét tới (lấy $\pi \approx 3,14$, làm tròn đến hàng đơn vị)."),
        ],
        "t9_ct_b5.png", fig_w_cm=6.0
    )

    add_end_compact(doc)

    # Answer Key
    mcq_ans = ["B", "D", "A", "C", "A", "D", "B", "C", "C", "A", "D", "B"]
    tl_rows = [
        ("Bài 1a\n(0,5 đ)", [
            (r"ĐKXĐ: $x \ne 3$ và $x \ne -3$. Quy đồng và khử mẫu: $2(x + 3) + (x - 3) = 18$", "0,25"),
            (r"$3x + 3 = 18 \Rightarrow 3x = 15 \Rightarrow x = 5$ (thỏa mãn ĐKXĐ). Vậy phương trình có nghiệm $x = 5$.", "0,25"),
        ]),
        ("Bài 1b\n(0,5 đ)", [
            (r"Từ phương trình thứ hai: $y = 3x - 11$. Thế vào phương trình thứ nhất: $2x + 3(3x - 11) = 11 \Rightarrow 11x = 44 \Rightarrow x = 4$.", "0,25"),
            (r"Thay $x = 4$ được $y = 3 \cdot 4 - 11 = 1$. Vậy hệ phương trình có nghiệm duy nhất $(x; y) = (4; 1)$.", "0,25"),
        ]),
        ("Bài 1c\n(0,5 đ)", [
            (r"$4x - 5 \le 2x + 6 + 1 \Rightarrow 4x - 2x \le 7 + 5 \Rightarrow 2x \le 12$", "0,25"),
            (r"$\Rightarrow x \le 6$. Vậy nghiệm của bất phương trình là $x \le 6$.", "0,25"),
        ]),
        ("Bài 2a\n(0,5 đ)", [
            (r"$A = 4\sqrt{3} - 2 \cdot 3\sqrt{3} + 5\sqrt{3} - 3 = 4\sqrt{3} - 6\sqrt{3} + 5\sqrt{3} - 3$", "0,25"),
            (r"$A = 3\sqrt{3} - 3$", "0,25"),
        ]),
        ("Bài 2b\n(0,5 đ)", [
            (r"Với $x > 0, x \ne 1$: $P = \frac{3(\sqrt{x} + 1) + 3(\sqrt{x} - 1)}{(\sqrt{x} - 1)(\sqrt{x} + 1)} \cdot \frac{\sqrt{x} - 1}{\sqrt{x}} = \frac{6\sqrt{x}}{(\sqrt{x} - 1)(\sqrt{x} + 1)} \cdot \frac{\sqrt{x} - 1}{\sqrt{x}}$", "0,25"),
            (r"$P = \frac{6}{\sqrt{x} + 1}$", "0,25"),
        ]),
        ("Bài 2c\n(0,5 đ)", [
            (r"Với $x \in \mathbb{Z}, x > 0, x \ne 1$: để $P = \frac{6}{\sqrt{x} + 1} \in \mathbb{Z}$ thì $(\sqrt{x} + 1)$ là ước dương lớn hơn $1$ của $6$.", "0,25"),
            (r"Suy ra $\sqrt{x} + 1 \in \{2; 3; 6\} \Rightarrow \sqrt{x} \in \{1; 2; 5\} \Rightarrow x \in \{1; 4; 25\}$. Đối chiếu ĐKXĐ ($x \ne 1$) được $x \in \{4; 25\}$.", "0,25"),
        ]),
        ("Bài 3a\n(0,5 đ)", [
            (r"Gọi số áo sơ mi và số quần tây theo kế hoạch lần lượt là $x, y$ (chiếc; $x, y \in \mathbb{N}^*$)." + "\n" +
             r"Ta có hệ phương trình: $\begin{cases} x + y = 500 \\ 1,1x + 1,15y = 560 \end{cases}$", "0,25"),
            (r"Giải hệ thu được $x = 300$, $y = 200$ (thỏa mãn). Vậy theo kế hoạch cần may $300$ áo sơ mi và $200$ quần tây.", "0,25"),
        ]),
        ("Bài 3b\n(0,5 đ)", [
            (r"Số sản phẩm thực tế: $300 \cdot 1,1 = 330$ (áo sơ mi) và $200 \cdot 1,15 = 230$ (quần tây)." + "\n" +
             r"Tổng tiền theo giá niêm yết: $330 \cdot 150\text{ }000 + 230 \cdot 200\text{ }000 = 95\text{ }500\text{ }000$ (đồng).", "0,25"),
            (r"Phần tiền vượt $50\text{ }000\text{ }000$ đồng là $45\text{ }500\text{ }000$ đồng; được giảm $10\% \cdot 45\text{ }500\text{ }000 = 4\text{ }550\text{ }000$ đồng." + "\n" +
             r"Số tiền thực tế nhà trường phải trả: $95\text{ }500\text{ }000 - 4\text{ }550\text{ }000 = 90\text{ }950\text{ }000$ (đồng).", "0,25"),
        ]),
        ("Bài 4a\n(0,5 đ)", [
            (r"Vì $MA, MB$ là tiếp tuyến của $(O)$ nên $\widehat{OAM} = 90^\circ$ và $\widehat{OBM} = 90^\circ$.", "0,25"),
            (r"Do đó $A$ và $B$ cùng thuộc đường tròn đường kính $OM$. Vậy bốn điểm $M, A, O, B$ cùng thuộc đường tròn tâm $I$ là trung điểm $OM$, bán kính $R' = \frac{OM}{2} = 6\text{ cm}$.", "0,25"),
        ]),
        ("Bài 4b\n(1,0 đ)", [
            (r"Ta có $OA = OB = R$ và $MA = MB$ (tính chất hai tiếp tuyến cắt nhau) nên $OM$ là đường trung trực của $AB \Rightarrow OM \perp AB$ tại $H$ (trung điểm $AB$).", "0,25"),
            (r"Áp dụng định lí Pythagore cho $\triangle OAM$ vuông tại $A$: $MA = \sqrt{OM^2 - OA^2} = \sqrt{12^2 - 6^2} = 6\sqrt{3}\text{ (cm)}$.", "0,25"),
            (r"Trong $\triangle OAM$ vuông tại $A$: $\cos\widehat{AOM} = \frac{OA}{OM} = \frac{6}{12} = \frac{1}{2} \Rightarrow \widehat{AOM} = 60^\circ$.", "0,25"),
            (r"Trong $\triangle OHA$ vuông tại $H$: $OH = OA \cdot \cos 60^\circ = 3\text{ cm}$; $AH = OA \cdot \sin 60^\circ = 3\sqrt{3}\text{ cm} \Rightarrow AB = 2AH = 6\sqrt{3}\text{ cm}$.", "0,25"),
        ]),
        ("Bài 4c\n(0,5 đ)", [
            (r"Ta có $MA = MB = AB = 6\sqrt{3}\text{ cm}$. Chu vi $\triangle MAB$ là: $3 \cdot 6\sqrt{3} = 18\sqrt{3}\text{ (cm)}$.", "0,25"),
            (r"Chiều cao $MH = OM - OH = 12 - 3 = 9\text{ cm}$. Diện tích $\triangle MAB$ là: $S = \frac{1}{2} \cdot MH \cdot AB = \frac{1}{2} \cdot 9 \cdot 6\sqrt{3} = 27\sqrt{3}\text{ (cm}^2\text{)}$.", "0,25"),
        ]),
        ("Bài 5a\n(0,5 đ)", [
            (r"Xét $\triangle ABD$ vuông tại $B$: $BD = \frac{AB}{\tan 45^\circ} = \frac{45}{1} = 45\text{ (m)}$.", "0,25"),
            (r"Xét $\triangle ABC$ vuông tại $B$: $BC = \frac{AB}{\tan 30^\circ} = 45\sqrt{3} \approx 77,9\text{ (m)}$.", "0,25"),
        ]),
        ("Bài 5b\n(0,5 đ)", [
            (r"Quãng đường tàu đi trong $2$ phút: $CD = BC - BD = 45\sqrt{3} - 45 \approx 32,94\text{ m}$." + "\n" +
             r"Vận tốc trung bình của tàu: $v = \frac{CD}{2} \approx 16,5\text{ (m/phút)}$.", "0,25"),
            (r"Diện tích hình quạt tròn quét sáng: $S_q = \frac{\pi R^2 n}{360} \approx \frac{3,14 \cdot 25^2 \cdot 120}{360} \approx 654\text{ (m}^2\text{)}$.", "0,25"),
        ]),
    ]
    add_answer_key_9(doc, "ĐỀ CHÍNH THỨC", mcq_ans, 0.25, tl_rows, "7,0")

    out_path = os.path.join(OUT_DIR, "De_Thi_Chinh_Thuc_Va_Dap_An_Toan_9_HKI_2026_2027.docx")
    doc.save(out_path)
    print("Saved:", out_path)


# ==============================================================================
# 2. ĐỀ THI DỰ PHÒNG TOÁN 9 (GỌN TRONG ĐÚNG 2 TRANG A4!)
# ==============================================================================
def build_t9_du_phong():
    doc = setup_compact_doc_9("Môn: Toán 9")
    add_masthead_9_compact(doc, "ĐỀ DỰ PHÒNG")

    add_sec_hd(doc, "I. PHẦN TRẮC NGHIỆM (3,0 điểm) — Khoanh tròn chữ cái trước câu trả lời đúng nhất:")

    add_p(doc, r"Nghiệm của phương trình tích $(2x - 6)(x + 4) = 0$ là", bold_prefix="Câu 1. ", keep_with_next=True)
    add_mcq_compact(doc, [
        ("A.", r"$x = 3$ hoặc $x = 4$."),
        ("B.", r"$x = -3$ hoặc $x = -4$."),
        ("C.", r"$x = -3$ hoặc $x = 4$."),
        ("D.", r"$x = 3$ hoặc $x = -4$.")
    ], cols=4)

    add_p(doc, "Hệ phương trình nào sau đây là hệ hai phương trình bậc nhất hai ẩn?", bold_prefix="Câu 2. ", keep_with_next=True)
    add_mcq_compact(doc, [
        ("A.", r"$\begin{cases} x - 2y = 3 \\ 4x + y = -1 \end{cases}$"),
        ("B.", r"$\begin{cases} x^2 + y = 2 \\ x - y = 1 \end{cases}$"),
        ("C.", r"$\begin{cases} xy = 4 \\ x + y = 5 \end{cases}$"),
        ("D.", r"$\begin{cases} \frac{1}{x} + y = 2 \\ x - y = 0 \end{cases}$")
    ], cols=4)

    add_p(doc, r"Cặp số $(-1; 3)$ là nghiệm của hệ phương trình nào sau đây?", bold_prefix="Câu 3. ", keep_with_next=True)
    add_mcq_compact(doc, [
        ("A.", r"$\begin{cases} x + y = 4 \\ x - y = -2 \end{cases}$"),
        ("B.", r"$\begin{cases} x - y = 2 \\ 2x + y = 5 \end{cases}$"),
        ("C.", r"$\begin{cases} x + y = 2 \\ 2x + y = 1 \end{cases}$"),
        ("D.", r"$\begin{cases} x + y = -2 \\ 2x - y = 1 \end{cases}$")
    ], cols=4)

    add_p(doc, r"Cho hai số thực $m > n$. Khẳng định nào sau đây là đúng?", bold_prefix="Câu 4. ", keep_with_next=True)
    add_mcq_compact(doc, [
        ("A.", r"$-3m > -3n$."),
        ("B.", r"$3m - 1 > 3n - 1$."),
        ("C.", r"$m + 2 < n + 2$."),
        ("D.", r"$-m + 4 > -n + 4$.")
    ], cols=4)

    add_p(doc, "Bất phương trình nào sau đây là bất phương trình bậc nhất một ẩn?", bold_prefix="Câu 5. ", keep_with_next=True)
    add_mcq_compact(doc, [
        ("A.", r"$x^2 - 4 > 0$."),
        ("B.", r"$0x + 5 < 0$."),
        ("C.", r"$-5x + 10 \le 0$."),
        ("D.", r"$2x + y \ge 1$.")
    ], cols=4)

    add_p(doc, r"Căn bậc hai số học của $81$ là", bold_prefix="Câu 6. ", keep_with_next=True)
    add_mcq_compact(doc, [("A.", "$9$."), ("B.", "$-9$."), ("C.", "$9$ và $-9$."), ("D.", "$81$.")], cols=4)

    add_p(doc, r"Điều kiện xác định của căn thức $\sqrt{5 - x}$ là", bold_prefix="Câu 7. ", keep_with_next=True)
    add_mcq_compact(doc, [("A.", r"$x \ge 5$."), ("B.", r"$x > 5$."), ("C.", r"$x < 5$."), ("D.", r"$x \le 5$.")], cols=4)

    add_p(doc, r"Giá trị của biểu thức $\sqrt[3]{125} - \sqrt{(-4)^2}$ là", bold_prefix="Câu 8. ", keep_with_next=True)
    add_mcq_compact(doc, [("A.", "$9$."), ("B.", "$1$."), ("C.", "$-1$."), ("D.", "$21$.")], cols=4)

    add_mcq_with_side_fig(
        doc, "Câu 9. ",
        r"Cho tam giác $DEF$ vuông tại $D$ có độ dài các cạnh như hình vẽ bên. Giá trị của $\cos E$ bằng",
        [("A.", r"$\frac{5}{13}$."), ("B.", r"$\frac{12}{13}$."), ("C.", r"$\frac{5}{12}$."), ("D.", r"$\frac{12}{5}$.")],
        "t9_dp_c9.png", fig_w_cm=3.8, opt_cols=4
    )

    add_p(doc, r"Giá trị của biểu thức $\sin 30^\circ + \cos 60^\circ$ là", bold_prefix="Câu 10. ", keep_with_next=True)
    add_mcq_compact(doc, [("A.", r"$\frac{1}{2}$."), ("B.", r"$\sqrt{3}$."), ("C.", r"$0$."), ("D.", r"$1$.")], cols=4)

    add_p(doc, "Số trục đối xứng của một đường tròn là", bold_prefix="Câu 11. ", keep_with_next=True)
    add_mcq_compact(doc, [("A.", "$1$."), ("B.", "Vô số."), ("C.", "$2$."), ("D.", "$4$.")], cols=4)

    add_p(doc, r"Cho hai đường tròn $(O; 6\text{ cm})$ và $(O'; 2\text{ cm})$ có $OO' = 4\text{ cm}$. Vị trí tương đối của hai đường tròn đó là", bold_prefix="Câu 12. ", keep_with_next=True)
    add_mcq_compact(doc, [
        ("A.", "Tiếp xúc ngoài."),
        ("B.", "Cắt nhau."),
        ("C.", "Tiếp xúc trong."),
        ("D.", "Đựng nhau.")
    ], cols=4)

    # II. TỰ LUẬN
    add_sec_hd(doc, "II. PHẦN TỰ LUẬN (7,0 điểm)")

    add_p(doc, "(1,5 điểm) Giải các phương trình, hệ phương trình và bất phương trình sau:", bold_prefix="Bài 1. ", sb=2, sa=1, keep_with_next=True)
    add_3col_row(doc, [
        ("a) ", r"$(3x - 9)(2x + 5) = 0$"),
        ("b) ", r"$\begin{cases} 3x + 2y = 19 \\ x - 2y = 1 \end{cases}$"),
        ("c) ", r"$5x + 3 > 3(x - 1) - 2$"),
    ])

    add_p(doc, "(1,5 điểm)", bold_prefix="Bài 2. ", sb=2, sa=1, keep_with_next=True)
    add_p(doc, r"Tính giá trị của biểu thức: $B = \sqrt{32} + 2\sqrt{18} - \sqrt{50} + \sqrt[3]{-8}$.", bold_prefix="a) ", indent_cm=0.35)
    add_p(doc, r"Rút gọn biểu thức: $Q = \left(\frac{4}{\sqrt{x} - 2} + \frac{4}{\sqrt{x} + 2}\right) \cdot \frac{\sqrt{x} - 2}{\sqrt{x}}$ với $x > 0$ và $x \ne 4$.", bold_prefix="b) ", indent_cm=0.35)
    add_p(doc, r"Tìm tất cả các giá trị nguyên của $x$ để biểu thức $Q$ nhận giá trị nguyên.", bold_prefix="c) ", indent_cm=0.35)

    add_p(doc, r"(1,0 điểm) Trong hội chợ sách gây quỹ khuyến học, lớp 9B bán hai loại sách là sách tham khảo và truyện tranh. Tổng số sách cả hai loại lớp đã bán là $120$ quyển, thu được tổng cộng $3\text{ }150\text{ }000$ đồng. Biết giá bán mỗi quyển sách tham khảo là $35\text{ }000$ đồng và mỗi quyển truyện tranh là $20\text{ }000$ đồng.", bold_prefix="Bài 3. ", sb=3, sa=1, keep_with_next=True)
    add_p(doc, "Tính số quyển sách tham khảo và số quyển truyện tranh lớp 9B đã bán.", bold_prefix="a) ", indent_cm=0.35)
    add_p(doc, r"Biết giá nhập gốc mỗi quyển sách tham khảo là $25\text{ }000$ đồng, mỗi quyển truyện tranh là $14\text{ }000$ đồng và chi phí trang trí gian hàng là $220\text{ }000$ đồng. Toàn bộ số tiền lãi ròng thu được lớp dùng để mua các suất học bổng trị giá $200\text{ }000$ đồng/suất tặng bạn khó khăn. Hỏi lớp 9B mua được nhiều nhất bao nhiêu suất học bổng và còn dư bao nhiêu tiền?", bold_prefix="b) ", indent_cm=0.35)

    add_problem_with_side_fig(
        doc, "Bài 4. ",
        r"(2,0 điểm) Cho đường tròn $(O; 5\text{ cm})$, dây $AB = 8\text{ cm}$. Kẻ $OH \perp AB$ tại $H$. Tia $OH$ cắt tiếp tuyến tại $A$ của đường tròn $(O)$ ở điểm $C$ (hình vẽ).",
        [
            ("a) ", r"Chứng minh $H$ là trung điểm của $AB$ và tính độ dài đoạn thẳng $OH$."),
            ("b) ", r"Chứng minh $CB$ là tiếp tuyến của đường tròn $(O)$ và bốn điểm $O, A, C, B$ cùng thuộc một đường tròn."),
            ("c) ", r"Tính độ dài các đoạn thẳng $OC$, $AC$ và diện tích tứ giác $OACB$."),
        ],
        "t9_dp_b4.png", fig_w_cm=5.6
    )

    add_problem_with_side_fig(
        doc, "Bài 5. ",
        r"(1,0 điểm) Một chiếc thang dài $AB = 6\text{ m}$ dựa vào một bức tường thẳng đứng tạo với mặt đất nằm ngang góc $\widehat{ABC} = 60^\circ$ (đầu thang tại $A$, chân thang tại $B$, chân tường tại $C$, hình vẽ).",
        [
            ("a) ", r"Tính khoảng cách $BC$ và chiều cao $AC$ (làm tròn đến chữ số thập phân thứ hai)."),
            ("b) ", r"Để đảm bảo an toàn, cần dịch chân thang $B$ ra xa tường thêm bao nhiêu mét để thang tạo với mặt đất góc $45^\circ$ (làm tròn đến chữ số thập phân thứ hai)? Ngoài ra, bóng đèn gắn tại $A$ chiếu xuống mặt đất vùng sáng hình quạt tròn tâm $C$, bán kính $BC = 3\text{ m}$ và góc ở tâm $150^\circ$. Tính diện tích vùng sáng đó (lấy $\pi \approx 3,14$, làm tròn đến chữ số thập phân thứ hai)."),
        ],
        "t9_dp_b5.png", fig_w_cm=4.2
    )

    add_end_compact(doc)

    mcq_ans = ["D", "A", "C", "B", "C", "A", "D", "B", "A", "D", "B", "C"]
    tl_rows = [
        ("Bài 1a\n(0,5 đ)", [
            (r"$(3x - 9)(2x + 5) = 0 \Rightarrow 3x - 9 = 0$ hoặc $2x + 5 = 0$", "0,25"),
            (r"Giải được $x = 3$ hoặc $x = -\frac{5}{2}$. Vậy phương trình có hai nghiệm $x = 3$ và $x = -\frac{5}{2}$.", "0,25"),
        ]),
        ("Bài 1b\n(0,5 đ)", [
            (r"Cộng từng vế hai phương trình: $4x = 20 \Rightarrow x = 5$.", "0,25"),
            (r"Thay $x = 5$ vào $x - 2y = 1 \Rightarrow 2y = 4 \Rightarrow y = 2$. Vậy hệ có nghiệm duy nhất $(x; y) = (5; 2)$.", "0,25"),
        ]),
        ("Bài 1c\n(0,5 đ)", [
            (r"$5x + 3 > 3x - 3 - 2 \Rightarrow 5x - 3x > -5 - 3 \Rightarrow 2x > -8$", "0,25"),
            (r"$\Rightarrow x > -4$. Vậy nghiệm của bất phương trình là $x > -4$.", "0,25"),
        ]),
        ("Bài 2a\n(0,5 đ)", [
            (r"$B = 4\sqrt{2} + 2 \cdot 3\sqrt{2} - 5\sqrt{2} + (-2) = 4\sqrt{2} + 6\sqrt{2} - 5\sqrt{2} - 2$", "0,25"),
            (r"$B = 5\sqrt{2} - 2$", "0,25"),
        ]),
        ("Bài 2b\n(0,5 đ)", [
            (r"Với $x > 0, x \ne 4$: $Q = \frac{4(\sqrt{x} + 2) + 4(\sqrt{x} - 2)}{(\sqrt{x} - 2)(\sqrt{x} + 2)} \cdot \frac{\sqrt{x} - 2}{\sqrt{x}} = \frac{8\sqrt{x}}{(\sqrt{x} - 2)(\sqrt{x} + 2)} \cdot \frac{\sqrt{x} - 2}{\sqrt{x}}$", "0,25"),
            (r"$Q = \frac{8}{\sqrt{x} + 2}$", "0,25"),
        ]),
        ("Bài 2c\n(0,5 đ)", [
            (r"Với $x \in \mathbb{Z}, x > 0, x \ne 4$: để $Q = \frac{8}{\sqrt{x} + 2} \in \mathbb{Z}$ thì $(\sqrt{x} + 2)$ là ước dương lớn hơn $2$ của $8$.", "0,25"),
            (r"Suy ra $\sqrt{x} + 2 \in \{4; 8\} \Rightarrow \sqrt{x} \in \{2; 6\} \Rightarrow x \in \{4; 36\}$. Đối chiếu ĐKXĐ ($x \ne 4$) được $x = 36$.", "0,25"),
        ]),
        ("Bài 3a\n(0,5 đ)", [
            (r"Gọi số quyển sách tham khảo và truyện tranh đã bán lần lượt là $x, y$ (quyển; $x, y \in \mathbb{N}^*$)." + "\n" +
             r"Ta có hệ phương trình: $\begin{cases} x + y = 120 \\ 35\text{ }000x + 20\text{ }000y = 3\text{ }150\text{ }000 \end{cases}$", "0,25"),
            (r"Giải hệ thu được $x = 50$, $y = 70$ (thỏa mãn). Vậy lớp bán được $50$ quyển sách tham khảo và $70$ quyển truyện tranh.", "0,25"),
        ]),
        ("Bài 3b\n(0,5 đ)", [
            (r"Tiền lãi gộp: $50 \cdot (35\text{ }000 - 25\text{ }000) + 70 \cdot (20\text{ }000 - 14\text{ }000) = 920\text{ }000$ (đồng)." + "\n" +
             r"Tiền lãi ròng sau khi trừ chi phí gian hàng: $920\text{ }000 - 220\text{ }000 = 700\text{ }000$ (đồng).", "0,25"),
            (r"Ta có $700\text{ }000 = 3 \cdot 200\text{ }000 + 100\text{ }000$." + "\n" +
             r"Vậy lớp 9B mua được nhiều nhất $3$ suất học bổng và còn dư $100\text{ }000$ đồng.", "0,25"),
        ]),
        ("Bài 4a\n(0,5 đ)", [
            (r"Xét $\triangle OAB$ cân tại $O$ ($OA = OB = 5\text{ cm}$) có đường cao $OH \perp AB$ nên $OH$ đồng thời là đường trung tuyến $\Rightarrow H$ là trung điểm $AB \Rightarrow HA = 4\text{ cm}$.", "0,25"),
            (r"Áp dụng định lí Pythagore trong $\triangle OHA$ vuông tại $H$: $OH = \sqrt{OA^2 - HA^2} = \sqrt{5^2 - 4^2} = 3\text{ (cm)}$.", "0,25"),
        ]),
        ("Bài 4b\n(1,0 đ)", [
            (r"Vì $OH$ là đường trung trực của $AB$ và $C \in OH$ nên $CA = CB$ và $\widehat{AOC} = \widehat{BOC}$.", "0,25"),
            (r"Xét $\triangle OAC$ và $\triangle OBC$: $OA = OB$, $\widehat{AOC} = \widehat{BOC}$, $OC$ chung $\Rightarrow \triangle OAC = \triangle OBC$ (c.g.c).", "0,25"),
            (r"Suy ra $\widehat{OBC} = \widehat{OAC} = 90^\circ \Rightarrow CB \perp OB$ tại $B \in (O)$, nên $CB$ là tiếp tuyến của $(O)$.", "0,25"),
            (r"Vì $\widehat{OAC} = \widehat{OBC} = 90^\circ$ nên $A, B$ cùng thuộc đường tròn đường kính $OC \Rightarrow O, A, C, B$ cùng thuộc đường tròn đường kính $OC$.", "0,25"),
        ]),
        ("Bài 4c\n(0,5 đ)", [
            (r"Trong $\triangle OHA$ vuông tại $H$: $\cos\widehat{AOC} = \frac{OH}{OA} = \frac{3}{5}$, $\tan\widehat{AOC} = \frac{HA}{OH} = \frac{4}{3}$." + "\n" +
             r"Trong $\triangle OAC$ vuông tại $A$: $OC = \frac{OA}{\cos\widehat{AOC}} = \frac{25}{3}\text{ cm}$; $AC = OA \cdot \tan\widehat{AOC} = \frac{20}{3}\text{ cm}$.", "0,25"),
            (r"Diện tích tứ giác $OACB$: $S_{OACB} = 2 S_{\triangle OAC} = OA \cdot AC = 5 \cdot \frac{20}{3} = \frac{100}{3}\text{ (cm}^2\text{)}$.", "0,25"),
        ]),
        ("Bài 5a\n(0,5 đ)", [
            (r"Xét $\triangle ABC$ vuông tại $C$: $BC = AB \cdot \cos 60^\circ = 6 \cdot \frac{1}{2} = 3\text{ (m)}$.", "0,25"),
            (r"$AC = AB \cdot \sin 60^\circ = 6 \cdot \frac{\sqrt{3}}{2} = 3\sqrt{3} \approx 5,20\text{ (m)}$.", "0,25"),
        ]),
        ("Bài 5b\n(0,5 đ)", [
            (r"Khi thang tạo với mặt đất góc $45^\circ$, khoảng cách mới từ chân thang đến tường: $BC' = 6 \cdot \cos 45^\circ = 3\sqrt{2} \approx 4,24\text{ m}$." + "\n" +
             r"Cần dịch chân thang ra xa thêm: $BC' - BC = 3\sqrt{2} - 3 \approx 1,24\text{ (m)}$.", "0,25"),
            (r"Diện tích vùng sáng hình quạt tròn: $S_q = \frac{\pi R^2 n}{360} \approx \frac{3,14 \cdot 3^2 \cdot 150}{360} \approx 11,78\text{ (m}^2\text{)}$.", "0,25"),
        ]),
    ]
    add_answer_key_9(doc, "ĐỀ DỰ PHÒNG", mcq_ans, 0.25, tl_rows, "7,0")

    out_path = os.path.join(OUT_DIR, "De_Thi_Du_Phong_Va_Dap_An_Toan_9_HKI_2026_2027.docx")
    doc.save(out_path)
    print("Saved:", out_path)


if __name__ == '__main__':
    build_t9_chinh_thuc()
    build_t9_du_phong()
