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

FIG_DIR = os.path.abspath(r'TROLYTHIEN\TEMP\14.12\dp_figs')
OUT_DIR = os.path.abspath(r'TROLYTHIEN\4_DUYET_DE\Ket_qua\14.12\DE DU PHONG')
os.makedirs(OUT_DIR, exist_ok=True)

def fig(name):
    return os.path.join(FIG_DIR, name)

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
    bc = bt.rows[0].cells[0]; bc.width = Cm(4.8)
    set_cell_margins(bc, 35, 35, 60, 60)
    bp = bc.paragraphs[0]; bp.alignment = WD_ALIGN_PARAGRAPH.CENTER; bp.paragraph_format.space_after = Pt(0)
    add_rich(bp, "**ĐỀ DỰ PHÒNG**", size=13)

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

def add_hdc_section(doc, grade, mcqs, tl_rows, gv_names):
    doc.add_page_break()
    add_p(doc, f"**HƯỚNG DẪN CHẤM ĐỀ KIỂM TRA CUỐI HỌC KỲ 1 — MÔN TOÁN {grade}**", size=12, align=WD_ALIGN_PARAGRAPH.CENTER, sa=2)
    add_p(doc, "*Năm học: 2026 - 2027 — Đề dự phòng*", size=11, align=WD_ALIGN_PARAGRAPH.CENTER, sa=5)

    add_p(doc, "**I. PHẦN TRẮC NGHIỆM (3,0 điểm — Mỗi câu đúng được 0,25 điểm)**", size=10.8, sa=2)
    mt = doc.add_table(rows=2, cols=13)
    mt.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_borders_grid(mt, "000000", "4")
    mt.rows[0].cells[0].paragraphs[0].add_run("Câu").bold = True
    mt.rows[1].cells[0].paragraphs[0].add_run("Đáp án").bold = True
    for i in range(13):
        for r in (0, 1):
            cell = mt.rows[r].cells[i]
            cell.width = Cm(1.9 if i == 0 else 1.30)
            set_cell_margins(cell, 22, 22, 18, 18)
            if r == 0: set_cell_bg(cell, "EBF5FB")
            p = cell.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(0)
            if i > 0:
                add_rich(p, f"**{i}**" if r == 0 else f"**{mcqs[i-1]}**", size=10.2)
            else:
                for run in p.runs: run.font.name = "Times New Roman"; run.font.size = Pt(10.2)

    add_p(doc, "**II. PHẦN TỰ LUẬN (7,0 điểm)**", size=10.8, sb=5, sa=2)
    ht = doc.add_table(rows=1 + len(tl_rows), cols=3)
    ht.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_borders_grid(ht, "000000", "4")
    hdrs = [("Bài / Ý", 2.2), ("Nội dung đáp án chi tiết", 14.5), ("Điểm", 1.8)]
    for ci, (h, w) in enumerate(hdrs):
        c = ht.rows[0].cells[ci]; c.width = Cm(w); set_cell_bg(c, "EBF5FB"); set_cell_margins(c, 25, 25, 45, 45)
        p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(0)
        add_rich(p, f"**{h}**", size=10.2)
    for ri, (lbl, lines, pts, pic_opt) in enumerate(tl_rows, start=1):
        c0, c1, c2 = ht.rows[ri].cells
        c0.width = Cm(2.2); c1.width = Cm(13.5); c2.width = Cm(1.8)
        for c in (c0, c1, c2):
            set_cell_margins(c, 20, 20, 45, 45); c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p0 = c0.paragraphs[0]; p0.alignment = WD_ALIGN_PARAGRAPH.CENTER; p0.paragraph_format.space_after = Pt(0)
        add_rich(p0, f"**{lbl}**", size=10.2)
        for idx, ln in enumerate(lines):
            p1 = c1.paragraphs[0] if idx == 0 else c1.add_paragraph()
            p1.alignment = WD_ALIGN_PARAGRAPH.LEFT; p1.paragraph_format.space_after = Pt(1.5); p1.paragraph_format.line_spacing = 1.04
            add_rich(p1, ln, size=10.2)
        if pic_opt:
            pp = c1.add_paragraph(); pp.alignment = WD_ALIGN_PARAGRAPH.CENTER; pp.paragraph_format.space_after = Pt(0)
            pp.add_run().add_picture(pic_opt, width=Cm(6.0))
        p2 = c2.paragraphs[0]; p2.alignment = WD_ALIGN_PARAGRAPH.CENTER; p2.paragraph_format.space_after = Pt(0)
        add_rich(p2, pts, size=10.2)

    add_p(doc, "*Lưu ý chung: Học sinh trình bày theo cách khác nhưng lập luận chặt chẽ, kết quả chính xác vẫn đạt điểm tối đa tương ứng từng phần.*", size=10, sb=3, sa=5)
    st = doc.add_table(rows=1, cols=3); st.alignment = WD_TABLE_ALIGNMENT.CENTER; set_borders_none(st)
    for ci, txt in enumerate(["**DUYỆT CỦA BGH**", "**TỔ TRƯỞNG CHUYÊN MÔN**\n\n\n**Hoàng Tấn Thiên**", f"**GIÁO VIÊN RA ĐỀ**\n\n\n**{gv_names}**"]):
        c = st.rows[0].cells[ci]; c.width = Cm(5.83)
        p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(0)
        add_rich(p, txt, size=10.2)

