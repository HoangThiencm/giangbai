# -*- coding: utf-8 -*-
import os, sys, re
import docx
from docx.shared import Cm, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

sys.path.insert(0, os.path.abspath(r'TROLYTHIEN\engine'))
from de_cuong_docx_helper import latex_to_omml

CT_FIG = os.path.abspath(r'TROLYTHIEN\TEMP\14.12\ct_figs')
HN_FIG = os.path.abspath(r'TROLYTHIEN\TEMP\14.12\hn_figs')
OUT_DIR = os.path.abspath(r'TROLYTHIEN\4_DUYET_DE\Ket_qua\14.12\DE HOÀ NHẬP')
os.makedirs(OUT_DIR, exist_ok=True)

def cfig(name): return os.path.join(CT_FIG, name)
def hfig(name): return os.path.join(HN_FIG, name)

def set_borders_none(tbl):
    tbl._tbl.tblPr.append(parse_xml(f'''
    <w:tblBorders {nsdecls("w")}>
      <w:top w:val="none"/><w:left w:val="none"/><w:bottom w:val="none"/>
      <w:right w:val="none"/><w:insideH w:val="none"/><w:insideV w:val="none"/>
    </w:tblBorders>'''))

def set_borders_grid(tbl, color="000000", sz="4"):
    tbl._tbl.tblPr.append(parse_xml(f'''
    <w:tblBorders {nsdecls("w")}>
      <w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>
      <w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>
      <w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>
      <w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>
      <w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>
      <w:insideV w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>
    </w:tblBorders>'''))

def set_cell_margins(cell, top=28, bottom=28, left=55, right=55):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val)); node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def set_cell_bg(cell, hex_col):
    cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_col}"/>'))

def add_rich(p, text, size=13, bold=False, italic=False):
    tokens = re.split(r'(\$[^$]+\$|\*\*[^*]+\*\*|\*[^*]+\*)', text)
    for tok in tokens:
        if not tok: continue
        if tok.startswith('$') and tok.endswith('$') and len(tok) >= 2:
            omml = latex_to_omml(tok[1:-1])
            if omml is not None:
                sz2 = str(int(size * 2))
                for mr in omml.findall('.//{http://schemas.openxmlformats.org/officeDocument/2006/math}r'):
                    wrpr = mr.find('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}rPr')
                    if wrpr is None:
                        wrpr = OxmlElement('w:rPr')
                        mr.insert(0, wrpr)
                    for tag_n in ('w:sz', 'w:szCs'):
                        el = wrpr.find(qn(tag_n))
                        if el is None:
                            el = OxmlElement(tag_n); wrpr.append(el)
                        el.set(qn('w:val'), sz2)
                p._element.append(omml)
            else:
                r = p.add_run(tok[1:-1]); r.font.name="Times New Roman"; r.font.size=Pt(size)
        elif tok.startswith('**') and tok.endswith('**') and len(tok) >= 4:
            add_rich(p, tok[2:-2], size=size, bold=True, italic=italic)
        elif tok.startswith('*') and tok.endswith('*') and len(tok) >= 2:
            add_rich(p, tok[1:-1], size=size, bold=bold, italic=True)
        else:
            r = p.add_run(tok)
            r.font.name = "Times New Roman"; r.font.size = Pt(size)
            r.font.bold = bold; r.font.italic = italic

def add_p(container, text="", size=13, bold=False, italic=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY, sb=0, sa=0.5, ls=1.00):
    p = container.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(sb); pf.space_after = Pt(sa); pf.line_spacing = ls
    if text and re.match(r'^(\*\*)?[a-d]\)(\*\*)?\s+', text):
        pf.first_line_indent = Cm(1.0)
    if text:
        add_rich(p, text, size=size, bold=bold, italic=italic)
    return p

def add_dots(doc, n=2):
    for _ in range(n):
        add_p(doc, "..................................................................................................................................................", size=10.5, sa=1.5, ls=1.05)

