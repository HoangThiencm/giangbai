# -*- coding: utf-8 -*-
import os, sys, re
import docx
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

sys.path.insert(0, os.path.abspath(r'TROLYTHIEN\engine'))
from de_cuong_docx_helper import latex_to_omml

FIG_DIR = os.path.abspath(r'TROLYTHIEN\TEMP\14.12\ct_figs')
OUT_DIR = os.path.abspath(r'TROLYTHIEN\4_DUYET_DE\Ket_qua\14.12\DE CHINH THUC')
os.makedirs(OUT_DIR, exist_ok=True)

def fig(name):
    return os.path.join(FIG_DIR, name)

# ==============================================================================
# DOCX FORMATTING & OMML HELPERS
# ==============================================================================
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

def set_cell_margins(cell, top=30, bottom=30, left=60, right=60):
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
    """Supports $...$ for native Word OMML, **...** for bold, *...* for italic."""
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

def new_exam_doc(grade, is_hdc=False):
    doc = docx.Document()
    sec = doc.sections[0]
    sec.page_width = Cm(21.0); sec.page_height = Cm(29.7)
    sec.top_margin = Cm(1.00); sec.bottom_margin = Cm(1.00)
    sec.left_margin = Cm(2.00); sec.right_margin = Cm(1.50)

    # Exact PDF form header: 2-col borderless table, left has boxed "ĐỀ CHÍNH THỨC"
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

    # Inner single-cell boxed "ĐỀ CHÍNH THỨC"
    bt = c0.add_table(rows=1, cols=1)
    bt.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_borders_grid(bt, "000000", "6")
    bc = bt.rows[0].cells[0]; bc.width = Cm(4.8)
    set_cell_margins(bc, 35, 35, 60, 60)
    bp = bc.paragraphs[0]; bp.alignment = WD_ALIGN_PARAGRAPH.CENTER; bp.paragraph_format.space_after = Pt(0)
    add_rich(bp, "**ĐỀ CHÍNH THỨC**", size=13)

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
    set_cell_margins(c0, 10, 10, 0, 60); set_cell_margins(c1, 10, 10, 20, 0)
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

def add_hdc_section(doc, grade, mcqs, tl_rows, gv_names):
    doc.add_page_break()
    add_p(doc, f"**HƯỚNG DẪN CHẤM ĐỀ KIỂM TRA CUỐI HỌC KỲ 1 — MÔN TOÁN {grade}**", size=12, align=WD_ALIGN_PARAGRAPH.CENTER, sa=2)
    add_p(doc, "*Năm học: 2026 - 2027 — Đề chính thức*", size=11, align=WD_ALIGN_PARAGRAPH.CENTER, sa=6)

    add_p(doc, "**I. PHẦN TRẮC NGHIỆM (3,0 điểm — Mỗi câu đúng được 0,25 điểm)**", size=11, sa=3)
    mt = doc.add_table(rows=2, cols=13)
    mt.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_borders_grid(mt, "000000", "4")
    mt.rows[0].cells[0].paragraphs[0].add_run("Câu").bold = True
    mt.rows[1].cells[0].paragraphs[0].add_run("Đáp án").bold = True
    for i in range(13):
        for r in (0, 1):
            cell = mt.rows[r].cells[i]
            cell.width = Cm(1.9 if i == 0 else 1.30)
            set_cell_margins(cell, 25, 25, 20, 20)
            if r == 0: set_cell_bg(cell, "EBF5FB")
            p = cell.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(0)
            if i > 0:
                add_rich(p, f"**{i}**" if r == 0 else f"**{mcqs[i-1]}**", size=10.5)
            else:
                for run in p.runs: run.font.name = "Times New Roman"; run.font.size = Pt(10.5)

    add_p(doc, "**II. PHẦN TỰ LUẬN (7,0 điểm)**", size=11, sb=6, sa=3)
    ht = doc.add_table(rows=1 + len(tl_rows), cols=3)
    ht.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_borders_grid(ht, "000000", "4")
    hdrs = [("Bài / Ý", 2.3), ("Nội dung đáp án chi tiết", 14.3), ("Điểm", 1.8)]
    for ci, (h, w) in enumerate(hdrs):
        c = ht.rows[0].cells[ci]; c.width = Cm(w); set_cell_bg(c, "EBF5FB"); set_cell_margins(c, 30, 30, 50, 50)
        p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(0)
        add_rich(p, f"**{h}**", size=10.5)
    for ri, (lbl, lines, pts, pic_opt) in enumerate(tl_rows, start=1):
        c0, c1, c2 = ht.rows[ri].cells
        c0.width = Cm(2.2); c1.width = Cm(13.5); c2.width = Cm(1.8)
        for c in (c0, c1, c2):
            set_cell_margins(c, 25, 25, 50, 50); c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p0 = c0.paragraphs[0]; p0.alignment = WD_ALIGN_PARAGRAPH.CENTER; p0.paragraph_format.space_after = Pt(0)
        add_rich(p0, f"**{lbl}**", size=10.5)
        for idx, ln in enumerate(lines):
            p1 = c1.paragraphs[0] if idx == 0 else c1.add_paragraph()
            p1.alignment = WD_ALIGN_PARAGRAPH.LEFT; p1.paragraph_format.space_after = Pt(2); p1.paragraph_format.line_spacing = 1.05
            add_rich(p1, ln, size=10.5)
        if pic_opt:
            pp = c1.add_paragraph(); pp.alignment = WD_ALIGN_PARAGRAPH.CENTER; pp.paragraph_format.space_after = Pt(0)
            pp.add_run().add_picture(pic_opt, width=Cm(6.0))
        p2 = c2.paragraphs[0]; p2.alignment = WD_ALIGN_PARAGRAPH.CENTER; p2.paragraph_format.space_after = Pt(0)
        add_rich(p2, pts, size=10.5)

    add_p(doc, "*Lưu ý chung: Học sinh trình bày theo cách khác nhưng lập luận chặt chẽ, kết quả chính xác vẫn đạt điểm tối đa tương ứng từng phần.*", size=10.5, sb=4, sa=6)
    st = doc.add_table(rows=1, cols=3); st.alignment = WD_TABLE_ALIGNMENT.CENTER; set_borders_none(st)
    for ci, txt in enumerate(["**DUYỆT CỦA BGH**", "**TỔ TRƯỞNG CHUYÊN MÔN**\n\n\n**Hoàng Tấn Thiên**", f"**GIÁO VIÊN RA ĐỀ**\n\n\n**{gv_names}**"]):
        c = st.rows[0].cells[ci]; c.width = Cm(5.83)
        p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(0)
        add_rich(p, txt, size=10.5)