# ==============================================================================
# 1. TOAN 6 DU PHONG
# ==============================================================================
def build_t6(with_ans=False):
    doc = new_exam_doc(6)
    add_p(doc, "**I. PHẦN TRẮC NGHIỆM (3,0 điểm)** *Khoanh tròn chữ cái đứng trước câu trả lời đúng nhất:*", size=13, sb=1.5, sa=0.8)

    add_p(doc, "**Câu 1.** Cho tập hợp $K = \\{4;\\; 7;\\; 10;\\; 13;\\; 16\\}$. Khẳng định nào sau đây là đúng?", sa=1)
    add_opts_row(doc, ["A. $12 \\in K$.", "B. $7 \\notin K$.", "C. $10 \\in K$.", "D. $16 \\notin K$."])

    add_p(doc, "**Câu 2.** Tập hợp các ước nguyên của $23$ là:", sa=1)
    add_opts_row(doc, ["A. $\\{-23;\\; -1;\\; 1;\\; 23\\}$.", "B. $\\{-1;\\; -23\\}$.", "C. $\\{1;\\; 23\\}$.", "D. $\\{0;\\; 23;\\; 46;\\; \\dots\\}$."])

    add_p(doc, "**Câu 3.** Trong các số sau, số chia hết cho cả $2$ và $5$ là:", sa=1)
    add_opts_row(doc, ["A. $235$.", "B. $412$.", "C. $804$.", "D. $670$."])

    add_p(doc, "**Câu 4.** Số đối của $34$ là:", sa=1)
    add_opts_row(doc, ["A. $43$.", "B. $-34$.", "C. $34$.", "D. $-43$."])

    add_p(doc, "**Câu 5.** Số liền sau của số nguyên $-19$ là:", sa=1)
    add_opts_row(doc, ["A. $-20$.", "B. $-18$.", "C. $18$.", "D. $20$."])

    add_p(doc, "**Câu 6.** Kết quả sắp xếp các số nguyên $-8;\\; 3;\\; 0;\\; -14$ theo thứ tự giảm dần là:", sa=1)
    add_opts_row(doc, ["A. $-14;\\; -8;\\; 0;\\; 3$.", "B. $-8;\\; -14;\\; 0;\\; 3$.", "C. $3;\\; 0;\\; -14;\\; -8$.", "D. $3;\\; 0;\\; -8;\\; -14$."], cols=2)

    add_p(doc, "**Câu 7.** Quan sát bốn hình vẽ sau, hình **không** có tâm đối xứng là:", sa=1)
    add_center_pic(doc, fig('t6dp_image1.png'), 14.8)
    add_opts_row(doc, ["A. H1.", "B. H2.", "C. H3.", "D. H4."])

    add_p(doc, "**Câu 8.** Trong các hình vẽ dưới đây, hình có dạng tam giác đều là:", sa=1)
    add_center_pic(doc, fig('t6dp_image2.png'), 14.8)
    add_opts_row(doc, ["A. Hình 4.", "B. Hình 2.", "C. Hình 3.", "D. Hình 1."])

    add_p(doc, "**Câu 9.** Trong các chữ cái in hoa sau (viết theo nét chuẩn đối xứng), chữ cái có trục đối xứng là:", sa=1)
    add_opts_row(doc, ["A. Chữ H.", "B. Chữ N.", "C. Chữ S.", "D. Chữ Z."])

    add_p(doc, "**Câu 10.** Phân tích số $140$ ra thừa số nguyên tố ta được kết quả là:", sa=1)
    add_opts_row(doc, ["A. $2 \\cdot 5 \\cdot 14$.", "B. $2^2 \\cdot 5 \\cdot 7$.", "C. $2^3 \\cdot 5 \\cdot 7$.", "D. $4 \\cdot 5 \\cdot 7$."])

    add_p(doc, "**Câu 11.** Một tấm bảng hình bình hành có độ dài một cạnh là $15\\text{ cm}$ và chiều cao tương ứng là $8\\text{ cm}$. Diện tích tấm bảng là:", sa=1)
    add_opts_row(doc, ["A. $46\\text{ cm}^2$.", "B. $60\\text{ cm}^2$.", "C. $120\\text{ cm}$.", "D. $120\\text{ cm}^2$."])

    add_p(doc, "**Câu 12.** Một tàu ngầm đang ở độ sâu $-30\\text{ m}$ (so với mực nước biển). Sau đó tàu lặn thêm xuống $15\\text{ m}$ nữa. Khi đó tàu ngầm đang ở độ cao bao nhiêu so với mực nước biển?", sa=1)
    add_opts_row(doc, ["A. $-15\\text{ m}$.", "B. $15\\text{ m}$.", "C. $-45\\text{ m}$.", "D. $45\\text{ m}$."])

    add_p(doc, "**II. PHẦN TỰ LUẬN (7,0 điểm)**", sb=1.5, sa=0.8)
    add_p(doc, "**Bài 1. (1,5 điểm)**", sa=1)
    add_p(doc, "a) Viết tập hợp $M = \\{x \\in \\mathbb{N}^* \\mid x < 7\\}$ bằng cách liệt kê các phần tử.", sa=1)
    add_p(doc, "b) Sắp xếp các số nguyên sau theo thứ tự giảm dần: $-34;\\; 15;\\; 0;\\; -9;\\; 21;\\; -62$.", sa=1)
    add_p(doc, "c) Tìm số đối của các số nguyên sau: $-49$ và $73$.", sa=0.8)

    add_p(doc, "**Bài 2. (2,0 điểm)**", sa=1)
    add_p(doc, "a) Tính hợp lí: $(-64) \\cdot 28 - 64 \\cdot 72 + 400$.", sa=1)
    add_p(doc, "b) Thực hiện phép tính: $3^6 : 3^4 + 2^4 \\cdot [38 - (9 - 3)^2] - 2027^0$.", sa=1)
    add_p(doc, "c) Quan sát bốn hình vẽ sau, hãy cho biết hình nào có trục đối xứng, hình nào có tâm đối xứng?", sa=1)
    add_center_pic(doc, fig('t6dp_image3.png'), 14.8)
    add_p(doc, "d) Viết tập hợp $P$ gồm các số nguyên $x$ thỏa mãn $-3 \\le x < 3$ bằng cách liệt kê các phần tử, rồi tính tổng tất cả các phần tử của tập hợp $P$.", sa=0.8)

    add_p(doc, "**Bài 3. (1,0 điểm)** Chi đội lớp 6A chuẩn bị $84$ quyển vở, $60$ cây bút bi và $36$ chiếc thước kẻ để chia đều thành các phần quà tặng học sinh có hoàn cảnh khó khăn sao cho số vở, bút bi và thước kẻ ở mỗi phần quà là như nhau. Hỏi có thể chia được nhiều nhất bao nhiêu phần quà? Khi đó mỗi phần quà có bao nhiêu quyển vở, cây bút bi và chiếc thước kẻ?", sa=0.8)

    add_text_with_right_pic(doc, [
        "**Bài 4. (1,5 điểm)** Một khu vườn hình thang cân $ABCD$ có đáy nhỏ $AB = 12\\text{ m}$, đáy lớn $CD = 24\\text{ m}$, chiều cao $AH = 8\\text{ m}$ và hai cạnh bên $AD = BC = 10\\text{ m}$ (như hình vẽ). Bên trong khu vườn, người ta đào một ao cá hình vuông $EFGK$ có cạnh $5\\text{ m}$, phần đất còn lại dùng để trồng rau.",
        "a) Tính chu vi và diện tích khu vườn hình thang cân $ABCD$.",
        "b) Tính diện tích ao cá hình vuông $EFGK$ và diện tích phần đất trồng rau.",
        "c) Người ta làm hàng rào bao quanh khu vườn với chi phí $150\\,000$ đồng/$\\text{m}$ và chi phí mua giống rau là $20\\,000$ đồng/$\\text{m}^2$. Tính tổng số tiền cần chi trả."
    ], fig('t6dp_image4.png'), pic_w_cm=7.0, size=13)

    add_p(doc, "**Bài 5. (1,0 điểm)** Tại một xưởng thủ công mĩ nghệ, quy định tính tiền công: mỗi sản phẩm đạt chuẩn được tính $+25\\,000$ đồng, mỗi sản phẩm bị lỗi bị trừ $15\\,000$ đồng (tính $-15\\,000$ đồng).", sb=1.5, sa=1)
    add_p(doc, "a) Tuần qua cô Hoa làm được $40$ sản phẩm đạt chuẩn và $4$ sản phẩm bị lỗi. Tính số tiền công tuần qua cô Hoa nhận được.", sa=1)
    add_p(doc, "b) Trong cả tháng, anh Nam làm tổng cộng $120$ sản phẩm và thực lĩnh $2\\,400\\,000$ đồng tiền công. Hỏi anh Nam đã làm được bao nhiêu sản phẩm đạt chuẩn và bao nhiêu sản phẩm bị lỗi?", sa=0.8)

    add_p(doc, "**--Hết--**", size=13, align=WD_ALIGN_PARAGRAPH.CENTER, sa=0)

    if with_ans:
        add_hdc_section(doc, 6, ['C','A','D','B','B','D','C','A','A','B','D','C'], [
            ("Bài 1a\n(0,5đ)", ["$M = \\{1;\\; 2;\\; 3;\\; 4;\\; 5;\\; 6\\}$."], "0,50", None),
            ("Bài 1b\n(0,5đ)", ["Sắp xếp theo thứ tự giảm dần: $21;\\; 15;\\; 0;\\; -9;\\; -34;\\; -62$."], "0,50", None),
            ("Bài 1c\n(0,5đ)", ["Số đối của $-49$ là $49$ (0,25đ); số đối của $73$ là $-73$ (0,25đ)."], "0,50", None),
            ("Bài 2a\n(0,5đ)", ["$(-64)\\cdot 28 - 64\\cdot 72 + 400 = (-64)\\cdot(28 + 72) + 400 = -6400 + 400 = -6000$."], "0,50", None),
            ("Bài 2b\n(0,5đ)", ["$3^2 + 16\\cdot[38 - 6^2] - 1 = 9 + 16\\cdot 2 - 1 = 9 + 32 - 1 = 40$."], "0,50", None),
            ("Bài 2c\n(0,5đ)", ["Trục đối xứng: Hình 1, Hình 2, Hình 3. Tâm đối xứng: Hình 2, Hình 3, Hình 4. *(Đúng 3–4 hình: 0,25đ)*."], "0,50", None),
            ("Bài 2d\n(0,5đ)", ["$P = \\{-3;\\; -2;\\; -1;\\; 0;\\; 1;\\; 2\\}$ (0,25đ). Tổng các phần tử: $(-3) + [(-2)+2] + [(-1)+1] + 0 = -3$ (0,25đ)."], "0,50", None),
            ("Bài 3\n(1,0đ)", [
                "Gọi số phần quà nhiều nhất là $x$ ($x \\in \\mathbb{N}^*$). Ta có $x = \\text{ƯCLN}(84, 60, 36)$ (0,25đ).",
                "$84 = 2^2\\cdot 3\\cdot 7;\\; 60 = 2^2\\cdot 3\\cdot 5;\\; 36 = 2^2\\cdot 3^2 \\Rightarrow x = 2^2\\cdot 3 = 12$ phần quà (0,5đ).",
                "Mỗi phần có: $84:12 = 7$ vở; $60:12 = 5$ bút bi; $36:12 = 3$ thước kẻ (0,25đ)."
            ], "1,00", None),
            ("Bài 4a\n(0,5đ)", ["Chu vi: $12 + 24 + 10 + 10 = 56\\;(\\text{m})$ (0,25đ). Diện tích: $\\frac{(12+24)\\cdot 8}{2} = 144\\;(\\text{m}^2)$ (0,25đ)."], "0,50", None),
            ("Bài 4b\n(0,5đ)", ["Diện tích ao cá: $5^2 = 25\\;(\\text{m}^2)$ (0,25đ). Diện tích trồng rau: $144 - 25 = 119\\;(\\text{m}^2)$ (0,25đ)."], "0,50", None),
            ("Bài 4c\n(0,5đ)", ["Tiền rào: $56\\cdot 150\\,000 = 8\\,400\\,000$ đ; tiền giống rau: $119\\cdot 20\\,000 = 2\\,380\\,000$ đ (0,25đ).", "Tổng số tiền: $8\\,400\\,000 + 2\\,380\\,000 = 10\\,780\\,000$ đồng (0,25đ)."], "0,50", None),
            ("Bài 5a\n(0,25đ)", ["Tiền công cô Hoa: $40\\cdot 25\\,000 + 4\\cdot(-15\\,000) = 1\\,000\\,000 - 60\\,000 = 940\\,000$ (đồng)."], "0,25", None),
            ("Bài 5b\n(0,75đ)", [
                "Giả sử cả $120$ SP đều đạt chuẩn: $120\\cdot 25\\,000 = 3\\,000\\,000$ đ; chênh lệch: $600\\,000$ đ (0,25đ).",
                "Mỗi SP lỗi giảm: $25\\,000 - (-15\\,000) = 40\\,000$ đ (0,25đ).",
                "Số SP lỗi: $600\\,000 : 40\\,000 = 15$; số SP đạt chuẩn: $120 - 15 = 105$ sản phẩm (0,25đ)."
            ], "0,75", None),
        ], "Nguyễn Thị Thảo")

    fname = "KIEM TRA CUOI KY 1 - TOAN 6 - DU PHONG - CO DAP AN.docx" if with_ans else "KIEM TRA CUOI KY 1 - TOAN 6 - DU PHONG.docx"
    out = os.path.join(OUT_DIR, fname)
    doc.save(out); print("Saved:", out)