def new_exam_doc(grade):
    doc = docx.Document()
    sec = doc.sections[0]
    sec.page_width = Cm(21.0); sec.page_height = Cm(29.7)
    sec.top_margin = Cm(1.00); sec.bottom_margin = Cm(1.00)
    sec.left_margin = Cm(2.00); sec.right_margin = Cm(1.50)

    htbl = doc.add_table(rows=1, cols=2)
    htbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_borders_none(htbl)
    c0, c1 = htbl.rows[0].cells
    c0.width = Cm(7.5); c1.width = Cm(10.0)
    set_cell_margins(c0, 10, 10, 20, 20); set_cell_margins(c1, 10, 10, 20, 20)

    p0 = c0.paragraphs[0]; p0.alignment = WD_ALIGN_PARAGRAPH.CENTER; p0.paragraph_format.space_after = Pt(1)
    add_rich(p0, "UBND XÃ XUÂN ĐÔNG", size=13)
    p0b = c0.add_paragraph(); p0b.alignment = WD_ALIGN_PARAGRAPH.CENTER; p0b.paragraph_format.space_after = Pt(4)
    add_rich(p0b, "**TRƯỜNG THCS TRẦN PHÚ**", size=13)

    bt = c0.add_table(rows=1, cols=1)
    bt.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_borders_grid(bt, "000000", "6")
    bc = bt.rows[0].cells[0]; bc.width = Cm(5.4)
    set_cell_margins(bc, 35, 35, 50, 50)
    bp = bc.paragraphs[0]; bp.alignment = WD_ALIGN_PARAGRAPH.CENTER; bp.paragraph_format.space_after = Pt(0)
    add_rich(bp, "**ĐỀ DÀNH CHO HSHN**", size=13)

    p1 = c1.paragraphs[0]; p1.alignment = WD_ALIGN_PARAGRAPH.CENTER; p1.paragraph_format.space_after = Pt(1)
    add_rich(p1, "**ĐỀ KIỂM TRA CUỐI HỌC KỲ 1**", size=13)
    p1b = c1.add_paragraph(); p1b.alignment = WD_ALIGN_PARAGRAPH.CENTER; p1b.paragraph_format.space_after = Pt(1)
    add_rich(p1b, "**NĂM HỌC: 2026 - 2027**", size=13)
    p1c = c1.add_paragraph(); p1c.alignment = WD_ALIGN_PARAGRAPH.CENTER; p1c.paragraph_format.space_after = Pt(1)
    add_rich(p1c, f"**MÔN: TOÁN {grade}**", size=13)
    p1d = c1.add_paragraph(); p1d.alignment = WD_ALIGN_PARAGRAPH.CENTER; p1d.paragraph_format.space_after = Pt(0)
    add_rich(p1d, "*Thời gian: 90 phút (Không kể thời gian phát đề)*", size=12)
    return doc

def add_opts_row(doc, opts, cols=4, size=13):
    rows = (len(opts) + cols - 1) // cols
    t = doc.add_table(rows=rows, cols=cols)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_borders_none(t)
    w = Cm(17.50 / cols)
    idx = 0
    for r in range(rows):
        for c in range(cols):
            if idx >= len(opts): break
            cell = t.rows[r].cells[c]; cell.width = w
            set_cell_margins(cell, 2, 2, 18, 10)
            p = cell.paragraphs[0]; p.paragraph_format.space_after = Pt(1); p.paragraph_format.line_spacing = 1.00
            if c == 0 and re.match(r'^(\*\*)?[a-d]\)(\*\*)?\s+', opts[idx]):
                p.paragraph_format.first_line_indent = Cm(1.0)
            add_rich(p, re.sub(r'^([A-D]\.)(\s+)', r'**\1**\2', opts[idx]), size=size)
            idx += 1

def add_center_pic(doc, img_path, width_cm):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(1); p.paragraph_format.space_after = Pt(1)
    p.add_run().add_picture(img_path, width=Cm(width_cm))

def add_text_with_right_pic(doc, lines, img_path, pic_w_cm=4.4, size=13):
    t = doc.add_table(rows=1, cols=2)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_borders_none(t)
    c0, c1 = t.rows[0].cells
    c0.width = Cm(17.50 - pic_w_cm - 0.25); c1.width = Cm(pic_w_cm + 0.3)
    set_cell_margins(c0, 8, 8, 0, 50); set_cell_margins(c1, 8, 8, 20, 0)
    c1.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    for i, ln in enumerate(lines):
        p = c0.paragraphs[0] if i == 0 else c0.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_after = Pt(0.5); p.paragraph_format.line_spacing = 1.00
        if re.match(r'^(\*\*)?[a-d]\)(\*\*)?\s+', ln):
            p.paragraph_format.first_line_indent = Cm(1.0)
        add_rich(p, ln, size=size)
    pc = c1.paragraphs[0]; pc.alignment = WD_ALIGN_PARAGRAPH.CENTER; pc.paragraph_format.space_after = Pt(0)
    pc.add_run().add_picture(img_path, width=Cm(pic_w_cm))