# ==============================================================================
# BUILD TOAN 6 OFFICIAL EXAM (100% OMML)
# ==============================================================================
def build_toan6(with_ans=False):
    doc = new_exam_doc(6, with_ans)
    add_p(doc, "**I. PHẦN TRẮC NGHIỆM (3,0 điểm)** *Khoanh tròn chữ cái đứng trước câu trả lời đúng nhất:*", size=13, sb=1.5, sa=0.8)

    add_p(doc, "**Câu 1.** Số phần tử của tập hợp $B = \\{3;\\; 6;\\; 9;\\; 12;\\; 15;\\; 18;\\; 21\\}$ là:", size=13, sa=1)
    add_opts_row(doc, ["A. $6$.", "B. $7$.", "C. $8$.", "D. $5$."])

    add_p(doc, "**Câu 2.** Tập hợp các ước nguyên của $19$ là:", size=13, sa=1)
    add_opts_row(doc, ["A. $\\{1;\\; 19\\}$.", "B. $\\{-1;\\; -19\\}$.", "C. $\\{-19;\\; -1;\\; 1;\\; 19\\}$.", "D. $\\{0;\\; 19;\\; 38;\\; \\dots\\}$."])

    add_p(doc, "**Câu 3.** Trong các số sau, số chia hết cho $9$ là:", size=13, sa=1)
    add_opts_row(doc, ["A. $325$.", "B. $418$.", "C. $1204$.", "D. $738$."])

    add_p(doc, "**Câu 4.** Số đối của $-27$ là:", size=13, sa=1)
    add_opts_row(doc, ["A. $27$.", "B. $-27$.", "C. $72$.", "D. $-72$."])

    add_p(doc, "**Câu 5.** Số liền trước của số nguyên $-24$ là:", size=13, sa=1)
    add_opts_row(doc, ["A. $-23$.", "B. $-25$.", "C. $23$.", "D. $25$."])

    add_p(doc, "**Câu 6.** Kết quả sắp xếp các số nguyên $-11;\\; 5;\\; 0;\\; -4$ theo thứ tự tăng dần là:", size=13, sa=1)
    add_opts_row(doc, ["A. $-4;\\; -11;\\; 0;\\; 5$.", "B. $5;\\; 0;\\; -4;\\; -11$.", "C. $-11;\\; -4;\\; 0;\\; 5$.", "D. $0;\\; -4;\\; -11;\\; 5$."], cols=2)

    add_p(doc, "**Câu 7.** Quan sát bốn hình vẽ sau, hình có tâm đối xứng là:", size=13, sa=1)
    add_center_pic(doc, fig('t6_image1.png'), 14.8)
    add_opts_row(doc, ["A. H1.", "B. H2.", "C. H3.", "D. H4."])

    add_p(doc, "**Câu 8.** Trong các hình vẽ dưới đây, hình có dạng lục giác đều là:", size=13, sa=1)
    add_center_pic(doc, fig('t6_image2.png'), 14.8)
    add_opts_row(doc, ["A. Hình 1.", "B. Hình 2.", "C. Hình 3.", "D. Hình 4."])

    add_p(doc, "**Câu 9.** Trong các chữ cái in hoa sau (viết theo nét chuẩn đối xứng), chữ cái **không** có trục đối xứng là:", size=13, sa=1)
    add_opts_row(doc, ["A. Chữ A.", "B. Chữ Z.", "C. Chữ M.", "D. Chữ T."])

    add_p(doc, "**Câu 10.** Phân tích số $180$ ra thừa số nguyên tố ta được kết quả là:", size=13, sa=1)
    add_opts_row(doc, ["A. $2^2 \\cdot 3^2 \\cdot 5$.", "B. $2^3 \\cdot 3 \\cdot 5$.", "C. $2 \\cdot 3^2 \\cdot 10$.", "D. $4 \\cdot 9 \\cdot 5$."])

    add_p(doc, "**Câu 11.** Một sân cầu lông hình chữ nhật có chiều dài $14\\text{ m}$ và chiều rộng $6\\text{ m}$. Chu vi của sân cầu lông đó là:", size=13, sa=1)
    add_opts_row(doc, ["A. $84\\text{ m}^2$.", "B. $84\\text{ m}$.", "C. $40\\text{ m}^2$.", "D. $40\\text{ m}$."])

    add_p(doc, "**Câu 12.** Nhiệt độ tại một đỉnh núi lúc $18$ giờ là $2^\\circ\\text{C}$. Đến $23$ giờ, nhiệt độ giảm xuống $7^\\circ\\text{C}$. Nhiệt độ lúc $23$ giờ là:", size=13, sa=1)
    add_opts_row(doc, ["A. $9^\\circ\\text{C}$.", "B. $5^\\circ\\text{C}$.", "C. $-5^\\circ\\text{C}$.", "D. $-9^\\circ\\text{C}$."])

    add_p(doc, "**II. PHẦN TỰ LUẬN (7,0 điểm)**", size=13, sb=1.5, sa=0.8)
    add_p(doc, "**Bài 1. (1,5 điểm)**", size=13, sa=1)
    add_p(doc, "a) Viết tập hợp $A = \\{x \\in \\mathbb{N} \\mid 6 < x \\le 12\\}$ bằng cách liệt kê các phần tử.", size=13, sa=1)
    add_p(doc, "b) Sắp xếp các số nguyên sau theo thứ tự tăng dần: $-17;\\; 24;\\; 0;\\; -29;\\; -5;\\; 8$.", size=13, sa=1)
    add_p(doc, "c) Tìm số đối của các số nguyên sau: $35$ và $-58$.", size=13, sa=0.8)

    add_p(doc, "**Bài 2. (2,0 điểm)**", size=13, sa=1)
    add_p(doc, "a) Tính hợp lí: $(-37) \\cdot 46 + 37 \\cdot (-54) + 200$.", size=13, sa=1)
    add_p(doc, "b) Thực hiện phép tính: $5^7 : 5^5 + 2^3 \\cdot [55 - (11 - 4)^2] - 2026^0$.", size=13, sa=1)
    add_p(doc, "c) Quan sát các hình vẽ sau, hãy cho biết hình nào có trục đối xứng, hình nào có tâm đối xứng?", size=13, sa=1)
    add_center_pic(doc, fig('t6_image3.png'), 13.5)
    add_p(doc, "d) Viết tập hợp $E$ gồm các số nguyên $x$ thỏa mãn $-4 < x \\le 2$ bằng cách liệt kê các phần tử, rồi chỉ ra số nguyên nhỏ nhất và số nguyên lớn nhất của tập hợp $E$.", size=13, sa=0.8)

    add_p(doc, "**Bài 3. (1,0 điểm)** Câu lạc bộ Đọc sách của một trường THCS quyên góp được một số quyển truyện thiếu nhi trong khoảng từ $320$ đến $400$ quyển. Nếu xếp số truyện đó thành từng bó $10$ quyển, $12$ quyển hoặc $15$ quyển thì đều vừa đủ (không thừa quyển nào). Tính số quyển truyện mà câu lạc bộ đã quyên góp được.", size=13, sa=0.8)

    add_text_with_right_pic(doc, [
        "**Bài 4. (1,5 điểm)** Một mảnh đất hình chữ nhật $ABCD$ có chiều dài $AB = 20\\text{ m}$ và chiều rộng $BC = 12\\text{ m}$. Ở giữa mảnh đất, người ta thiết kế một bồn hoa hình thoi $MNPQ$ có độ dài hai đường chéo là $MP = 10\\text{ m}$ và $NQ = 6\\text{ m}$ (như hình vẽ). Phần đất còn lại xung quanh bồn hoa được lát gạch làm sân chơi.",
        "a) Tính chu vi và diện tích của mảnh đất hình chữ nhật $ABCD$.",
        "b) Tính diện tích bồn hoa hình thoi $MNPQ$ và diện tích phần đất lát gạch làm sân chơi.",
        "c) Biết chi phí lát gạch là $120\\,000$ đồng/$\\text{m}^2$ và chi phí trồng hoa trong bồn là $80\\,000$ đồng/$\\text{m}^2$. Tính tổng số tiền cần dùng để hoàn thiện sân chơi và bồn hoa đó.",
    ], fig('t6_image4.png'), pic_w_cm=6.4, size=13)

    add_p(doc, "**Bài 5. (1,0 điểm)** Trong cuộc thi “Đấu trường Toán học” gồm $25$ câu hỏi, ban tổ chức quy định: mỗi câu trả lời đúng được $+5$ điểm, mỗi câu trả lời sai bị $-2$ điểm, mỗi câu không trả lời được $0$ điểm.", size=13, sb=1.5, sa=1)
    add_p(doc, "a) Bạn Lan trả lời đúng $16$ câu, trả lời sai $6$ câu và không trả lời $3$ câu. Tính tổng số điểm bạn Lan đạt được.", size=13, sa=1)
    add_p(doc, "b) Bạn Minh đã trả lời hết cả $25$ câu (không bỏ qua câu nào) và đạt tổng cộng $69$ điểm. Hỏi bạn Minh đã trả lời đúng bao nhiêu câu và trả lời sai bao nhiêu câu?", size=13, sa=0.8)

    add_p(doc, "**--Hết--**", size=13, align=WD_ALIGN_PARAGRAPH.CENTER, sa=0)

    if with_ans:
        add_hdc_section(doc, 6, ['B','C','D','A','B','C','D','A','B','A','D','C'], [
            ("Bài 1a\n(0,5đ)", ["$A = \\{7;\\; 8;\\; 9;\\; 10;\\; 11;\\; 12\\}$."], "0,50", None),
            ("Bài 1b\n(0,5đ)", ["Sắp xếp theo thứ tự tăng dần: $-29;\\; -17;\\; -5;\\; 0;\\; 8;\\; 24$."], "0,50", None),
            ("Bài 1c\n(0,5đ)", ["Số đối của $35$ là $-35$ (0,25đ); số đối của $-58$ là $58$ (0,25đ)."], "0,50", None),
            ("Bài 2a\n(0,5đ)", ["$(-37)\\cdot 46 + 37\\cdot(-54) + 200 = 37\\cdot[(-46) + (-54)] + 200 = 37\\cdot(-100) + 200 = -3500$."], "0,50", None),
            ("Bài 2b\n(0,5đ)", ["$5^2 + 8\\cdot[55 - 7^2] - 1 = 25 + 8\\cdot 6 - 1 = 25 + 48 - 1 = 72$."], "0,50", None),
            ("Bài 2c\n(0,5đ)", ["Các hình có trục đối xứng: Hình 1, Hình 3, Hình 4. Các hình có tâm đối xứng: Hình 2, Hình 4.", "*(Tìm đúng 3–4 hình trong đáp án đúng được 0,25đ)*."], "0,50", None),
            ("Bài 2d\n(0,5đ)", ["$E = \\{-3;\\; -2;\\; -1;\\; 0;\\; 1;\\; 2\\}$ (0,25đ). Số nhỏ nhất: $-3$; số lớn nhất: $2$ (0,25đ)."], "0,50", None),
            ("Bài 3\n(1,0đ)", [
                "Gọi số quyển truyện là $x$ ($x \\in \\mathbb{N}^*$, $320 \\le x \\le 400$). Ta có $x \\in \\text{BC}(10, 12, 15)$ (0,25đ).",
                "$10 = 2\\cdot 5;\\; 12 = 2^2\\cdot 3;\\; 15 = 3\\cdot 5 \\Rightarrow \\text{BCNN}(10,12,15) = 60$ (0,25đ).",
                "$\\text{BC}(10,12,15) = \\{0;\\; 60;\\; 120;\\; 180;\\; 240;\\; 300;\\; 360;\\; 420;\\; \\dots\\}$ (0,25đ).",
                "Vì $320 \\le x \\le 400$ nên $x = 360$. Vậy câu lạc bộ quyên góp được $360$ quyển truyện (0,25đ)."
            ], "1,00", None),
            ("Bài 4a\n(0,5đ)", ["Chu vi: $2\\cdot(20 + 12) = 64\\;(\\text{m})$ (0,25đ). Diện tích: $20\\cdot 12 = 240\\;(\\text{m}^2)$ (0,25đ)."], "0,50", None),
            ("Bài 4b\n(0,5đ)", ["Diện tích bồn hoa: $\\frac{1}{2}\\cdot 10\\cdot 6 = 30\\;(\\text{m}^2)$ (0,25đ). Diện tích sân chơi: $240 - 30 = 210\\;(\\text{m}^2)$ (0,25đ)."], "0,50", None),
            ("Bài 4c\n(0,5đ)", ["Tiền lát gạch: $210\\cdot 120\\,000 = 25\\,200\\,000$ đ; tiền hoa: $30\\cdot 80\\,000 = 2\\,400\\,000$ đ (0,25đ).", "Tổng số tiền: $25\\,200\\,000 + 2\\,400\\,000 = 27\\,600\\,000$ đồng (0,25đ)."], "0,50", None),
            ("Bài 5a\n(0,5đ)", ["Tổng điểm bạn Lan: $16\\cdot 5 + 6\\cdot(-2) + 3\\cdot 0 = 80 - 12 = 68$ (điểm)."], "0,50", None),
            ("Bài 5b\n(0,5đ)", [
                "Giả sử đúng cả $25$ câu: $25\\cdot 5 = 125$ điểm; chênh lệch: $125 - 69 = 56$ điểm (0,25đ).",
                "Mỗi câu sai giảm: $5 - (-2) = 7$ điểm $\\Rightarrow$ số câu sai: $56 : 7 = 8$; số câu đúng: $25 - 8 = 17$ câu (0,25đ)."
            ], "0,50", None),
        ], "Nguyễn Thị Thảo")

    fname = "KIEM TRA CUOI KY 1 - TOAN 6 - CO DAP AN.docx" if with_ans else "KIEM TRA CUOI KY 1 - TOAN 6.docx"
    out = os.path.join(OUT_DIR, fname)
    doc.save(out)
    print("Saved:", out)
    return out