# ==============================================================================
# 2. TOAN 7 DU PHONG (100% OMML + FIXED BAI 3c = 22,(2)%)
# ==============================================================================
def build_t7(with_ans=False):
    doc = new_exam_doc(7)
    add_p(doc, "**I. PHẦN TRẮC NGHIỆM (3,0 điểm)** *Chọn chữ cái đứng trước câu trả lời đúng rồi ghi vào giấy làm bài:*", size=13, sb=1.5, sa=0.8)

    add_p(doc, "**Câu 1.** Trong các số sau, số nào **không** là số hữu tỉ?", sa=1)
    add_opts_row(doc, ["A. $25{,}4$.", "B. $\\frac{5}{7}$.", "C. $\\sqrt{11}$.", "D. $-21$."])

    add_p(doc, "**Câu 2.** Số đối của số $-7{,}5$ là:", sa=1)
    add_opts_row(doc, ["A. $-7{,}5$.", "B. $7{,}5$.", "C. $\\frac{-1}{7{,}5}$.", "D. $\\frac{1}{7{,}5}$."])

    add_p(doc, "**Câu 3.** Căn bậc hai số học của $25$ là:", sa=1)
    add_opts_row(doc, ["A. $50$.", "B. $-50$.", "C. $-5$.", "D. $5$."])

    add_p(doc, "**Câu 4.** Trong các số sau, số nào là số thập phân hữu hạn?", sa=1)
    add_opts_row(doc, ["A. $\\sqrt{26}$.", "B. $0,(023)$.", "C. $3{,}2325\\dots$", "D. $7{,}25$."])

    add_p(doc, "**Câu 5.** Tập hợp các số thực được kí hiệu là:", sa=1)
    add_opts_row(doc, ["A. $\\mathbb{Z}$.", "B. $\\mathbb{R}$.", "C. $\\mathbb{I}$.", "D. $\\mathbb{Q}$."])

    add_p(doc, "**Câu 6.** Khẳng định nào sau đây là **sai**?", sa=1)
    add_opts_row(doc, ["A. $\\sqrt{9} < -3$.", "B. $\\sqrt{5} < \\sqrt{7}$.", "C. $\\sqrt{1} > 0$.", "D. $-\\sqrt{1} < 0$."])

    add_p(doc, "**Câu 7.** Quan sát hình vẽ sau. Góc $O_1$ và góc $O_2$ là hai góc:", sa=1)
    add_center_pic(doc, fig('t7dp_c7.png'), 6.8)
    add_opts_row(doc, ["A. kề bù.", "B. so le trong.", "C. kề nhau.", "D. đối đỉnh."])

    add_p(doc, "**Câu 8.** Cho điểm $M$ nằm ngoài đường thẳng $b$. Có bao nhiêu đường thẳng đi qua điểm $M$ và song song với đường thẳng $b$?", sa=1)
    add_opts_row(doc, ["A. $1$.", "B. $2$.", "C. $3$.", "D. vô số."])

    add_p(doc, "**Câu 9.** Cho hai tam giác $\\Delta ABC$ và $\\Delta MNP$ có $AB = MN$, $AC = MP$, $BC = NP$. Nhận xét nào sau đây đúng?", sa=1)
    add_opts_row(doc, ["A. $\\Delta ABC = \\Delta PNM$.", "B. $\\Delta ACB = \\Delta MNP$.", "C. $\\Delta ABC = \\Delta MNP$.", "D. $\\Delta ABC = \\Delta MPN$."])

    add_p(doc, "**Câu 10.** Đường thẳng $b$ là đường trung trực của đoạn thẳng $MN$ khi:", sa=1)
    add_opts_row(doc, [
        "A. đường thẳng $b$ cắt đoạn thẳng $MN$.",
        "B. đường thẳng $b$ vuông góc với đoạn thẳng $MN$.",
        "C. đường thẳng $b$ vuông góc với $MN$ tại trung điểm của $MN$.",
        "D. đường thẳng $b$ đi qua trung điểm của đoạn thẳng $MN$."
    ], cols=2, size=13)

    add_p(doc, "**Câu 11.** Bảng số liệu sau cho biết tỉ lệ các loại sách ở một thư viện trường học. Hỏi loại sách nào có nhiều nhất?", sa=1)
    t11 = doc.add_table(rows=2, cols=5); t11.alignment = WD_TABLE_ALIGNMENT.CENTER; set_borders_grid(t11, "000000", "4")
    r11 = [["**Loại sách**", "Sách giáo khoa", "Sách tham khảo", "Sách khác", "Sách truyện"],
           ["**Tỉ lệ**", "$45\\%$", "$28\\%$", "$12\\%$", "$15\\%$"]]
    for ri in (0, 1):
        for ci in range(5):
            c = t11.rows[ri].cells[ci]; c.width = Cm(3.7); set_cell_margins(c, 14, 14, 22, 22)
            p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(0)
            add_rich(p, r11[ri][ci], size=13)
    add_opts_row(doc, ["A. Sách tham khảo.", "B. Sách truyện.", "C. Sách giáo khoa.", "D. Sách khác."])

    add_text_with_right_pic(doc, [
        "**Câu 12.** Biểu đồ bên thể hiện tỉ lệ loại kem bán được trong một ngày của một cửa hàng. Hãy cho biết tỉ lệ kem trà xanh bán được chiếm bao nhiêu phần trăm?",
        "**A.** $50\\%$.        **B.** $11\\%$.        **C.** $25\\%$.        **D.** $8\\%$."
    ], fig('t7dp_c12.png'), pic_w_cm=7.5, size=13)

    add_p(doc, "**II. PHẦN TỰ LUẬN (7,0 điểm)**", sb=1.5, sa=0.8)
    add_p(doc, "**Bài 1. (1,5 điểm)** Thực hiện các phép tính:", sa=1)
    add_opts_row(doc, ["a) $\\frac{-15}{17} \\cdot \\frac{5}{13} + \\frac{-15}{17} \\cdot \\frac{8}{13}$", "b) $\\sqrt{\\frac{36}{25}} - \\left|\\frac{2}{5}\\right|$"], cols=2, size=13)

    add_p(doc, "**Bài 2. (1,0 điểm)** Bìa trước của sách giáo khoa *Toán 7, tập một* có dạng hình chữ nhật dài $23{,}8\\text{ cm}$ và rộng $17\\text{ cm}$. Diện tích bìa trước được tính bằng $23{,}8 \\cdot 17\\;(\\text{cm}^2)$. Hãy tính diện tích bìa trước và làm tròn kết quả với độ chính xác $d = 0{,}5$.", sa=0.8)

    add_p(doc, "**Bài 3. (1,5 điểm)** Kết quả tìm hiểu về khả năng tự nấu ăn của các bạn lớp 7A được cho bởi bảng sau:", sa=1)
    t3 = doc.add_table(rows=2, cols=5); t3.alignment = WD_TABLE_ALIGNMENT.CENTER; set_borders_grid(t3, "000000", "4")
    r3 = [["**Khả năng tự nấu ăn**", "Không đạt", "Đạt", "Khá", "Tốt"],
          ["**Số bạn nam tự đánh giá**", "$3$", "$6$", "$5$", "$4$"]]
    for ri in (0, 1):
        for ci in range(5):
            c = t3.rows[ri].cells[ci]; c.width = Cm(5.7 if ci == 0 else 3.2); set_cell_margins(c, 14, 14, 22, 22)
            p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(0)
            add_rich(p, r3[ri][ci], size=13)
    add_p(doc, "a) Trong hai dãy dữ liệu trên, dãy nào là dãy số liệu?", sb=1, sa=1)
    add_p(doc, "b) Dữ liệu trên có đại diện cho khả năng tự nấu ăn của các bạn lớp 7A được không? Tại sao?", sa=1)
    add_p(doc, "c) Số lượng bạn nam nấu ăn **Tốt** chiếm tỉ lệ bao nhiêu phần trăm so với số bạn học sinh nam của lớp 7A?", sa=0.8)

    add_text_with_right_pic(doc, [
        "**Bài 4. (1,0 điểm)**",
        "a) Điền vào chỗ (...) để hoàn thành định lí sau: “Hai góc kề bù thì có tổng số đo...”",
        "b) Cho hình vẽ bên, biết $\\widehat{nOt} = 60^\\circ$. Khi đó, số đo của $\\widehat{mOt}$ là bao nhiêu? Vì sao?"
    ], fig('t7dp_b4b.png'), pic_w_cm=6.8, size=13)

    add_p(doc, "**Bài 5. (1,5 điểm)** Cho $\\Delta MNP$ vuông tại $M$, tia phân giác của $\\widehat{MNP}$ cắt cạnh $MP$ tại $I$ ($I \\in MP$). Từ $I$ kẻ $IK \\perp NP$ ($K \\in NP$).", sb=1.5, sa=1)
    add_p(doc, "a) Chứng minh rằng $\\Delta MNI = \\Delta KNI$.       b) Gọi $D$ là giao điểm của hai đường thẳng $NM$ và $KI$. Chứng minh rằng $MD = KP$.", sa=0.8)

    add_p(doc, "**Bài 6. (0,5 điểm)** Bác Minh gửi tiết kiệm $80$ triệu đồng tại một ngân hàng với kỳ hạn $1$ năm, lãi suất $6{,}5\\%$/năm và nhận lãi vào cuối kỳ. Khi đến kỳ hạn $1$ năm, bác rút ra $\\frac{1}{3}$ tổng số tiền (kể cả gốc lẫn lãi) để mua sắm đồ dùng cho gia đình. Hỏi sau khi rút, bác Minh còn bao nhiêu tiền trong ngân hàng?", sa=0.8)

    add_p(doc, "**--Hết--**", size=13, align=WD_ALIGN_PARAGRAPH.CENTER, sa=0)

    if with_ans:
        add_hdc_section(doc, 7, ['C','B','D','D','B','A','D','A','C','C','C','B'], [
            ("Bài 1\n(1,5đ)", [
                "a) $\\frac{-15}{17}\\cdot\\left(\\frac{5}{13} + \\frac{8}{13}\\right) = \\frac{-15}{17}\\cdot 1 = \\frac{-15}{17}$ (0,75đ).",
                "b) $\\sqrt{\\frac{36}{25}} - \\left|\\frac{2}{5}\\right| = \\frac{6}{5} - \\frac{2}{5} = \\frac{4}{5}$ (0,75đ)."
            ], "1,50", None),
            ("Bài 2\n(1,0đ)", [
                "Diện tích bìa trước SGK: $23{,}8 \\cdot 17 = 404{,}6\\;(\\text{cm}^2)$ (0,5đ).",
                "Làm tròn với độ chính xác $d = 0{,}5$ là $404{,}6 \\approx 405\\;(\\text{cm}^2)$ (0,5đ)."
            ], "1,00", None),
            ("Bài 3\n(1,5đ)", [
                "a) Dãy số liệu: Số bạn nam tự đánh giá nấu ăn: $3;\\; 6;\\; 5;\\; 4$ (0,5đ).",
                "b) Không đại diện cho cả lớp 7A vì chỉ khảo sát các bạn nam, thiếu dữ liệu các bạn nữ (0,5đ).",
                "c) Tỉ lệ bạn nam nấu ăn **Tốt** so với số bạn nam lớp 7A: $\\frac{4 \\cdot 100}{18} = 22,(2)\\%$ (0,5đ)."
            ], "1,50", None),
            ("Bài 4\n(1,0đ)", [
                "a) Điền vào chỗ trống: **bằng $180^\\circ$** (0,5đ).",
                "b) Vì $\\widehat{nOt}$ và $\\widehat{mOt}$ kề bù nên $\\widehat{mOt} + \\widehat{nOt} = 180^\\circ \\Rightarrow \\widehat{mOt} = 180^\\circ - 60^\\circ = 120^\\circ$ (0,5đ)."
            ], "1,00", None),
            ("Bài 5\n(1,5đ)", [
                "Vẽ hình đúng đến câu a (0,25đ).",
                "a) Xét $\\Delta MNI$ và $\\Delta KNI$: $\\widehat{NMI} = \\widehat{NKI} = 90^\\circ$; $\\widehat{MNI} = \\widehat{KNI}$ (gt); $NI$ chung $\\Rightarrow \\Delta MNI = \\Delta KNI$ (ch – gn) (0,75đ).",
                "b) Suy ra $MI = IK$. Xét $\\Delta MID$ và $\\Delta KIP$: $\\widehat{IMD} = \\widehat{IKP} = 90^\\circ$, $MI = IK$, $\\widehat{MID} = \\widehat{KIP}$ (đối đỉnh) $\\Rightarrow \\Delta MID = \\Delta KIP$ (g.c.g) $\\Rightarrow MD = KP$ (0,5đ)."
            ], "1,50", fig('t7dp_b5_hdc.png')),
            ("Bài 6\n(0,5đ)", [
                "Tiền lãi: $80 \\cdot 6{,}5\\% = 5{,}2$ (triệu đồng); tổng gốc và lãi: $80 + 5{,}2 = 85{,}2$ (triệu đồng) (0,25đ).",
                "Tiền rút ra: $85{,}2 \\cdot \\frac{1}{3} = 28{,}4$ (triệu đồng). Còn lại: $85{,}2 - 28{,}4 = 56{,}8$ (triệu đồng) (0,25đ)."
            ], "0,50", None),
        ], "Hoàng Xuân Ánh – Lê Thị Bình")

    fname = "KIEM TRA CUOI KY 1 - TOAN 7 - DU PHONG - CO DAP AN.docx" if with_ans else "KIEM TRA CUOI KY 1 - TOAN 7 - DU PHONG.docx"
    out = os.path.join(OUT_DIR, fname)
    doc.save(out); print("Saved:", out)