def add_hdc_section(doc, grade, tn_pts, tl_pts, mcqs, tl_rows, gv_names):
    doc.add_page_break()
    add_p(doc, f"**HƯỚNG DẪN CHẤM ĐỀ KIỂM TRA CUỐI HỌC KỲ 1 — MÔN TOÁN {grade}**", size=12, align=WD_ALIGN_PARAGRAPH.CENTER, sa=2)
    add_p(doc, "*Năm học: 2026 - 2027 — Đề dành cho Học sinh Hòa nhập*", size=11, align=WD_ALIGN_PARAGRAPH.CENTER, sa=5)

    n = len(mcqs)
    per_q = "0,5 điểm"
    add_p(doc, f"**I. PHẦN TRẮC NGHIỆM ({tn_pts} điểm — Mỗi câu đúng được {per_q})**", size=10.8, sa=2)
    mt = doc.add_table(rows=2, cols=1 + n)
    mt.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_borders_grid(mt, "000000", "4")
    mt.rows[0].cells[0].paragraphs[0].add_run("Câu").bold = True
    mt.rows[1].cells[0].paragraphs[0].add_run("Đáp án").bold = True
    cw = (18.5 - 2.2) / n
    for i in range(1 + n):
        for r in (0, 1):
            cell = mt.rows[r].cells[i]
            cell.width = Cm(2.2 if i == 0 else cw)
            set_cell_margins(cell, 22, 22, 18, 18)
            if r == 0: set_cell_bg(cell, "EBF5FB")
            p = cell.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(0)
            if i > 0:
                add_rich(p, f"**{i}**" if r == 0 else f"**{mcqs[i-1]}**", size=10.5)
            else:
                for run in p.runs: run.font.name = "Times New Roman"; run.font.size = Pt(10.5)

    add_p(doc, f"**II. PHẦN TỰ LUẬN ({tl_pts} điểm)**", size=10.8, sb=5, sa=2)
    ht = doc.add_table(rows=1 + len(tl_rows), cols=3)
    ht.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_borders_grid(ht, "000000", "4")
    hdrs = [("Bài / Ý", 2.4), ("Nội dung đáp án chi tiết", 14.3), ("Điểm", 1.8)]
    for ci, (h, w) in enumerate(hdrs):
        c = ht.rows[0].cells[ci]; c.width = Cm(w); set_cell_bg(c, "EBF5FB"); set_cell_margins(c, 25, 25, 45, 45)
        p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(0)
        add_rich(p, f"**{h}**", size=10.5)
    for ri, (lbl, lines, pts) in enumerate(tl_rows, start=1):
        c0, c1, c2 = ht.rows[ri].cells
        c0.width = Cm(2.2); c1.width = Cm(13.5); c2.width = Cm(1.8)
        for c in (c0, c1, c2):
            set_cell_margins(c, 22, 22, 45, 45); c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p0 = c0.paragraphs[0]; p0.alignment = WD_ALIGN_PARAGRAPH.CENTER; p0.paragraph_format.space_after = Pt(0)
        add_rich(p0, f"**{lbl}**", size=10.5)
        for idx, ln in enumerate(lines):
            p1 = c1.paragraphs[0] if idx == 0 else c1.add_paragraph()
            p1.alignment = WD_ALIGN_PARAGRAPH.LEFT; p1.paragraph_format.space_after = Pt(1.8); p1.paragraph_format.line_spacing = 1.05
            add_rich(p1, ln, size=10.5)
        p2 = c2.paragraphs[0]; p2.alignment = WD_ALIGN_PARAGRAPH.CENTER; p2.paragraph_format.space_after = Pt(0)
        add_rich(p2, pts, size=10.5)

    add_p(doc, "*Lưu ý chung: Học sinh trình bày theo cách khác nhưng lập luận chặt chẽ, kết quả chính xác vẫn đạt điểm tối đa tương ứng từng phần.*", size=10.2, sb=4, sa=6)
    st = doc.add_table(rows=1, cols=3); st.alignment = WD_TABLE_ALIGNMENT.CENTER; set_borders_none(st)
    for ci, txt in enumerate(["**DUYỆT CỦA BGH**", "**TỔ TRƯỞNG CHUYÊN MÔN**\n\n\n**Hoàng Tấn Thiên**", f"**GIÁO VIÊN RA ĐỀ**\n\n\n**{gv_names}**"]):
        c = st.rows[0].cells[ci]; c.width = Cm(5.83)
        p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(0)
        add_rich(p, txt, size=10.5)