# ==============================================================================
# BUILD TOAN 7 OFFICIAL EXAM (100% OMML — ZERO MATHTYPE!)
# ==============================================================================
def build_toan7(with_ans=False):
    doc = new_exam_doc(7, with_ans)
    add_p(doc, "**I. PHẦN TRẮC NGHIỆM (3,0 điểm)** *Chọn chữ cái đứng trước câu trả lời đúng rồi ghi vào giấy làm bài:*", size=13, sb=1.5, sa=0.8)

    add_p(doc, "**Câu 1.** Trong các số sau, số nào **không** là số hữu tỉ?", size=13, sa=1)
    add_opts_row(doc, ["A. $\\sqrt{7}$.", "B. $\\frac{3}{4}$.", "C. $12{,}5$.", "D. $-1$."])

    add_p(doc, "**Câu 2.** Số đối của số $-6{,}5$ là:", size=13, sa=1)
    add_opts_row(doc, ["A. $-6{,}5$.", "B. $6{,}5$.", "C. $\\frac{-1}{6{,}5}$.", "D. $\\frac{1}{6{,}5}$."])

    add_p(doc, "**Câu 3.** Căn bậc hai số học của $9$ là:", size=13, sa=1)
    add_opts_row(doc, ["A. $3$.", "B. $-3$.", "C. $81$.", "D. $-81$."])

    add_p(doc, "**Câu 4.** Trong các số sau, số nào là số thập phân hữu hạn?", size=13, sa=1)
    add_opts_row(doc, ["A. $\\sqrt{45}$.", "B. $0,(01)$.", "C. $16{,}2325\\dots$", "D. $4{,}5$."])

    add_p(doc, "**Câu 5.** Tập hợp các số thực được kí hiệu là:", size=13, sa=1)
    add_opts_row(doc, ["A. $\\mathbb{Z}$.", "B. $\\mathbb{I}$.", "C. $\\mathbb{R}$.", "D. $\\mathbb{Q}$."])

    add_p(doc, "**Câu 6.** Khẳng định nào sau đây là **sai**?", size=13, sa=1)
    add_opts_row(doc, ["A. $\\sqrt{2} < \\sqrt{3}$.", "B. $\\sqrt{2} < -3$.", "C. $\\sqrt{2} > 0$.", "D. $-\\sqrt{2} < 0$."])

    add_p(doc, "**Câu 7.** Quan sát hình vẽ sau. Góc $O_1$ và góc $O_2$ là hai góc:", size=13, sa=1)
    add_center_pic(doc, fig('t7_c7.png'), 6.8)
    add_opts_row(doc, ["A. kề nhau.", "B. đối đỉnh.", "C. kề bù.", "D. so le trong."])

    add_p(doc, "**Câu 8.** Cho điểm $A$ nằm ngoài đường thẳng $d$. Có bao nhiêu đường thẳng đi qua điểm $A$ và song song với đường thẳng $d$?", size=13, sa=1)
    add_opts_row(doc, ["A. vô số.", "B. $3$.", "C. $2$.", "D. $1$."])

    add_p(doc, "**Câu 9.** Cho hai tam giác $\\Delta ABC$ và $\\Delta MNP$ có $AB = MN$, $AC = MP$, $BC = NP$. Nhận xét nào sau đây đúng?", size=13, sa=1)
    add_opts_row(doc, ["A. $\\Delta ABC = \\Delta MNP$.", "B. $\\Delta ABC = \\Delta MPN$.", "C. $\\Delta ABC = \\Delta PNM$.", "D. $\\Delta ACB = \\Delta MNP$."])

    add_p(doc, "**Câu 10.** Đường thẳng $d$ là đường trung trực của đoạn thẳng $AB$ khi:", size=13, sa=1)
    add_opts_row(doc, [
        "A. đường thẳng $d$ cắt đoạn thẳng $AB$.",
        "B. đường thẳng $d$ vuông góc với $AB$ tại trung điểm của $AB$.",
        "C. đường thẳng $d$ vuông góc với đoạn thẳng $AB$.",
        "D. đường thẳng $d$ đi qua trung điểm của đoạn thẳng $AB$."
    ], cols=2, size=13)

    add_p(doc, "**Câu 11.** Bảng số liệu sau cho biết tỉ lệ các loại sách ở một thư viện trường học. Hỏi loại sách nào có nhiều nhất?", size=13, sa=1)
    t11 = doc.add_table(rows=2, cols=5); t11.alignment = WD_TABLE_ALIGNMENT.CENTER; set_borders_grid(t11, "000000", "4")
    r11 = [["**Loại sách**", "Sách giáo khoa", "Sách tham khảo", "Sách khác", "Sách truyện"],
           ["**Tỉ lệ**", "$40\\%$", "$25\\%$", "$15\\%$", "$20\\%$"]]
    for ri in (0, 1):
        for ci in range(5):
            c = t11.rows[ri].cells[ci]; c.width = Cm(3.68); set_cell_margins(c, 15, 15, 25, 25)
            p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(0)
            add_rich(p, r11[ri][ci], size=13)
    add_opts_row(doc, ["A. Sách tham khảo.", "B. Sách giáo khoa.", "C. Sách truyện.", "D. Sách khác."])

    add_text_with_right_pic(doc, [
        "**Câu 12.** Biểu đồ bên thể hiện tỉ lệ loại kem bán được trong một ngày của một cửa hàng. Hãy cho biết tỉ lệ kem ốc quế bán được chiếm bao nhiêu phần trăm?",
        "**A.** $11\\%$.        **B.** $50\\%$.        **C.** $25\\%$.        **D.** $8\\%$."
    ], fig('t7_c12.png'), pic_w_cm=7.5, size=13)

    add_p(doc, "**II. PHẦN TỰ LUẬN (7,0 điểm)**", size=13, sb=1.5, sa=0.8)
    add_p(doc, "**Bài 1. (1,5 điểm)** Thực hiện các phép tính:", size=13, sa=1)
    add_opts_row(doc, ["a) $\\frac{-3}{11} \\cdot \\frac{4}{9} + \\frac{-3}{11} \\cdot \\frac{5}{9}$", "b) $\\sqrt{\\frac{121}{16}} - \\left|\\frac{3}{4}\\right|$"], cols=2, size=13)

    add_p(doc, "**Bài 2. (1,0 điểm)** Bìa trước của sách giáo khoa *Toán 7, tập một* có dạng hình chữ nhật dài $26{,}5\\text{ cm}$ và rộng $19\\text{ cm}$. Diện tích bìa trước được tính bằng $26{,}5 \\cdot 19\\;(\\text{cm}^2)$. Hãy tính diện tích bìa trước và làm tròn kết quả với độ chính xác $d = 0{,}5$.", size=13, sa=0.8)

    add_p(doc, "**Bài 3. (1,5 điểm)** Kết quả tìm hiểu về khả năng tự nấu ăn của các bạn lớp 7A được cho bởi bảng sau:", size=13, sa=1)
    t3 = doc.add_table(rows=2, cols=5); t3.alignment = WD_TABLE_ALIGNMENT.CENTER; set_borders_grid(t3, "000000", "4")
    r3 = [["**Khả năng tự nấu ăn**", "Không đạt", "Đạt", "Khá", "Tốt"],
          ["**Số bạn nữ tự đánh giá**", "$1$", "$7$", "$4$", "$3$"]]
    for ri in (0, 1):
        for ci in range(5):
            c = t3.rows[ri].cells[ci]; c.width = Cm(5.6 if ci == 0 else 3.2); set_cell_margins(c, 15, 15, 25, 25)
            p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(0)
            add_rich(p, r3[ri][ci], size=13)
    add_p(doc, "a) Trong hai dãy dữ liệu trên, dãy nào là dãy số liệu?", size=13, sb=1, sa=1)
    add_p(doc, "b) Dữ liệu trên có đại diện cho khả năng tự nấu ăn của các bạn lớp 7A được không? Tại sao?", size=13, sa=1)
    add_p(doc, "c) Số lượng bạn nữ nấu ăn không đạt chiếm tỉ lệ bao nhiêu phần trăm so với số bạn học sinh nữ của lớp 7A?", size=13, sa=0.8)

    add_text_with_right_pic(doc, [
        "**Bài 4. (1,0 điểm)**",
        "a) Điền vào chỗ (...) để hoàn thành định lí sau: “Hai góc đối đỉnh thì...”",
        "b) Cho hình vẽ bên, biết $\\widehat{yOz} = 100^\\circ$. Khi đó, số đo của $\\widehat{xOy}$ là bao nhiêu? Vì sao?"
    ], fig('t7_b4b.png'), pic_w_cm=6.8, size=13)

    add_p(doc, "**Bài 5. (1,5 điểm)** Cho $\\Delta ABC$ vuông tại $A$, tia phân giác của $\\widehat{ABC}$ cắt cạnh $AC$ tại $E$ ($E \\in AC$). Từ $E$ kẻ $EK \\perp BC$ ($K \\in BC$).", size=13, sb=1.5, sa=1)
    add_p(doc, "a) Chứng minh rằng $\\Delta ABE = \\Delta KBE$.       b) Gọi $H$ là giao điểm của hai đường thẳng $BA$ và $KE$. Chứng minh rằng $AH = KC$.", size=13, sa=0.8)

    add_p(doc, "**Bài 6. (0,5 điểm)** Bác Nhi gửi tiết kiệm $60$ triệu đồng tại một ngân hàng với kỳ hạn $1$ năm, lãi suất $6{,}5\\%$/năm và nhận lãi vào cuối kỳ. Khi đến kỳ hạn $1$ năm, bác rút ra $\\frac{1}{3}$ tổng số tiền (kể cả gốc lẫn lãi) để mua sắm đồ dùng cho gia đình. Hỏi sau khi rút, bác Nhi còn bao nhiêu tiền trong ngân hàng?", size=13, sa=0.8)

    add_p(doc, "**--Hết--**", size=13, align=WD_ALIGN_PARAGRAPH.CENTER, sa=0)

    if with_ans:
        add_hdc_section(doc, 7, ['A','B','A','D','C','B','B','D','A','B','B','C'], [
            ("Bài 1\n(1,5đ)", [
                "a) $\\frac{-3}{11}\\cdot\\frac{4}{9} + \\frac{-3}{11}\\cdot\\frac{5}{9} = \\frac{-3}{11}\\cdot\\left(\\frac{4}{9} + \\frac{5}{9}\\right) = \\frac{-3}{11}\\cdot 1 = \\frac{-3}{11}$ (0,75đ).",
                "b) $\\sqrt{\\frac{121}{16}} - \\left|\\frac{3}{4}\\right| = \\frac{11}{4} - \\frac{3}{4} = \\frac{8}{4} = 2$ (0,75đ)."
            ], "1,50", None),
            ("Bài 2\n(1,0đ)", [
                "Diện tích bìa trước SGK là: $26{,}5 \\cdot 19 = 503{,}5\\;(\\text{cm}^2)$ (0,5đ).",
                "Làm tròn kết quả với độ chính xác $d = 0{,}5$ là $503{,}5 \\approx 504\\;(\\text{cm}^2)$ (0,5đ)."
            ], "1,00", None),
            ("Bài 3\n(1,5đ)", [
                "a) Dãy số liệu là: Số bạn nữ tự đánh giá nấu ăn: $1;\\; 7;\\; 4;\\; 3$ (0,5đ).",
                "b) Dữ liệu trên **không đại diện** cho khả năng tự nấu ăn của cả lớp 7A vì chỉ khảo sát các bạn nữ, thiếu dữ liệu các bạn nam (0,5đ).",
                "c) Tỉ lệ phần trăm số bạn nữ nấu ăn không đạt là: $\\frac{1 \\cdot 100}{15} = 6,(6)\\%$ (0,5đ)."
            ], "1,50", None),
            ("Bài 4\n(1,0đ)", [
                "a) Điền vào chỗ trống: **bằng nhau** (0,5đ).",
                "b) Vì $\\widehat{xOy}$ và $\\widehat{yOz}$ là hai góc kề bù nên $\\widehat{xOy} + \\widehat{yOz} = 180^\\circ$ (0,25đ).",
                "Suy ra $\\widehat{xOy} = 180^\\circ - 100^\\circ = 80^\\circ$ (0,25đ)."
            ], "1,00", None),
            ("Bài 5\n(1,5đ)", [
                "Vẽ hình đúng, chính xác đến câu a (0,25đ).",
                "a) Xét $\\Delta ABE$ và $\\Delta KBE$ có: $\\widehat{BAE} = \\widehat{BKE} = 90^\\circ$; $\\widehat{ABE} = \\widehat{KBE}$ (gt); $BE$ cạnh chung $\\Rightarrow \\Delta ABE = \\Delta KBE$ (ch – gn) (0,75đ).",
                "b) Từ $\\Delta ABE = \\Delta KBE \\Rightarrow AE = KE$. Xét $\\Delta AEH$ và $\\Delta KEC$ có: $\\widehat{EAH} = \\widehat{EKC} = 90^\\circ$, $AE = KE$, $\\widehat{AEH} = \\widehat{KEC}$ (đối đỉnh) $\\Rightarrow \\Delta AEH = \\Delta KEC$ (g.c.g) $\\Rightarrow AH = KC$ (0,5đ)."
            ], "1,50", fig('t7_b5_hdc.png')),
            ("Bài 6\n(0,5đ)", [
                "Tiền lãi sau 1 năm: $60 \\cdot 6{,}5\\% = 3{,}9$ (triệu đồng). Tổng gốc và lãi: $60 + 3{,}9 = 63{,}9$ (triệu đồng) (0,25đ).",
                "Tiền rút ra: $63{,}9 \\cdot \\frac{1}{3} = 21{,}3$ (triệu đồng). Còn lại: $63{,}9 - 21{,}3 = 42{,}6$ (triệu đồng) (0,25đ)."
            ], "0,50", None),
        ], "Lê Thị Bình – Hoàng Xuân Ánh")

    fname = "KIEM TRA CUOI KY 1 - TOAN 7 - CO DAP AN.docx" if with_ans else "KIEM TRA CUOI KY 1 - TOAN 7.docx"
    out = os.path.join(OUT_DIR, fname)
    doc.save(out)
    print("Saved:", out)
    return out