# ==============================================================================
# 3. TOAN 8 DU PHONG (100% OMML)
# ==============================================================================
def build_t8(with_ans=False):
    doc = new_exam_doc(8)
    add_p(doc, "**I. PHẦN TRẮC NGHIỆM (3,0 điểm)** *Hãy chọn đáp án đúng nhất:*", size=13, sb=1.5, sa=0.8)

    add_p(doc, "**Câu 1.** Giá trị của đa thức $A = 2x^2y - xy^2$ tại $x = 2;\\; y = -1$ là:", sa=1)
    add_opts_row(doc, ["A. $-10$.", "B. $6$.", "C. $10$.", "D. $-6$."])

    add_p(doc, "**Câu 2.** Trong các biểu thức đại số sau, biểu thức nào **không phải** là đơn thức?", sa=1)
    add_opts_row(doc, ["A. $-4xy^2$.", "B. $5x - 2y$.", "C. $-7$.", "D. $y^3$."])

    add_p(doc, "**Câu 3.** Đơn thức nào sau đây đồng dạng với đơn thức $4x^3y^2$?", sa=1)
    add_opts_row(doc, ["A. $4x^2y^3$.", "B. $-2x^3y^2z$.", "C. $5x^3y$.", "D. $-\\frac{1}{2}x^3y^2$."])

    add_p(doc, "**Câu 4.** Đẳng thức nào trong các đẳng thức sau là hằng đẳng thức bình phương của một tổng?", sa=1)
    add_opts_row(doc, [
        "A. $(A - B)^2 = A^2 - 2AB + B^2$.",
        "B. $(A + B)^2 = A^2 + 2AB + B^2$.",
        "C. $A^2 - B^2 = (A - B)(A + B)$.",
        "D. $(A + B)^3 = A^3 + 3A^2B + 3AB^2 + B^3$."
    ], cols=2, size=13)

    add_p(doc, "**Câu 5.** Đa thức $x^4 - 3x^2y + 6xy - y^3 + 2$ có bao nhiêu hạng tử?", sa=1)
    add_opts_row(doc, ["A. $2$.", "B. $3$.", "C. $4$.", "D. $5$."])

    add_p(doc, "**Câu 6.** Cho các hình vẽ dưới đây. Đoạn thẳng $EF$ là đường trung bình của $\\Delta MNP$ trong hình vẽ nào?", sa=1)
    add_center_pic(doc, fig('t8dp_image1.png'), 15.8)
    add_opts_row(doc, ["A. Hình 1.", "B. Hình 2.", "C. Hình 3.", "D. Hình 4."])

    add_text_with_right_pic(doc, [
        "**Câu 7.** Cho hình vẽ bên, biết $MN \\parallel BC$. Tỉ số $\\frac{AM}{MB}$ bằng:",
        "**A.** $\\frac{AN}{AC}$.        **B.** $\\frac{NC}{AN}$.        **C.** $\\frac{AN}{NC}$.        **D.** $\\frac{MB}{AB}$."
    ], fig('t8dp_image2.png'), pic_w_cm=5.4, size=13)

    add_p(doc, "**Câu 8.** Trong các khẳng định sau, khẳng định nào là **sai**?", sa=1)
    add_opts_row(doc, [
        "A. Hình thoi có bốn cạnh bằng nhau.",
        "B. Hình thoi có hai đường chéo vuông góc với nhau.",
        "C. Hình thoi có hai đường chéo cắt nhau tại trung điểm mỗi đường.",
        "D. Hình thoi có hai đường chéo bằng nhau."
    ], cols=2, size=13)

    add_p(doc, "**Câu 9.** Hình chữ nhật cần thêm yếu tố nào để trở thành hình vuông?", sa=1)
    add_opts_row(doc, ["A. Hai đường chéo bằng nhau.", "B. Hai đường chéo vuông góc với nhau.", "C. Các cạnh đối bằng nhau.", "D. Bốn góc vuông."], cols=2, size=13)

    add_p(doc, "**Câu 10.** Trong các dãy dữ liệu sau đây, dữ liệu nào là số liệu liên tục?", sa=1)
    add_opts_row(doc, [
        "A. Chiều cao (tính bằng cm) của các học sinh lớp 8B.",
        "B. Tên các câu lạc bộ ngoại khóa của trường THCS.",
        "C. Tên các môn thể thao được học sinh lớp 8B yêu thích.",
        "D. Số học sinh đạt danh hiệu Học sinh Giỏi mỗi lớp khối 8."
    ], cols=2, size=13)

    add_p(doc, "**Câu 11.** Trong các trường hợp sau, trường hợp nào là thu thập dữ liệu gián tiếp?", sa=1)
    add_opts_row(doc, [
        "A. Phỏng vấn trực tiếp học sinh về thời gian tự học.",
        "B. Phát phiếu khảo sát ý kiến phụ huynh về bữa ăn bán trú.",
        "C. Tra cứu số liệu dân số trên trang web Tổng cục Thống kê.",
        "D. Cân trực tiếp khối lượng các quả cam trong sọt hàng."
    ], cols=2, size=13)

    add_p(doc, "**Câu 12.** Với câu hỏi *“Mỗi ngày bạn ngủ bao nhiêu giờ?”*, Minh ghi kết quả của 4 bạn: $7;\\; 8;\\; 7{,}5;\\; 30$. Giá trị không hợp lí là:", sa=1)
    add_opts_row(doc, ["A. $7$.", "B. $8$.", "C. $7{,}5$.", "D. $30$."])

    add_p(doc, "**II. PHẦN TỰ LUẬN (7,0 điểm)**", sb=1.5, sa=0.8)
    add_p(doc, "**Bài 1. (2,25 điểm)**", sa=1)
    add_p(doc, "a) Hãy điền vào chỗ trống để có hằng đẳng thức đúng: $A^2 + 2AB + B^2 = \\dots$", sa=1)
    add_p(doc, "b) Trong các biểu thức sau: $5xy^2;\\; 3x^2y - 4;\\; -7x^3;\\; \\frac{5x}{y}$, biểu thức nào là đơn thức?", sa=1)
    add_p(doc, "c) Thực hiện phép tính nhân: $2x^2y \\cdot (4xy - 5y^2)$.        d) Rút gọn biểu thức: $B = (x - 3)^2 + x(1 - x)$.", sa=0.8)

    add_p(doc, "**Bài 2. (1,25 điểm)** Phân tích các đa thức sau thành nhân tử:     a) $x^2 - 5x$         b) $x^2 - y^2 + 4x - 4y$.", sa=0.8)

    add_text_with_right_pic(doc, [
        "**Bài 3. (1,0 điểm)** Biểu đồ hình quạt tròn bên phải mô tả tỉ lệ phần trăm diện tích rừng theo các loại rừng ở một tỉnh.",
        "a) Loại rừng nào chiếm tỉ lệ lớn nhất trong tổng diện tích rừng của tỉnh đó?",
        "b) Tính diện tích rừng phòng hộ của tỉnh đó, biết rằng tổng diện tích rừng của tỉnh là $120\\,000\\text{ ha}$."
    ], fig('t8dp_image3.png'), pic_w_cm=7.4, size=13)

    add_text_with_right_pic(doc, [
        "**Bài 4. (2,0 điểm)**",
        "**4.1.** Tính độ dài $x$ trong hình vẽ bên.",
        "**4.2.** Cho tam giác nhọn $DEF$ có $DI$ là đường trung tuyến. Gọi $K$ là trung điểm của $DE$, trên tia đối của tia $KI$ lấy điểm $H$ sao cho $KH = KI$.",
        "a) Chứng minh $DIEH$ là hình bình hành.",
        "b) Tứ giác $DHIF$ là hình gì? Vì sao?"
    ], fig('t8dp_image4.png'), pic_w_cm=5.8, size=13)

    add_text_with_right_pic(doc, [
        "**Bài 5. (0,5 điểm)** Một sân chơi hình tam giác $ABC$ có cạnh $AB = 12\\text{ m}$, $AC = 18\\text{ m}$ và $BC = 25\\text{ m}$. Ở ba góc sân $A, B, C$ đặt các cột đèn số 1, 2 và 3. Ban quản lý kéo đường dây thẳng từ $A$ theo tia phân giác $\\widehat{BAC}$ cắt $BC$ tại $D$ để dựng cột đèn số 4 (như hình bên). Hỏi cột đèn số 4 cách cột đèn số 3 bao nhiêu mét?"
    ], fig('t8dp_image5.png'), pic_w_cm=6.6, size=13)

    add_p(doc, "**--Hết--**", size=13, align=WD_ALIGN_PARAGRAPH.CENTER, sb=1.5, sa=0)

    if with_ans:
        add_hdc_section(doc, 8, ['A','B','D','B','D','C','C','D','B','A','C','D'], [
            ("Bài 1\n(2,25đ)", [
                "a) $A^2 + 2AB + B^2 = (A + B)^2$ (0,5đ).",
                "b) Các đơn thức: $5xy^2$ và $-7x^3$ (0,5đ — đúng mỗi đơn thức 0,25đ).",
                "c) $2x^2y\\cdot(4xy - 5y^2) = 8x^3y^2 - 10x^2y^3$ (0,5đ).",
                "d) $B = x^2 - 6x + 9 + x - x^2 = -5x + 9$ (0,75đ)."
            ], "2,25", None),
            ("Bài 2\n(1,25đ)", [
                "a) $x^2 - 5x = x(x - 5)$ (0,5đ).",
                "b) $x^2 - y^2 + 4x - 4y = (x - y)(x + y) + 4(x - y) = (x - y)(x + y + 4)$ (0,75đ)."
            ], "1,25", None),
            ("Bài 3\n(1,0đ)", [
                "a) Loại rừng chiếm tỉ lệ lớn nhất: **Rừng sản xuất** ($54{,}2\\%$) (0,5đ).",
                "b) Diện tích rừng phòng hộ: $120\\,000 \\cdot 31{,}5\\% = 37\\,800\\;(\\text{ha})$ (0,5đ)."
            ], "1,00", None),
            ("Bài 4\n(2,0đ)", [
                "4.1. $P, Q$ là trung điểm $DE, DF \\Rightarrow PQ$ là đường trung bình $\\Delta DEF \\Rightarrow x = PQ = \\frac{1}{2}\\cdot 9 = 4{,}5\\;(\\text{cm})$ (0,5đ).",
                "4.2. Vẽ hình đúng đến câu a (0,25đ).",
                "a) Tứ giác $DIEH$ có hai đường chéo $DE, HI$ cắt nhau tại trung điểm $K$ mỗi đường $\\Rightarrow DIEH$ là hình bình hành (0,75đ).",
                "b) $DIEH$ là HBH $\\Rightarrow DH \\parallel IE$ và $DH = IE$. Mà $I$ là trung điểm $EF \\Rightarrow IF = IE \\Rightarrow DH \\parallel IF$ và $DH = IF \\Rightarrow DHIF$ là hình bình hành (0,5đ)."
            ], "2,00", None),
            ("Bài 5\n(0,5đ)", [
                "$AD$ là phân giác $\\widehat{BAC}$ trong $\\Delta ABC \\Rightarrow \\frac{DB}{DC} = \\frac{AB}{AC} = \\frac{12}{18} = \\frac{2}{3}$ (0,25đ).",
                "$\\frac{DB}{2} = \\frac{DC}{3} = \\frac{BC}{5} = \\frac{25}{5} = 5 \\Rightarrow DC = 15\\;(\\text{m})$. Vậy cột đèn số 4 cách cột đèn số 3 là $15\\text{ m}$ (0,25đ)."
            ], "0,50", None),
        ], "Lê Thị Bình – Trần Long Hải")

    fname = "KIEM TRA CUOI KY 1 - TOAN 8 - DU PHONG - CO DAP AN.docx" if with_ans else "KIEM TRA CUOI KY 1 - TOAN 8 - DU PHONG.docx"
    out = os.path.join(OUT_DIR, fname)
    doc.save(out); print("Saved:", out)