# ==============================================================================
# 1. TOAN 6 HSHN (6,0đ TN + 4,0đ TL)
# ==============================================================================
def build_t6(with_ans=False):
    doc = new_exam_doc(6)
    add_p(doc, "**I. PHẦN TRẮC NGHIỆM (6,0 điểm)** *Khoanh tròn chữ cái đứng trước câu trả lời đúng nhất:*", size=13, sb=1.5, sa=0.8)

    add_p(doc, "**Câu 1.** Số phần tử của tập hợp $B = \\{3;\\; 6;\\; 9;\\; 12;\\; 15;\\; 18;\\; 21\\}$ là:", sa=1)
    add_opts_row(doc, ["A. $6$.", "B. $7$.", "C. $8$.", "D. $5$."])
    add_p(doc, "**Câu 2.** Tập hợp các ước nguyên của $19$ là:", sa=1)
    add_opts_row(doc, ["A. $\\{1;\\; 19\\}$.", "B. $\\{-1;\\; -19\\}$.", "C. $\\{-19;\\; -1;\\; 1;\\; 19\\}$.", "D. $\\{0;\\; 19;\\; 38;\\; \\dots\\}$."])
    add_p(doc, "**Câu 3.** Trong các số sau, số chia hết cho $9$ là:", sa=1)
    add_opts_row(doc, ["A. $325$.", "B. $418$.", "C. $1204$.", "D. $738$."])
    add_p(doc, "**Câu 4.** Số đối của $-27$ là:", sa=1)
    add_opts_row(doc, ["A. $27$.", "B. $-27$.", "C. $72$.", "D. $-72$."])
    add_p(doc, "**Câu 5.** Số liền trước của số nguyên $-24$ là:", sa=1)
    add_opts_row(doc, ["A. $-23$.", "B. $-25$.", "C. $23$.", "D. $25$."])
    add_p(doc, "**Câu 6.** Kết quả sắp xếp các số nguyên $-11;\\; 5;\\; 0;\\; -4$ theo thứ tự tăng dần là:", sa=1)
    add_opts_row(doc, ["A. $-4;\\; -11;\\; 0;\\; 5$.", "B. $5;\\; 0;\\; -4;\\; -11$.", "C. $-11;\\; -4;\\; 0;\\; 5$.", "D. $0;\\; -4;\\; -11;\\; 5$."], cols=2)
    add_p(doc, "**Câu 7.** Quan sát bốn hình vẽ sau, hình có tâm đối xứng là:", sa=1)
    add_center_pic(doc, cfig('t6_image1.png'), 14.8)
    add_opts_row(doc, ["A. H1.", "B. H2.", "C. H3.", "D. H4."])
    add_p(doc, "**Câu 8.** Trong các hình vẽ dưới đây, hình có dạng lục giác đều là:", sa=1)
    add_center_pic(doc, cfig('t6_image2.png'), 14.8)
    add_opts_row(doc, ["A. Hình 1.", "B. Hình 2.", "C. Hình 3.", "D. Hình 4."])
    add_p(doc, "**Câu 9.** Trong các chữ cái in hoa sau (viết theo nét chuẩn đối xứng), chữ cái **không** có trục đối xứng là:", sa=1)
    add_opts_row(doc, ["A. Chữ A.", "B. Chữ Z.", "C. Chữ M.", "D. Chữ T."])
    add_p(doc, "**Câu 10.** Phân tích số $180$ ra thừa số nguyên tố ta được kết quả là:", sa=1)
    add_opts_row(doc, ["A. $2^2 \\cdot 3^2 \\cdot 5$.", "B. $2^3 \\cdot 3 \\cdot 5$.", "C. $2 \\cdot 3^2 \\cdot 10$.", "D. $4 \\cdot 9 \\cdot 5$."])
    add_p(doc, "**Câu 11.** Một sân cầu lông hình chữ nhật có chiều dài $14\\text{ m}$ và chiều rộng $6\\text{ m}$. Chu vi sân cầu lông là:", sa=1)
    add_opts_row(doc, ["A. $84\\text{ m}^2$.", "B. $84\\text{ m}$.", "C. $40\\text{ m}^2$.", "D. $40\\text{ m}$."])
    add_p(doc, "**Câu 12.** Nhiệt độ tại một đỉnh núi lúc $18$ giờ là $2^\\circ\\text{C}$. Đến $23$ giờ giảm xuống $7^\\circ\\text{C}$. Nhiệt độ lúc $23$ giờ là:", sa=1)
    add_opts_row(doc, ["A. $9^\\circ\\text{C}$.", "B. $5^\\circ\\text{C}$.", "C. $-5^\\circ\\text{C}$.", "D. $-9^\\circ\\text{C}$."])

    add_p(doc, "**II. PHẦN TỰ LUẬN (4,0 điểm)**", sb=1.5, sa=0.8)
    add_p(doc, "**Bài 1. (1,5 điểm)**", sa=1)
    add_p(doc, "a) Viết tập hợp $A = \\{x \\in \\mathbb{N} \\mid 6 < x \\le 12\\}$ bằng cách liệt kê các phần tử.", sa=1)
    add_p(doc, "b) Sắp xếp các số nguyên sau theo thứ tự tăng dần: $-17;\\; 24;\\; 0;\\; -29;\\; -5;\\; 8$.", sa=1)
    add_p(doc, "c) Tìm số đối của các số nguyên sau: $35$ và $-58$.", sa=1)
    add_dots(doc, 1)

    add_p(doc, "**Bài 2. (1,5 điểm)**", sa=1)
    add_p(doc, "a) Tính hợp lí: $(-37) \\cdot 46 + 37 \\cdot (-54) + 200$.", sa=1)
    add_dots(doc, 1)
    add_p(doc, "b) Quan sát các hình vẽ sau, hãy cho biết hình nào có trục đối xứng, hình nào có tâm đối xứng?", sa=1)
    add_center_pic(doc, cfig('t6_image3.png'), 13.5)
    add_dots(doc, 1)
    add_p(doc, "c) Viết tập hợp $E$ gồm các số nguyên $x$ thỏa mãn $-4 < x \\le 2$ bằng cách liệt kê các phần tử, rồi chỉ ra số nguyên nhỏ nhất và số nguyên lớn nhất của tập hợp $E$.", sa=1)
    add_dots(doc, 1)

    add_text_with_right_pic(doc, [
        "**Bài 3. (1,0 điểm)** Một mảnh đất hình chữ nhật $ABCD$ có chiều dài $AB = 20\\text{ m}$ và chiều rộng $BC = 12\\text{ m}$. Ở giữa mảnh đất có một bồn hoa hình thoi $MNPQ$ với hai đường chéo $MP = 10\\text{ m}$ và $NQ = 6\\text{ m}$ (như hình vẽ). Phần đất còn lại được lát gạch làm sân chơi.",
        "a) Tính chu vi và diện tích của mảnh đất hình chữ nhật $ABCD$.",
        "b) Tính diện tích bồn hoa hình thoi $MNPQ$ và diện tích phần đất lát gạch làm sân chơi."
    ], cfig('t6_image4.png'), pic_w_cm=6.4, size=13)
    add_dots(doc, 1)

    add_p(doc, "**--Hết--**", size=13, align=WD_ALIGN_PARAGRAPH.CENTER, sb=1.5, sa=0)

    if with_ans:
        add_hdc_section(doc, 6, "6,0", "4,0", ['B','C','D','A','B','C','D','A','B','A','D','C'], [
            ("Bài 1a (0,5đ)", ["$A = \\{7;\\; 8;\\; 9;\\; 10;\\; 11;\\; 12\\}$."], "0,50"),
            ("Bài 1b (0,5đ)", ["Sắp xếp theo thứ tự tăng dần: $-29;\\; -17;\\; -5;\\; 0;\\; 8;\\; 24$."], "0,50"),
            ("Bài 1c (0,5đ)", ["Số đối của $35$ là $-35$ (0,25đ); số đối của $-58$ là $58$ (0,25đ)."], "0,50"),
            ("Bài 2a (0,5đ)", ["$(-37)\\cdot 46 + 37\\cdot(-54) + 200 = 37\\cdot[(-46) + (-54)] + 200 = -3700 + 200 = -3500$."], "0,50"),
            ("Bài 2b (0,5đ)", ["Trục đối xứng: Hình 1, Hình 3, Hình 4. Tâm đối xứng: Hình 2, Hình 4. *(Đúng 2–3 hình: 0,25đ)*."], "0,50"),
            ("Bài 2c (0,5đ)", ["$E = \\{-3;\\; -2;\\; -1;\\; 0;\\; 1;\\; 2\\}$ (0,25đ). Số nhỏ nhất: $-3$; số lớn nhất: $2$ (0,25đ)."], "0,50"),
            ("Bài 3a (0,5đ)", ["Chu vi HCN $ABCD$: $2\\cdot(20 + 12) = 64\\;(\\text{m})$ (0,25đ). Diện tích: $20\\cdot 12 = 240\\;(\\text{m}^2)$ (0,25đ)."], "0,50"),
            ("Bài 3b (0,5đ)", ["Diện tích bồn hoa: $\\frac{1}{2}\\cdot 10\\cdot 6 = 30\\;(\\text{m}^2)$ (0,25đ). Diện tích sân chơi: $240 - 30 = 210\\;(\\text{m}^2)$ (0,25đ)."], "0,50"),
        ], "Nguyễn Thị Thảo")

    fname = "KIEM TRA CUOI KY 1 - TOAN 6 - DANH CHO HSHN - CO DAP AN.docx" if with_ans else "KIEM TRA CUOI KY 1 - TOAN 6 - DANH CHO HSHN.docx"
    out = os.path.join(OUT_DIR, fname)
    doc.save(out); print("Saved:", out)