# ==============================================================================
# BUILD TOAN 8 OFFICIAL EXAM (100% OMML — ZERO MATHTYPE!)
# ==============================================================================
def build_toan8(with_ans=False):
    doc = new_exam_doc(8, with_ans)
    add_p(doc, "**I. PHẦN TRẮC NGHIỆM (3,0 điểm)** *Hãy chọn đáp án đúng nhất:*", size=13, sb=1.5, sa=0.8)

    add_p(doc, "**Câu 1.** Giá trị của đa thức $A = x^2y - 3xy$ tại $x = 1;\\; y = 2$ là:", size=13, sa=1)
    add_opts_row(doc, ["A. $8$.", "B. $-4$.", "C. $-2$.", "D. $10$."])

    add_p(doc, "**Câu 2.** Trong các biểu thức đại số sau, biểu thức nào **không phải** là đơn thức?", size=13, sa=1)
    add_opts_row(doc, ["A. $2x + 3y$.", "B. $3x^2y$.", "C. $0$.", "D. $x$."])

    add_p(doc, "**Câu 3.** Đơn thức nào sau đây đồng dạng với đơn thức $-5x^2y^3$?", size=13, sa=1)
    add_opts_row(doc, ["A. $\\frac{3}{5}x^3y$.", "B. $8x^3y^2z$.", "C. $-6x^3y$.", "D. $7x^2y^3$."])

    add_p(doc, "**Câu 4.** Đẳng thức nào trong các đẳng thức sau là hằng đẳng thức hiệu của hai bình phương?", size=13, sa=1)
    add_opts_row(doc, [
        "A. $(A - B)^2 = A^2 - 2AB + B^2$.",
        "B. $(A + B)^2 = A^2 + 2AB + B^2$.",
        "C. $(A - B)^3 = A^3 - 3A^2B + 3AB^2 - B^3$.",
        "D. $A^2 - B^2 = (A - B)(A + B)$."
    ], cols=2, size=13)

    add_p(doc, "**Câu 5.** Đa thức $2xy - 3x^3y^2 + 4y - 1$ có bao nhiêu hạng tử?", size=13, sa=1)
    add_opts_row(doc, ["A. $1$.", "B. $4$.", "C. $3$.", "D. $2$."])

    add_p(doc, "**Câu 6.** Cho các hình vẽ dưới đây. Đoạn thẳng $MN$ là đường trung bình của $\\Delta ABC$ trong hình nào?", size=13, sa=1)
    add_center_pic(doc, fig('t8_c6.png'), 15.8)
    add_opts_row(doc, ["A. Hình 1.", "B. Hình 2.", "C. Hình 3.", "D. Hình 4."])

    add_text_with_right_pic(doc, [
        "**Câu 7.** Cho hình vẽ bên, biết $DE \\parallel BC$. Tỉ số $\\frac{AD}{DB}$ bằng:",
        "**A.** $\\frac{AE}{AC}$.        **B.** $\\frac{EC}{AE}$.        **C.** $\\frac{AE}{EC}$.        **D.** $\\frac{BD}{AB}$."
    ], fig('t8_c7.png'), pic_w_cm=5.6, size=13)

    add_p(doc, "**Câu 8.** Trong các khẳng định sau, khẳng định nào là **sai**?", size=13, sa=1)
    add_opts_row(doc, [
        "A. Hình chữ nhật có hai đường chéo bằng nhau.",
        "B. Hình chữ nhật có $4$ góc vuông.",
        "C. Hình chữ nhật có hai đường chéo cắt nhau tại trung điểm mỗi đường.",
        "D. Hình chữ nhật có hai cạnh kề bằng nhau."
    ], cols=2, size=13)

    add_p(doc, "**Câu 9.** Hình thoi cần thêm yếu tố nào để trở thành hình vuông?", size=13, sa=1)
    add_opts_row(doc, ["A. Hai đường chéo vuông góc.", "B. Hai đường chéo bằng nhau.", "C. Các góc đối bằng nhau.", "D. Hai cạnh kề bằng nhau."], cols=2, size=13)

    add_p(doc, "**Câu 10.** Trong các dãy dữ liệu sau đây, dữ liệu nào là số liệu liên tục?", size=13, sa=1)
    add_opts_row(doc, [
        "A. Số học sinh của mỗi lớp khối 8.",
        "B. Tên các bạn tổ 1 của lớp 8A.",
        "C. Tên các món ăn sáng yêu thích của công nhân.",
        "D. Nhiệt độ trung bình (độ C) của các ngày trong năm."
    ], cols=2, size=13)

    add_p(doc, "**Câu 11.** Trong các trường hợp sau, trường hợp nào là thu thập dữ liệu gián tiếp?", size=13, sa=1)
    add_opts_row(doc, [
        "A. Tìm hiểu trên mạng Internet về số ca mắc COVID-19.",
        "B. Lập phiếu hỏi về các món ăn học sinh lớp yêu thích.",
        "C. Phỏng vấn học sinh về tình hình bạo lực học đường.",
        "D. Làm thí nghiệm xác định tính chất hóa học của oxygen."
    ], cols=2, size=13)

    add_p(doc, "**Câu 12.** Với câu hỏi *“Bạn cao bao nhiêu centimet?”*, Nga ghi kết quả của 4 bạn: $152;\\; 161;\\; 168;\\; 400$. Giá trị không hợp lí là:", size=13, sa=1)
    add_opts_row(doc, ["A. $152$.", "B. $168$.", "C. $400$.", "D. $161$."])

    add_p(doc, "**II. PHẦN TỰ LUẬN (7,0 điểm)**", size=13, sb=1.5, sa=0.8)
    add_p(doc, "**Bài 1. (2,25 điểm)**", size=13, sa=1)
    add_p(doc, "a) Điền vào chỗ trống để có hằng đẳng thức đúng: $A^2 - 2AB + B^2 = \\dots$", size=13, sa=1)
    add_p(doc, "b) Trong các biểu thức sau: $-2x^2y^3;\\; 2x^3y^2 + 9;\\; 3y;\\; \\frac{2y^2}{x}$, biểu thức nào là đơn thức?", size=13, sa=1)
    add_p(doc, "c) Thực hiện phép tính nhân: $3xy \\cdot (2x^2 - 3y)$.        d) Rút gọn biểu thức: $A = (x + 1)^2 + x(2 - x)$.", size=13, sa=0.8)

    add_p(doc, "**Bài 2. (1,25 điểm)** Phân tích các đa thức sau thành nhân tử:     a) $x^2 + 6x$         b) $x^2 - y^2 + 2x + 2y$.", size=13, sa=0.8)

    add_text_with_right_pic(doc, [
        "**Bài 3. (1,0 điểm)** Biểu đồ hình quạt tròn bên biểu diễn tỉ lệ phát thải khí nhà kính trong ba lĩnh vực: Nông nghiệp, Năng lượng, Chất thải năm 2020 của Việt Nam.",
        "a) Lĩnh vực nào chiếm tỉ lệ lớn nhất trong việc tạo ra khí thải nhà kính năm 2020?",
        "b) Tính lượng khí thải nhà kính của lĩnh vực Nông nghiệp năm 2020, biết tổng lượng phát thải cả ba lĩnh vực là $466$ triệu tấn khí cacbonic tương đương."
    ], fig('t8_b3.png'), pic_w_cm=7.4, size=13)

    add_text_with_right_pic(doc, [
        "**Bài 4. (2,0 điểm)**",
        "**4.1.** Tính độ dài $x$ trong hình vẽ bên.",
        "**4.2.** Cho $\\Delta ABC$ cân tại $A$ có $AM$ là đường cao ($M \\in BC$). Gọi $D$ là trung điểm của $AC$, trên tia đối của tia $DM$ lấy điểm $E$ sao cho $DE = DM$.",
        "a) Chứng minh $AMCE$ là hình chữ nhật.",
        "b) Gọi $I$ là trung điểm của $AM$. Chứng minh ba điểm $B, I, E$ thẳng hàng."
    ], fig('t8_b41.png'), pic_w_cm=5.8, size=13)

    add_text_with_right_pic(doc, [
        "**Bài 5. (0,5 điểm)** Vườn cây nhà Lan có dạng $\\Delta ABC$ với hàng ổi $AB = 15\\text{ m}$, hàng táo $AC = 20\\text{ m}$, hàng bưởi $BC = 28\\text{ m}$. Ở $A, B, C$ có các vòi tưới số 1, 2, 3. Bố Lan dẫn đường ống từ $A$ theo tia phân giác $\\widehat{BAC}$ cắt $BC$ tại $D$ (vòi tưới số 4). Hỏi vòi số 4 cách vòi số 3 bao nhiêu mét?"
    ], fig('t8_b5.png'), pic_w_cm=6.6, size=13)

    add_p(doc, "**--Hết--**", size=13, align=WD_ALIGN_PARAGRAPH.CENTER, sb=1.5, sa=0)

    if with_ans:
        add_hdc_section(doc, 8, ['B','A','D','D','B','C','C','D','B','D','A','C'], [
            ("Bài 1\n(2,25đ)", [
                "a) $A^2 - 2AB + B^2 = (A - B)^2$ (0,5đ).",
                "b) Các đơn thức: $-2x^2y^3$ và $3y$ (0,5đ — đúng mỗi đơn thức 0,25đ).",
                "c) $3xy\\cdot(2x^2 - 3y) = 6x^3y - 9xy^2$ (0,5đ).",
                "d) $A = x^2 + 2x + 1 + 2x - x^2 = 4x + 1$ (0,75đ)."
            ], "2,25", None),
            ("Bài 2\n(1,25đ)", [
                "a) $x^2 + 6x = x(x + 6)$ (0,5đ).",
                "b) $x^2 - y^2 + 2x + 2y = (x - y)(x + y) + 2(x + y) = (x + y)(x - y + 2)$ (0,75đ)."
            ], "1,25", None),
            ("Bài 3\n(1,0đ)", [
                "a) Lĩnh vực chiếm tỉ lệ lớn nhất: **Năng lượng** ($81{,}78\\%$) (0,5đ).",
                "b) Lượng khí thải lĩnh vực Nông nghiệp: $466 \\cdot 12{,}51\\% = 58{,}2966$ (triệu tấn) (0,5đ)."
            ], "1,00", None),
            ("Bài 4\n(2,0đ)", [
                "4.1. $M, N$ là trung điểm $AB, AC \\Rightarrow MN$ là đường trung bình $\\Delta ABC \\Rightarrow x = MN = \\frac{1}{2}BC = 4\\;(\\text{cm})$ (0,5đ).",
                "4.2. Vẽ hình đúng đến câu a (0,25đ).",
                "a) Tứ giác $AMCE$ có hai đường chéo $AC, ME$ cắt nhau tại trung điểm $D$ mỗi đường $\\Rightarrow AMCE$ là hình bình hành; lại có $\\widehat{AMC} = 90^\\circ \\Rightarrow AMCE$ là hình chữ nhật (0,75đ).",
                "b) $AMCE$ là HCN $\\Rightarrow AE \\parallel MC$ và $AE = MC$. Mà $BM = MC$ ($\\Delta ABC$ cân) $\\Rightarrow AE \\parallel BM, AE = BM \\Rightarrow ABME$ là hình bình hành $\\Rightarrow$ hai đường chéo $AM, BE$ cắt nhau tại trung điểm $I$ của $AM \\Rightarrow B, I, E$ thẳng hàng (0,5đ)."
            ], "2,00", None),
            ("Bài 5\n(0,5đ)", [
                "$AD$ là phân giác $\\widehat{BAC}$ trong $\\Delta ABC \\Rightarrow \\frac{DB}{DC} = \\frac{AB}{AC} = \\frac{15}{20} = \\frac{3}{4}$ (0,25đ).",
                "$\\frac{DB}{3} = \\frac{DC}{4} = \\frac{DB + DC}{7} = \\frac{28}{7} = 4 \\Rightarrow DC = 16\\;(\\text{m})$. Vậy vòi 4 cách vòi 3 là $16\\text{ m}$ (0,25đ)."
            ], "0,50", None),
        ], "Lê Thị Bình – Trần Long Hải")

    fname = "KIEM TRA CUOI KY 1 - TOAN 8 - CO DAP AN.docx" if with_ans else "KIEM TRA CUOI KY 1 - TOAN 8.docx"
    out = os.path.join(OUT_DIR, fname)
    doc.save(out)
    print("Saved:", out)
    return out

if __name__ == '__main__':
    files = [
        build_toan6(False), build_toan6(True),
        build_toan7(False), build_toan7(True),
        build_toan8(False), build_toan8(True),
    ]
    print("ALL 6 DOCX FILES BUILT!")