# ==============================================================================
# 4. TOAN 9 DU PHONG (100% OMML)
# ==============================================================================
def build_t9(with_ans=False):
    doc = new_exam_doc(9)
    add_p(doc, "**I. PHẦN TRẮC NGHIỆM (3,0 điểm)** *Khoanh tròn chữ cái đứng trước câu trả lời đúng nhất:*", size=13, sb=1.5, sa=0.8)

    add_p(doc, "**Câu 1.** Nghiệm của phương trình tích $(2x - 6)(x + 4) = 0$ là:", sa=1)
    add_opts_row(doc, ["A. $x = 3$ hoặc $x = 4$.", "B. $x = -3$ hoặc $x = -4$.", "C. $x = -3$ hoặc $x = 4$.", "D. $x = 3$ hoặc $x = -4$."], cols=2)

    add_p(doc, "**Câu 2.** Hệ phương trình nào sau đây là hệ hai phương trình bậc nhất hai ẩn?", sa=1)
    add_opts_row(doc, [
        "A. $\\begin{cases} x - 2y = 3 \\\\ 4x + y = -1 \\end{cases}$",
        "B. $\\begin{cases} x^2 + y = 2 \\\\ x - y = 1 \\end{cases}$",
        "C. $\\begin{cases} xy = 4 \\\\ x + y = 5 \\end{cases}$",
        "D. $\\begin{cases} \\frac{1}{x} + y = 2 \\\\ x - y = 0 \\end{cases}$"
    ], cols=4, size=13)

    add_p(doc, "**Câu 3.** Cặp số $(-1;\\; 3)$ là nghiệm của hệ phương trình nào sau đây?", sa=1)
    add_opts_row(doc, [
        "A. $\\begin{cases} x + y = 4 \\\\ x - y = -2 \\end{cases}$",
        "B. $\\begin{cases} x - y = 2 \\\\ 2x + y = 5 \\end{cases}$",
        "C. $\\begin{cases} x + y = 2 \\\\ 2x + y = 1 \\end{cases}$",
        "D. $\\begin{cases} x + y = -2 \\\\ 2x - y = 1 \\end{cases}$"
    ], cols=4, size=13)

    add_p(doc, "**Câu 4.** Cho hai số thực $m > n$. Khẳng định nào sau đây là đúng?", sa=1)
    add_opts_row(doc, ["A. $-3m > -3n$.", "B. $3m - 1 > 3n - 1$.", "C. $m + 2 < n + 2$.", "D. $-m + 4 > -n + 4$."])

    add_p(doc, "**Câu 5.** Bất phương trình nào sau đây là bất phương trình bậc nhất một ẩn?", sa=1)
    add_opts_row(doc, ["A. $x^2 - 4 > 0$.", "B. $0x + 5 < 0$.", "C. $-5x + 10 \\le 0$.", "D. $2x + y \\ge 1$."])

    add_p(doc, "**Câu 6.** Căn bậc hai số học của $81$ là:", sa=1)
    add_opts_row(doc, ["A. $9$.", "B. $-9$.", "C. $9$ và $-9$.", "D. $81$."])

    add_p(doc, "**Câu 7.** Điều kiện xác định của căn thức $\\sqrt{5 - x}$ là:", sa=1)
    add_opts_row(doc, ["A. $x \\ge 5$.", "B. $x > 5$.", "C. $x < 5$.", "D. $x \\le 5$."])

    add_p(doc, "**Câu 8.** Giá trị của biểu thức $\\sqrt[3]{125} - \\sqrt{(-4)^2}$ là:", sa=1)
    add_opts_row(doc, ["A. $9$.", "B. $1$.", "C. $-1$.", "D. $21$."])

    add_text_with_right_pic(doc, [
        "**Câu 9.** Cho tam giác $DEF$ vuông tại $D$ có độ dài các cạnh như hình vẽ bên. Giá trị của $\\cos E$ bằng:",
        "**A.** $\\frac{5}{13}$.        **B.** $\\frac{12}{13}$.        **C.** $\\frac{5}{12}$.        **D.** $\\frac{12}{5}$."
    ], fig('t9dp_image1.png'), pic_w_cm=6.6, size=13)

    add_p(doc, "**Câu 10.** Giá trị của biểu thức $\\sin 30^\\circ + \\cos 60^\\circ$ là:", sa=1)
    add_opts_row(doc, ["A. $\\frac{1}{2}$.", "B. $\\sqrt{3}$.", "C. $0$.", "D. $1$."])

    add_p(doc, "**Câu 11.** Số trục đối xứng của một đường tròn là:", sa=1)
    add_opts_row(doc, ["A. $1$.", "B. Vô số.", "C. $2$.", "D. $4$."])

    add_p(doc, "**Câu 12.** Cho hai đường tròn $(O; 6\\text{ cm})$ và $(O'; 2\\text{ cm})$ có $OO' = 4\\text{ cm}$. Vị trí tương đối của hai đường tròn đó là:", sa=1)
    add_opts_row(doc, ["A. Tiếp xúc ngoài.", "B. Cắt nhau.", "C. Tiếp xúc trong.", "D. Đựng nhau."])

    add_p(doc, "**II. PHẦN TỰ LUẬN (7,0 điểm)**", sb=1.5, sa=0.8)
    add_p(doc, "**Bài 1. (1,5 điểm)** Giải các phương trình, hệ phương trình và bất phương trình sau:", sa=1)
    add_opts_row(doc, [
        "a) $(3x - 9)(2x + 5) = 0$;",
        "b) $\\begin{cases} 3x + 2y = 19 \\\\ x - 2y = 1 \\end{cases}$;",
        "c) $5x + 3 > 3(x - 1) - 2$."
    ], cols=3, size=13)

    add_p(doc, "**Bài 2. (1,5 điểm)**", sa=1)
    add_p(doc, "a) Tính giá trị biểu thức: $B = \\sqrt{32} + 2\\sqrt{18} - \\sqrt{50} + \\sqrt[3]{-8}$.", sa=1)
    add_p(doc, "b) Rút gọn biểu thức: $Q = \\left(\\frac{4}{\\sqrt{x} - 2} + \\frac{4}{\\sqrt{x} + 2}\\right) \\cdot \\frac{\\sqrt{x} - 2}{\\sqrt{x}}$ với $x > 0$ và $x \\neq 4$.", sa=1)
    add_p(doc, "c) Tìm tất cả các giá trị nguyên của $x$ để biểu thức $Q$ nhận giá trị nguyên.", sa=0.8)

    add_p(doc, "**Bài 3. (1,0 điểm)** Trong hội chợ sách gây quỹ khuyến học, lớp 9B bán $120$ quyển sách gồm sách tham khảo ($35\\,000$ đ/quyển) và truyện tranh ($20\\,000$ đ/quyển), thu được $3\\,150\\,000$ đồng.", sa=1)
    add_p(doc, "a) Tính số quyển sách tham khảo và số quyển truyện tranh lớp 9B đã bán.", sa=1)
    add_p(doc, "b) Biết giá nhập gốc mỗi quyển sách tham khảo là $25\\,000$ đ, truyện tranh là $14\\,000$ đ và chi phí gian hàng là $220\\,000$ đ. Toàn bộ tiền lãi ròng dùng mua học bổng $200\\,000$ đ/suất. Hỏi mua được nhiều nhất bao nhiêu suất và còn dư bao nhiêu tiền?", sa=0.8)

    add_text_with_right_pic(doc, [
        "**Bài 4. (2,0 điểm)** Cho đường tròn $(O; 5\\text{ cm})$, dây $AB = 8\\text{ cm}$. Kẻ $OH \\perp AB$ tại $H$. Tia $OH$ cắt tiếp tuyến tại $A$ của $(O)$ ở điểm $C$ (hình vẽ).",
        "a) Chứng minh $H$ là trung điểm của $AB$ và tính độ dài $OH$.",
        "b) Chứng minh $CB$ là tiếp tuyến của $(O)$ và bốn điểm $O, A, C, B$ cùng thuộc một đường tròn.",
        "c) Tính độ dài $OC$, $AC$ và diện tích tứ giác $OACB$."
    ], fig('t9dp_image2.png'), pic_w_cm=6.0, size=13)

    add_text_with_right_pic(doc, [
        "**Bài 5. (1,0 điểm)** Chiếc thang dài $AB = 6\\text{ m}$ dựa vào tường thẳng đứng tạo với mặt đất góc $\\widehat{ABC} = 60^\\circ$ (hình vẽ).",
        "a) Tính khoảng cách $BC$ và chiều cao $AC$ (làm tròn 2 chữ số thập phân).",
        "b) Cần dịch chân thang $B$ ra xa tường thêm bao nhiêu mét để thang tạo với mặt đất góc $45^\\circ$ (làm tròn 2 CSTP)? Bóng đèn tại $A$ chiếu vùng sáng hình quạt tâm $C$, bán kính $BC = 3\\text{ m}$, góc ở tâm $150^\\circ$. Tính diện tích vùng sáng ($\\pi \\approx 3{,}14$, làm tròn 2 CSTP)."
    ], fig('t9dp_image3.png'), pic_w_cm=5.2, size=13)

    add_p(doc, "**--Hết--**", size=13, align=WD_ALIGN_PARAGRAPH.CENTER, sb=1.5, sa=0)

    if with_ans:
        add_hdc_section(doc, 9, ['D','A','C','B','C','A','D','B','A','D','B','C'], [
            ("Bài 1\n(1,5đ)", [
                "a) $3x - 9 = 0$ hoặc $2x + 5 = 0 \\Rightarrow x = 3$ hoặc $x = -\\frac{5}{2}$ (0,5đ).",
                "b) Cộng 2 PT: $4x = 20 \\Rightarrow x = 5 \\Rightarrow y = 2$. Nghiệm $(x;\\; y) = (5;\\; 2)$ (0,5đ).",
                "c) $5x + 3 > 3x - 5 \\Rightarrow 2x > -8 \\Rightarrow x > -4$ (0,5đ)."
            ], "1,50", None),
            ("Bài 2\n(1,5đ)", [
                "a) $B = 4\\sqrt{2} + 6\\sqrt{2} - 5\\sqrt{2} - 2 = 5\\sqrt{2} - 2$ (0,5đ).",
                "b) $Q = \\frac{8\\sqrt{x}}{(\\sqrt{x}-2)(\\sqrt{x}+2)}\\cdot\\frac{\\sqrt{x}-2}{\\sqrt{x}} = \\frac{8}{\\sqrt{x}+2}$ (0,5đ).",
                "c) $\\sqrt{x} + 2 \\in \\{4;\\; 8\\} \\Rightarrow \\sqrt{x} \\in \\{2;\\; 6\\} \\Rightarrow x \\in \\{4;\\; 36\\}$. Đối chiếu $x \\neq 4$ được $x = 36$ (0,5đ)."
            ], "1,50", None),
            ("Bài 3\n(1,0đ)", [
                "a) $x + y = 120$ và $35\\,000x + 20\\,000y = 3\\,150\\,000 \\Rightarrow x = 50$ (tham khảo), $y = 70$ (truyện tranh) (0,5đ).",
                "b) Lãi gộp: $50\\cdot 10\\,000 + 70\\cdot 6\\,000 = 920\\,000$ đ; lãi ròng: $920\\,000 - 220\\,000 = 700\\,000$ đ. Mua được $3$ suất học bổng, dư $100\\,000$ đồng (0,5đ)."
            ], "1,00", None),
            ("Bài 4\n(2,0đ)", [
                "a) $\\Delta OAB$ cân tại $O$, $OH \\perp AB \\Rightarrow H$ là trung điểm $AB \\Rightarrow HA = 4\\text{ cm}$; Pythagore: $OH = 3\\text{ cm}$ (0,5đ).",
                "b) $\\Delta OAC = \\Delta OBC$ (c.g.c) $\\Rightarrow \\widehat{OBC} = 90^\\circ \\Rightarrow CB$ là tiếp tuyến; $O, A, C, B$ cùng thuộc đường tròn đường kính $OC$ (1,0đ).",
                "c) $\\cos\\widehat{AOC} = \\frac{3}{5},\\; \\tan\\widehat{AOC} = \\frac{4}{3} \\Rightarrow OC = \\frac{25}{3}\\text{ cm},\\; AC = \\frac{20}{3}\\text{ cm}$; $S_{OACB} = OA\\cdot AC = \\frac{100}{3}\\text{ cm}^2$ (0,5đ)."
            ], "2,00", None),
            ("Bài 5\n(1,0đ)", [
                "a) $BC = 6\\cos 60^\\circ = 3\\text{ m}$; $AC = 6\\sin 60^\\circ = 3\\sqrt{3} \\approx 5{,}20\\text{ m}$ (0,5đ).",
                "b) $BC' = 6\\cos 45^\\circ = 3\\sqrt{2} \\approx 4{,}24\\text{ m} \\Rightarrow$ dịch thêm $1{,}24\\text{ m}$; $S_q \\approx \\frac{3{,}14\\cdot 3^2\\cdot 150}{360} \\approx 11{,}78\\text{ m}^2$ (0,5đ)."
            ], "1,00", None),
        ], "Hoàng Tấn Thiên")

    fname = "KIEM TRA CUOI KY 1 - TOAN 9 - DU PHONG - CO DAP AN.docx" if with_ans else "KIEM TRA CUOI KY 1 - TOAN 9 - DU PHONG.docx"
    out = os.path.join(OUT_DIR, fname)
    doc.save(out); print("Saved:", out)

if __name__ == '__main__':
    for fn in [build_t6, build_t7, build_t8, build_t9]:
        fn(False); fn(True)
    print("ALL 8 DU PHONG DOCX BUILT!")