# ==============================================================================
# 2. TOAN 7 HSHN (6,0đ TN + 4,0đ TL — RENUMBERED Bài 1 -> Bài 2 -> Bài 3)
# ==============================================================================
def build_t7(with_ans=False):
    doc = new_exam_doc(7)
    add_p(doc, "**I. PHẦN TRẮC NGHIỆM (6,0 điểm)** *Chọn chữ cái đứng trước câu trả lời đúng rồi ghi vào giấy làm bài:*", size=13, sb=1.5, sa=0.8)

    add_p(doc, "**Câu 1.** Trong các số sau, số nào **không** là số hữu tỉ?", sa=1)
    add_opts_row(doc, ["A. $\\sqrt{7}$.", "B. $\\frac{3}{4}$.", "C. $12{,}5$.", "D. $-1$."])
    add_p(doc, "**Câu 2.** Số đối của số $-6{,}5$ là:", sa=1)
    add_opts_row(doc, ["A. $-6{,}5$.", "B. $6{,}5$.", "C. $\\frac{-1}{6{,}5}$.", "D. $\\frac{1}{6{,}5}$."])
    add_p(doc, "**Câu 3.** Căn bậc hai số học của $9$ là:", sa=1)
    add_opts_row(doc, ["A. $3$.", "B. $-3$.", "C. $81$.", "D. $-81$."])
    add_p(doc, "**Câu 4.** Trong các số sau, số nào là số thập phân hữu hạn?", sa=1)
    add_opts_row(doc, ["A. $\\sqrt{45}$.", "B. $0,(01)$.", "C. $16{,}2325\\dots$", "D. $4{,}5$."])
    add_p(doc, "**Câu 5.** Tập hợp các số thực được kí hiệu là:", sa=1)
    add_opts_row(doc, ["A. $\\mathbb{Z}$.", "B. $\\mathbb{I}$.", "C. $\\mathbb{R}$.", "D. $\\mathbb{Q}$."])
    add_p(doc, "**Câu 6.** Khẳng định nào sau đây là **sai**?", sa=1)
    add_opts_row(doc, ["A. $\\sqrt{2} < \\sqrt{3}$.", "B. $\\sqrt{2} < -3$.", "C. $\\sqrt{2} > 0$.", "D. $-\\sqrt{2} < 0$."])
    add_p(doc, "**Câu 7.** Quan sát hình vẽ sau. Góc $O_1$ và góc $O_2$ là hai góc:", sa=1)
    add_center_pic(doc, cfig('t7_c7.png'), 6.8)
    add_opts_row(doc, ["A. kề nhau.", "B. đối đỉnh.", "C. kề bù.", "D. so le trong."])
    add_p(doc, "**Câu 8.** Cho điểm $A$ nằm ngoài đường thẳng $d$. Có bao nhiêu đường thẳng đi qua điểm $A$ và song song với đường thẳng $d$?", sa=1)
    add_opts_row(doc, ["A. vô số.", "B. $3$.", "C. $2$.", "D. $1$."])
    add_p(doc, "**Câu 9.** Cho hai tam giác $\\Delta ABC$ và $\\Delta MNP$ có $AB = MN$, $AC = MP$, $BC = NP$. Nhận xét nào sau đây đúng?", sa=1)
    add_opts_row(doc, ["A. $\\Delta ABC = \\Delta MNP$.", "B. $\\Delta ABC = \\Delta MPN$.", "C. $\\Delta ABC = \\Delta PNM$.", "D. $\\Delta ACB = \\Delta MNP$."])
    add_p(doc, "**Câu 10.** Đường thẳng $d$ là đường trung trực của đoạn thẳng $AB$ khi:", sa=1)
    add_opts_row(doc, [
        "A. đường thẳng $d$ cắt đoạn thẳng $AB$.",
        "B. đường thẳng $d$ vuông góc với $AB$ tại trung điểm của $AB$.",
        "C. đường thẳng $d$ vuông góc với đoạn thẳng $AB$.",
        "D. đường thẳng $d$ đi qua trung điểm của đoạn thẳng $AB$."
    ], cols=2, size=13)
    add_p(doc, "**Câu 11.** Bảng số liệu sau cho biết tỉ lệ các loại sách ở một thư viện trường học. Hỏi loại sách nào có nhiều nhất?", sa=1)
    t11 = doc.add_table(rows=2, cols=5); t11.alignment = WD_TABLE_ALIGNMENT.CENTER; set_borders_grid(t11, "000000", "4")
    r11 = [["**Loại sách**", "Sách giáo khoa", "Sách tham khảo", "Sách khác", "Sách truyện"],
           ["**Tỉ lệ**", "$40\\%$", "$25\\%$", "$15\\%$", "$20\\%$"]]
    for ri in (0, 1):
        for ci in range(5):
            c = t11.rows[ri].cells[ci]; c.width = Cm(3.7); set_cell_margins(c, 14, 14, 22, 22)
            p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(0)
            add_rich(p, r11[ri][ci], size=13)
    add_opts_row(doc, ["A. Sách tham khảo.", "B. Sách giáo khoa.", "C. Sách truyện.", "D. Sách khác."])

    add_text_with_right_pic(doc, [
        "**Câu 12.** Biểu đồ bên thể hiện tỉ lệ loại kem bán được trong một ngày của một cửa hàng. Hãy cho biết tỉ lệ kem ốc quế bán được chiếm bao nhiêu phần trăm?",
        "**A.** $11\\%$.        **B.** $50\\%$.        **C.** $25\\%$.        **D.** $8\\%$."
    ], cfig('t7_c12.png'), pic_w_cm=7.5, size=13)

    add_p(doc, "**II. PHẦN TỰ LUẬN (4,0 điểm)**", sb=1.5, sa=0.8)
    add_p(doc, "**Bài 1. (1,0 điểm)** Thực hiện phép tính: $\\frac{-3}{11} \\cdot \\frac{4}{9} + \\frac{-3}{11} \\cdot \\frac{5}{9}$.", sa=1)
    add_dots(doc, 1)

    add_p(doc, "**Bài 2. (1,5 điểm)** Kết quả tìm hiểu về khả năng tự nấu ăn của các bạn lớp 7A được cho bởi bảng sau:", sa=1)
    t2 = doc.add_table(rows=2, cols=5); t2.alignment = WD_TABLE_ALIGNMENT.CENTER; set_borders_grid(t2, "000000", "4")
    r2 = [["**Khả năng tự nấu ăn**", "Không đạt", "Đạt", "Khá", "Tốt"],
          ["**Số bạn nữ tự đánh giá**", "$1$", "$7$", "$4$", "$3$"]]
    for ri in (0, 1):
        for ci in range(5):
            c = t2.rows[ri].cells[ci]; c.width = Cm(5.7 if ci == 0 else 3.2); set_cell_margins(c, 14, 14, 22, 22)
            p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(0)
            add_rich(p, r2[ri][ci], size=13)
    add_p(doc, "a) Trong hai dãy dữ liệu trên, dãy nào là dãy số liệu?", sb=1, sa=1)
    add_dots(doc, 1)
    add_p(doc, "b) Dữ liệu trên có đại diện cho khả năng tự nấu ăn của các bạn lớp 7A được không? Tại sao?", sa=1)
    add_dots(doc, 1)

    add_text_with_right_pic(doc, [
        "**Bài 3. (1,5 điểm)**",
        "a) Điền vào chỗ (...) để hoàn thành định lí sau: “Hai góc đối đỉnh thì...................................”",
        "b) Cho hình vẽ bên, biết $\\widehat{yOz} = 100^\\circ$. Khi đó, số đo của $\\widehat{xOy}$ là bao nhiêu? Vì sao?"
    ], cfig('t7_b4b.png'), pic_w_cm=6.8, size=13)
    add_dots(doc, 1)

    add_p(doc, "**--Hết--**", size=13, align=WD_ALIGN_PARAGRAPH.CENTER, sb=1.5, sa=0)

    if with_ans:
        add_hdc_section(doc, 7, "6,0", "4,0", ['A','B','A','D','C','B','B','D','A','B','B','C'], [
            ("Bài 1 (1,0đ)", ["$\\frac{-3}{11}\\cdot\\frac{4}{9} + \\frac{-3}{11}\\cdot\\frac{5}{9} = \\frac{-3}{11}\\cdot\\left(\\frac{4}{9} + \\frac{5}{9}\\right) = \\frac{-3}{11}\\cdot 1 = \\frac{-3}{11}$."], "1,00"),
            ("Bài 2a (0,5đ)", ["Dãy số liệu là: Số bạn nữ tự đánh giá nấu ăn: $1;\\; 7;\\; 4;\\; 3$."], "0,50"),
            ("Bài 2b (1,0đ)", ["Dữ liệu trên **không đại diện** cho cả lớp 7A (0,5đ) vì chỉ khảo sát các bạn nữ, thiếu dữ liệu các bạn nam (0,5đ)."], "1,00"),
            ("Bài 3a (0,5đ)", ["Điền vào chỗ trống: **bằng nhau**."], "0,50"),
            ("Bài 3b (1,0đ)", ["Vì $\\widehat{xOy}$ và $\\widehat{yOz}$ kề bù nên $\\widehat{xOy} + \\widehat{yOz} = 180^\\circ$ (0,5đ).", "Suy ra $\\widehat{xOy} = 180^\\circ - 100^\\circ = 80^\\circ$ (0,5đ)."], "1,00"),
        ], "Lê Thị Bình – Hoàng Xuân Ánh")

    fname = "KIEM TRA CUOI KY 1 - TOAN 7 - DANH CHO HSHN - CO DAP AN.docx" if with_ans else "KIEM TRA CUOI KY 1 - TOAN 7 - DANH CHO HSHN.docx"
    out = os.path.join(OUT_DIR, fname)
    doc.save(out); print("Saved:", out)

# ==============================================================================
# 3. TOAN 9 HSHN (3,0đ TN + 7,0đ TL — FITS CLEANLY ON 1 SINGLE PAGE A4!)
# ==============================================================================
def build_t9(with_ans=False):
    doc = new_exam_doc(9)
    add_p(doc, "**I. PHẦN TRẮC NGHIỆM (3,0 điểm)** *Khoanh tròn chữ cái đứng trước câu trả lời đúng nhất:*", size=13, sb=4, sa=0.8)

    add_p(doc, "**Câu 1.** Nghiệm của phương trình $(x - 2)(x + 3) = 0$ là:", size=13, sa=1)
    add_opts_row(doc, ["A. $x = 2$ hoặc $x = -3$.", "B. $x = -2$ hoặc $x = 3$.", "C. $x = 2$ hoặc $x = 3$.", "D. $x = -2$ hoặc $x = -3$."], cols=2, size=13)

    add_p(doc, "**Câu 2.** Phương trình nào sau đây là phương trình bậc nhất hai ẩn?", size=13, sa=1)
    add_opts_row(doc, ["A. $x^2 + y = 3$.", "B. $x + 2y = 5$.", "C. $xy = 6$.", "D. $0x + 0y = 2$."], size=13)

    add_p(doc, "**Câu 3.** Nếu $a < b$ thì khẳng định nào sau đây là đúng?", size=13, sa=1)
    add_opts_row(doc, ["A. $a + 3 > b + 3$.", "B. $a - 2 > b - 2$.", "C. $a + 3 < b + 3$.", "D. $2a > 2b$."], size=13)

    add_p(doc, "**Câu 4.** Căn bậc hai số học của $25$ là:", size=13, sa=1)
    add_opts_row(doc, ["A. $-5$.", "B. $25$.", "C. $10$.", "D. $5$."], size=13)

    add_text_with_right_pic(doc, [
        "**Câu 5.** Cho tam giác $ABC$ vuông tại $A$ có độ dài các cạnh như hình vẽ bên. Giá trị của $\\sin B$ bằng:",
        "**A.** $\\frac{3}{5}$.        **B.** $\\frac{4}{5}$.        **C.** $\\frac{3}{4}$.        **D.** $\\frac{4}{3}$."
    ], hfig('t9hn_image1.png'), pic_w_cm=5.4, size=13)

    add_p(doc, "**Câu 6.** Hai đường tròn $(O; 5\\text{ cm})$ và $(O'; 3\\text{ cm})$ có $OO' = 8\\text{ cm}$. Vị trí tương đối của hai đường tròn đó là:", size=13, sa=1)
    add_opts_row(doc, ["A. Tiếp xúc ngoài.", "B. Tiếp xúc trong.", "C. Cắt nhau.", "D. Ở ngoài nhau."], size=13)

    add_p(doc, "**II. PHẦN TỰ LUẬN (7,0 điểm)**", size=13, sb=4, sa=0.8)
    add_p(doc, "**Bài 1. (2,5 điểm)**", size=13, sa=1)
    add_opts_row(doc, [
        "a) Giải phương trình: $(x - 4)(x + 1) = 0$;",
        "b) Giải hệ phương trình: $\\begin{cases} x + y = 7 \\\\ x - y = 3 \\end{cases}$."
    ], cols=2, size=13)

    add_p(doc, "**Bài 2. (2,0 điểm)** Tính giá trị các biểu thức sau:", size=13, sb=1.5, sa=1)
    add_opts_row(doc, [
        "a) $\\sqrt{36} + \\sqrt{16} - \\sqrt{9}$;",
        "b) $\\sqrt[3]{8} + \\sqrt{49}$."
    ], cols=2, size=13)

    add_text_with_right_pic(doc, [
        "**Bài 3. (2,5 điểm)** Cho tam giác $ABC$ vuông tại $A$ có $AB = 6\\text{ cm}$ và $AC = 8\\text{ cm}$ (như hình vẽ bên).",
        "a) Tính độ dài cạnh huyền $BC$.",
        "b) Tính tỉ số lượng giác $\\sin B$ và $\\cos B$."
    ], hfig('t9hn_image2.png'), pic_w_cm=5.2, size=13)

    add_p(doc, "**--Hết--**", size=13, align=WD_ALIGN_PARAGRAPH.CENTER, sb=6, sa=0)

    if with_ans:
        add_hdc_section(doc, 9, "3,0", "7,0", ['A','B','C','D','B','A'], [
            ("Bài 1a (1,0đ)", ["$(x - 4)(x + 1) = 0 \\Rightarrow x - 4 = 0$ hoặc $x + 1 = 0$ (0,5đ).", "Suy ra $x = 4$ hoặc $x = -1$ (0,5đ)."], "1,00"),
            ("Bài 1b (1,5đ)", ["Cộng từng vế hai phương trình: $2x = 10 \\Rightarrow x = 5$ (0,75đ).", "Thay $x = 5$ vào $x + y = 7 \\Rightarrow y = 2$. Nghiệm $(x;\\; y) = (5;\\; 2)$ (0,75đ)."], "1,50"),
            ("Bài 2a (1,0đ)", ["$\\sqrt{36} + \\sqrt{16} - \\sqrt{9} = 6 + 4 - 3 = 7$."], "1,00"),
            ("Bài 2b (1,0đ)", ["$\\sqrt[3]{8} + \\sqrt{49} = 2 + 7 = 9$."], "1,00"),
            ("Bài 3a (1,5đ)", ["Pythagore trong $\\Delta ABC$ vuông tại $A$: $BC^2 = AB^2 + AC^2 = 6^2 + 8^2 = 100$ (0,75đ).", "Suy ra $BC = \\sqrt{100} = 10\\;(\\text{cm})$ (0,75đ)."], "1,50"),
            ("Bài 3b (1,0đ)", ["$\\sin B = \\frac{AC}{BC} = \\frac{8}{10} = \\frac{4}{5}$ (0,5đ); $\\cos B = \\frac{AB}{BC} = \\frac{6}{10} = \\frac{3}{5}$ (0,5đ)."], "1,00"),
        ], "Hoàng Tấn Thiên")

    fname = "KIEM TRA CUOI KY 1 - TOAN 9 - DANH CHO HSHN - CO DAP AN.docx" if with_ans else "KIEM TRA CUOI KY 1 - TOAN 9 - DANH CHO HSHN.docx"
    out = os.path.join(OUT_DIR, fname)
    doc.save(out); print("Saved:", out)

if __name__ == '__main__':
    for fn in [build_t6, build_t7, build_t9]:
        fn(False); fn(True)
    print("ALL 6 HSHN DOCX BUILT!")
