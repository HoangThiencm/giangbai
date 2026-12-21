# -*- coding: utf-8 -*-
"""
Bước 2: Chỉnh sửa sạch toàn bộ 7 file Đề thi & HDC môn Tin học (Khối 6, 7, 8, 9)
- Đọc từ: TROLYTHIEN\4_DUYET_DE\Dau_vao\09.12-Tham dinh de tin\DE THI\
- Ghi vào: TROLYTHIEN\4_DUYET_DE\Ket_qua\09.12\Da_Chinh_Sua_Tin\
- TUYỆT ĐỐI KHÔNG chỉnh sửa file gốc trong Dau_vao/.
"""
import os
import re
import copy
import docx
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

SRC_DIR = os.path.abspath(r'TROLYTHIEN\4_DUYET_DE\Dau_vao\09.12-Tham dinh de tin\DE THI')
DST_DIR = os.path.abspath(r'TROLYTHIEN\4_DUYET_DE\Ket_qua\09.12\Da_Chinh_Sua_Tin')
os.makedirs(DST_DIR, exist_ok=True)


def set_p_text_keep_style(p, new_text, bold=None, italic=None, underline=False):
    """Replace text of a paragraph while preserving its first run's font name/size."""
    fname = 'Times New Roman'
    fsize = Pt(13)
    fbold = False
    fitalic = False
    for r in p.runs:
        if r.text.strip():
            if r.font.name:
                fname = r.font.name
            if r.font.size:
                fsize = r.font.size
            fbold = bool(r.bold)
            fitalic = bool(r.italic)
            break
    # Keep any drawings/images if present? Only call on pure-text paragraphs!
    p.clear()
    r = p.add_run(new_text)
    r.font.name = fname
    r.font.size = fsize
    r.bold = fbold if bold is None else bold
    r.italic = fitalic if italic is None else italic
    r.underline = underline
    return r


def insert_p_after(p, text, bold=False, italic=False, size_pt=13):
    new_p = OxmlElement('w:p')
    p._p.addnext(new_p)
    para = docx.text.paragraph.Paragraph(new_p, p._parent)
    para.paragraph_format.space_before = p.paragraph_format.space_before
    para.paragraph_format.space_after = p.paragraph_format.space_after
    para.paragraph_format.line_spacing = p.paragraph_format.line_spacing
    r = para.add_run(text)
    r.font.name = 'Times New Roman'
    r.font.size = Pt(size_pt)
    r.bold = bold
    r.italic = italic
    return para


def insert_p_before_elem(parent, elem, text, bold=False, italic=False, align=None, size_pt=13, sb=2, sa=3):
    new_p = OxmlElement('w:p')
    elem.addprevious(new_p)
    para = docx.text.paragraph.Paragraph(new_p, parent)
    if align is not None:
        para.alignment = align
    para.paragraph_format.space_before = Pt(sb)
    para.paragraph_format.space_after = Pt(sa)
    para.paragraph_format.line_spacing = 1.15
    r = para.add_run(text)
    r.font.name = 'Times New Roman'
    r.font.size = Pt(size_pt)
    r.bold = bold
    r.italic = italic
    return para


def set_cell_text(cell, text, bold=None, center=True, size_pt=12):
    p = cell.paragraphs[0]
    p.clear()
    if center:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(text)
    r.font.name = 'Times New Roman'
    r.font.size = Pt(size_pt)
    if bold is not None:
        r.bold = bold


def set_table_grid_borders(table):
    tblPr = table._tbl.tblPr
    tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        '<w:left w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        '<w:bottom w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        '<w:right w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        '<w:insideV w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        '</w:tblBorders>'
    ))


def normalize_tin6_options_and_questions(text, is_part2=False):
    # Normalize "Câu N :" or "Câu N " -> "Câu N. "
    t = re.sub(r'^Câu\s+(\d+)\s*[:.]?\s+', r'Câu \1. ', text)
    if not is_part2:
        # Add dot after standalone option letters at start of line or after 2+ spaces
        t = re.sub(r'(^|\n)([ABCD])(\s+)', r'\1\2.\3', t)
        t = re.sub(r'(\s{2,})([BCD])(\s+)(?![.])', r'\1\2.\3', t)
        # Fix double dots like B..
        t = re.sub(r'([ABCD])\.\.', r'\1.', t)
    else:
        # Convert A. / A  -> a) etc.
        def repl_p2(m):
            return f"{m.group(1)}{m.group(2).lower()}) "
        t = re.sub(r'(^|\n)([ABCD])\.?\s+', repl_p2, t)
    return t


def fix_tin6_chinh_thuc():
    fn = 'DE TIN 6 - HKI - 2026-2027.docx'
    doc = docx.Document(os.path.join(SRC_DIR, fn))

    in_part2 = False
    in_hdc = False
    for i, p in enumerate(doc.paragraphs):
        raw = p.text
        if 'HƯỚNG DẪN CHẤM' in raw:
            in_hdc = True
            continue
        if 'PHẦN II.' in raw:
            in_part2 = True
            continue
        if 'PHẦN III.' in raw:
            in_part2 = False
            continue
        if not in_hdc:
            # Specific fixes first
            if 'Chính phủ của các quốc gia là những người duy nhất điều hành và quản lý' in raw:
                set_p_text_keep_style(
                    p,
                    'c) Chính phủ của các quốc gia là những người duy nhất điều hành và quản lý Internet.',
                    bold=False,
                )
                continue
            if 'Can thiệp quá mức của bố mẹ' in raw:
                set_p_text_keep_style(
                    p,
                    'd) Hỏi ý kiến người lớn hoặc bố mẹ trước khi truy cập các chủ đề nhạy cảm giúp trẻ em được hướng dẫn và bảo vệ.',
                    bold=False,
                )
                continue
            if raw.startswith('Câu 25'):
                set_p_text_keep_style(p, 'Câu 25. Máy tìm kiếm là gì? (1,0 điểm)', bold=False)
                continue
            if raw.startswith('Câu 26'):
                set_p_text_keep_style(p, 'Câu 26. Nêu ưu điểm, nhược điểm của thư điện tử? (2,0 điểm)', bold=False)
                continue
            # Preserve paragraphs that contain images!
            if p._p.xpath('.//a:blip'):
                continue
            if raw.strip() and i >= 3:
                new_t = normalize_tin6_options_and_questions(raw, is_part2=in_part2)
                if new_t != raw:
                    # Keep Câu N bold if it starts with Câu N.
                    m = re.match(r'^(Câu \d+\.)\s*(.*)$', new_t, re.DOTALL)
                    if m:
                        p.clear()
                        r1 = p.add_run(m.group(1) + ' ')
                        r1.font.name = 'Times New Roman'; r1.font.size = Pt(13); r1.bold = True
                        r2 = p.add_run(m.group(2))
                        r2.font.name = 'Times New Roman'; r2.font.size = Pt(13); r2.bold = False
                    else:
                        set_p_text_keep_style(p, new_t, bold=False)
        else:
            # In HDC
            if raw.startswith('Câu 25'):
                set_p_text_keep_style(p, 'Câu 25. Máy tìm kiếm là gì? (1,0 điểm)', bold=True)
            elif raw.startswith('Câu 26'):
                set_p_text_keep_style(p, 'Câu 26. Nêu ưu điểm, nhược điểm của thư điện tử? (2,0 điểm)', bold=True)
            elif raw.strip() == 'Ưu điểm:':
                set_p_text_keep_style(p, 'Ưu điểm (1,0 điểm – nêu đúng mỗi ý 0,25 điểm, tối đa 1,0 điểm):', bold=True)
            elif raw.strip() == 'Nhược điểm:':
                set_p_text_keep_style(p, 'Nhược điểm (1,0 điểm – nêu đúng mỗi ý 0,25 điểm):', bold=True)
            elif 'virut' in raw:
                set_p_text_keep_style(p, raw.replace('virut', 'virus'), bold=False)

    # Update TABLE 3 header: A, B, C, D -> a), b), c), d)
    t3 = doc.tables[3]
    for ci, lbl in enumerate(['Câu', 'a)', 'b)', 'c)', 'd)']):
        set_cell_text(t3.rows[0].cells[ci], lbl, bold=True)

    out_p = os.path.join(DST_DIR, fn)
    doc.save(out_p)
    print(f'[FIXED] {out_p}')


def fix_tin6_hoa_nhap():
    fn = 'DE TIN 6 - HKI - 2026-2027 (HOA NHAP).docx'
    doc = docx.Document(os.path.join(SRC_DIR, fn))

    for i, p in enumerate(doc.paragraphs):
        raw = p.text
        if p._p.xpath('.//a:blip'):
            continue
        if 'PHẦN II.' in raw:
            set_p_text_keep_style(p, 'PHẦN II. Câu hỏi tự luận. (3,0 điểm)', bold=True)
            continue
        if raw.startswith('Câu 15'):
            set_p_text_keep_style(p, 'Câu 15. Nêu ưu điểm, nhược điểm của thư điện tử? (3,0 điểm)', bold=False)
            continue
        if i >= 3 and raw.strip():
            t = raw.replace('\xa0', ' ')
            t = t.replace('‘bit’', '“bit”').replace('‘byte’', '“byte”')
            t = normalize_tin6_options_and_questions(t, is_part2=False)
            if t != raw:
                m = re.match(r'^(Câu \d+\.)\s*(.*)$', t, re.DOTALL)
                if m:
                    p.clear()
                    r1 = p.add_run(m.group(1) + ' ')
                    r1.font.name = 'Times New Roman'; r1.font.size = Pt(13); r1.bold = True
                    r2 = p.add_run(m.group(2))
                    r2.font.name = 'Times New Roman'; r2.font.size = Pt(13); r2.bold = False
                else:
                    set_p_text_keep_style(p, t, bold=False)

    # Insert complete HƯỚNG DẪN CHẤM right before signature table (TABLE 2)
    sig_tbl_elem = doc.tables[2]._tbl
    body = doc.element.body

    # Page break before HDC
    pb_p = insert_p_before_elem(doc, sig_tbl_elem, '', sb=0, sa=0)
    pb_p.add_run().add_break(docx.enum.text.WD_BREAK.PAGE)

    insert_p_before_elem(doc, sig_tbl_elem, 'HƯỚNG DẪN CHẤM ĐỀ HÒA NHẬP – TIN HỌC 6', bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size_pt=14, sb=4, sa=6)
    insert_p_before_elem(doc, sig_tbl_elem, 'I. PHẦN TRẮC NGHIỆM (7,0 điểm – Mỗi câu trả lời đúng được 0,5 điểm):', bold=True, sb=4, sa=4)

    # Build 2x15 answer table and move it before sig_tbl_elem
    ans = ['B', 'C', 'B', 'A', 'C', 'B', 'A', 'C', 'C', 'D', 'A', 'B', 'B', 'C']
    ans_tbl = doc.add_table(rows=2, cols=15)
    ans_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_grid_borders(ans_tbl)
    set_cell_text(ans_tbl.rows[0].cells[0], 'Câu', bold=True, size_pt=11)
    set_cell_text(ans_tbl.rows[1].cells[0], 'Đáp án', bold=True, size_pt=11)
    for idx, a in enumerate(ans, start=1):
        set_cell_text(ans_tbl.rows[0].cells[idx], str(idx), bold=True, size_pt=11)
        set_cell_text(ans_tbl.rows[1].cells[idx], a, bold=False, size_pt=11)
    sig_tbl_elem.addprevious(ans_tbl._tbl)

    insert_p_before_elem(doc, sig_tbl_elem, 'II. PHẦN TỰ LUẬN (3,0 điểm):', bold=True, sb=8, sa=4)
    insert_p_before_elem(doc, sig_tbl_elem, 'Câu 15. Nêu ưu điểm, nhược điểm của thư điện tử? (3,0 điểm)', bold=True, sb=3, sa=3)
    insert_p_before_elem(doc, sig_tbl_elem, '– Ưu điểm (1,5 điểm – nêu đúng mỗi ý được 0,5 điểm, tối đa 1,5 điểm):', bold=True, sb=2, sa=2)
    for line in [
        '   + Thời gian gửi và nhận nhanh;',
        '   + Có thể gửi một lúc cho nhiều người;',
        '   + Có thể gửi kèm tệp;',
        '   + Lưu trữ và tìm kiếm thư dễ dàng; chi phí thấp.',
    ]:
        insert_p_before_elem(doc, sig_tbl_elem, line, bold=False, sb=1, sa=2)
    insert_p_before_elem(doc, sig_tbl_elem, '– Nhược điểm (1,5 điểm – nêu đúng mỗi ý được 0,5 điểm, tối đa 1,5 điểm):', bold=True, sb=3, sa=2)
    for line in [
        '   + Phải kết nối mạng Internet mới sử dụng được;',
        '   + Có thể kèm theo virus máy tính;',
        '   + Có thể bị làm phiền bởi thư rác;',
        '   + Có thể bị lừa đảo bởi các thư giả mạo.',
    ]:
        insert_p_before_elem(doc, sig_tbl_elem, line, bold=False, sb=1, sa=2)

    insert_p_before_elem(doc, sig_tbl_elem, '', sb=4, sa=4)

    out_p = os.path.join(DST_DIR, fn)
    doc.save(out_p)
    print(f'[FIXED] {out_p}')


def fix_tin7_chinh_thuc():
    fn = 'DE TIN 7 - HKI - 2026-2027.docx'
    doc = docx.Document(os.path.join(SRC_DIR, fn))

    # 1. Insert missing option D after Câu 13's C. Căn trái ô.
    for i, p in enumerate(doc.paragraphs):
        if p.text.strip() == 'C. Căn trái ô.' and i > 0 and 'Căn phải ô.' in doc.paragraphs[i - 1].text:
            # Make sure this is Câu 13 (not Câu 14 which already has D)
            if i + 1 < len(doc.paragraphs) and not doc.paragraphs[i + 1].text.strip().startswith('D.'):
                insert_p_after(p, 'D. Căn đều hai bên.', bold=False, size_pt=13)
                break

    # 2. Update Part III questions & HDC
    for p in doc.paragraphs:
        t = p.text.strip()
        if t.startswith('PHẦN III. Câu hỏi tự luận.'):
            set_p_text_keep_style(p, 'PHẦN III. Câu hỏi tự luận. Thí sinh trả lời từ câu 25 đến câu 26. (3,0 điểm)', bold=True)
        elif t.startswith('Câu 1: Nêu cú pháp nhập hàm?'):
            set_p_text_keep_style(p, 'Câu 25: (1,5 điểm) Nêu cú pháp nhập hàm? Các tham số của hàm có thể là gì?', bold=False)
        elif t.startswith('Câu 2. Nêu cú pháp, ý nghĩa hàm SUM'):
            set_p_text_keep_style(p, 'Câu 26: (1,5 điểm) Nêu cú pháp, ý nghĩa hàm SUM. Cho ví dụ về hàm SUM.', bold=False)
        elif t.startswith('Câu 25: Nêu cú pháp nhập hàm?'):
            set_p_text_keep_style(p, 'Câu 25: (1,5 điểm) Nêu cú pháp nhập hàm? Các tham số của hàm có thể là gì?', bold=True)
        elif t == '= <Tên hàm>(<các tham số>)':
            set_p_text_keep_style(p, '– Cú pháp nhập hàm: =<Tên hàm>(<các tham số>)   (0,75 điểm)', bold=False)
        elif t.startswith('Các tham số của hàm có thể là dãy bao gồm'):
            set_p_text_keep_style(p, '– Các tham số của hàm có thể là dãy bao gồm (0,75 điểm – mỗi ý đúng 0,25 điểm):', bold=False)
        elif t.startswith('Câu 26. Nêu cú pháp, ý nghĩa hàm SUM'):
            set_p_text_keep_style(p, 'Câu 26: (1,5 điểm) Nêu cú pháp, ý nghĩa hàm SUM. Cho ví dụ về hàm SUM.', bold=True)
        elif t == '=SUM(v1, v2,…)':
            set_p_text_keep_style(p, '– Cú pháp: =SUM(v1, v2, …)   (0,5 điểm)', bold=False)
        elif t.startswith('Ý nghĩa: Tính tổng'):
            set_p_text_keep_style(p, '– Ý nghĩa: Tính tổng các giá trị số có trong các ô, vùng hoặc danh sách số v1, v2, ….   (0,5 điểm)', bold=False)
        elif t.startswith('Ví dụ: SUM(A1:A7)'):
            set_p_text_keep_style(p, '– Ví dụ: =SUM(A1:A7) – Tính tổng các giá trị số có trong vùng A1:A7.   (0,5 điểm)', bold=False)

    # 3. Fix 4 wrong answers in TABLE 2
    t2 = doc.tables[2]
    set_cell_text(t2.rows[1].cells[7], 'B', bold=False)   # Câu 7: A -> B
    set_cell_text(t2.rows[1].cells[9], 'B', bold=False)   # Câu 9: D -> B
    set_cell_text(t2.rows[1].cells[10], 'B', bold=False)  # Câu 10: A -> B
    set_cell_text(t2.rows[3].cells[9], 'B', bold=False)   # Câu 19: A -> B

    # 4. Fix TABLE 3 header A, B, C, D -> a), b), c), d)
    t3 = doc.tables[3]
    for ci, lbl in enumerate(['Câu', 'a)', 'b)', 'c)', 'd)']):
        set_cell_text(t3.rows[0].cells[ci], lbl, bold=True)

    out_p = os.path.join(DST_DIR, fn)
    doc.save(out_p)
    print(f'[FIXED] {out_p}')


def fix_tin7_hoa_nhap():
    fn = 'DE TIN 7 - HKI - 2026-2027 (HOA NHAP).docx'
    doc = docx.Document(os.path.join(SRC_DIR, fn))

    for i, p in enumerate(doc.paragraphs):
        t = p.text
        if 'từ câu 1 đến câu 20' in t:
            set_p_text_keep_style(p, t.replace('từ câu 1 đến câu 20', 'từ câu 1 đến câu 12'), bold=True)
        elif t.strip() == 'C. Căn trái ô.' and i > 0 and 'Căn phải ô.' in doc.paragraphs[i - 1].text:
            if i + 1 < len(doc.paragraphs) and not doc.paragraphs[i + 1].text.strip().startswith('D.'):
                insert_p_after(p, 'D. Căn đều hai bên.', bold=False, size_pt=13)
                break

    # Fix 2 wrong answers in TABLE 2
    t2 = doc.tables[2]
    set_cell_text(t2.rows[1].cells[7], 'B', bold=False)  # Câu 7: A -> B
    set_cell_text(t2.rows[1].cells[9], 'B', bold=False)  # Câu 9: D -> B

    out_p = os.path.join(DST_DIR, fn)
    doc.save(out_p)
    print(f'[FIXED] {out_p}')


def fix_tin8_chinh_thuc():
    fn = 'DE TIN 8 - HKI - 2026-2027.docx'
    doc = docx.Document(os.path.join(SRC_DIR, fn))

    # 1. Strip ALL accidental underlines on exam questions/options (keep only ĐỀ BÀI.)
    for p in doc.paragraphs:
        if p.text.strip() == 'ĐỀ BÀI.':
            continue
        for r in p.runs:
            if r.underline:
                r.underline = False

    # 2. Surgical text fixes
    del_paras = []
    for i, p in enumerate(doc.paragraphs):
        t = p.text
        if 'Insert  Imager' in t:
            set_p_text_keep_style(p, 'A. Insert → Images                               B. Insert → Pictures', bold=False)
        elif 'Insert  Shapes' in t:
            set_p_text_keep_style(p, 'C. Insert → Shapes                               D. Insert → Symbol', bold=False)
        elif 'A. Footer' in t and 'C. Page Number' in t:
            set_p_text_keep_style(p, 'A. Footer               B. Header               C. Page Number               D. Đáp án khác', bold=False)
        elif '“=C5*D5"' in t:
            new_t = t.replace('"=C4*D4"', '“=C4*D4”').replace('"=C5*D4"', '“=C5*D4”').replace('"=C4*D5"', '“=C4*D5”').replace('“=C5*D5"', '“=C5*D5”')
            set_p_text_keep_style(p, new_t, bold=False)
        elif t.startswith('Câu 16:Trong'):
            set_p_text_keep_style(p, t.replace('Câu 16:Trong', 'Câu 16: Trong'), bold=False)
        elif t.strip() == '.':
            # Append period to previous paragraph and mark this stray period paragraph for removal
            if i > 0 and not doc.paragraphs[i - 1].text.rstrip().endswith('.'):
                set_p_text_keep_style(doc.paragraphs[i - 1], doc.paragraphs[i - 1].text.rstrip() + '.', bold=False)
            del_paras.append(p)
        elif t.startswith('PHẦN III. Câu hỏi tự luận.'):
            set_p_text_keep_style(p, 'PHẦN III. Câu hỏi tự luận. Thí sinh trả lời từ câu 25 đến câu 27. (3,0 điểm)', bold=True)
        elif t.strip() == 'Câu 25 Các bước sắp xếp dữ liệu':
            set_p_text_keep_style(p, 'Câu 25: (1,0 điểm) Nêu các bước sắp xếp dữ liệu trong phần mềm bảng tính.', bold=False)
        elif t.strip() == 'Câu 26. Các bước chèn hình ảnh':
            set_p_text_keep_style(p, 'Câu 26: (1,0 điểm) Nêu các bước chèn hình ảnh vào văn bản.', bold=False)
        elif t.strip() == 'Câu 27. Các bước tạo biểu đồ hình cột.':
            set_p_text_keep_style(p, 'Câu 27: (1,0 điểm) Nêu các bước tạo biểu đồ hình cột trong phần mềm bảng tính.', bold=False)
        # HDC fixes
        elif t.strip() == 'Câu 25. Các bước sắp xếp dữ liệu':
            set_p_text_keep_style(p, 'Câu 25: (1,0 điểm) Các bước sắp xếp dữ liệu:', bold=True)
        elif t.strip() == 'B1. Chọn vùng dữ liệu cần sắp xếp':
            set_p_text_keep_style(p, 'B1. Chọn vùng dữ liệu cần sắp xếp.   (0,25 điểm)', bold=False)
        elif 'Shoft & Filter' in t:
            set_p_text_keep_style(p, 'B2. Chọn dải lệnh Data, trong nhóm lệnh Sort & Filter, chọn lệnh Sort.   (0,25 điểm)', bold=False)
        elif 'Soft by' in t:
            set_p_text_keep_style(p, 'B3. Trong hộp thoại Sort (0,5 điểm): Chọn cột cần sắp xếp ở Sort by;', bold=False)
        elif t.strip() == 'Câu 26. Các bước chèn hình ảnh':
            set_p_text_keep_style(p, 'Câu 26: (1,0 điểm) Các bước chèn hình ảnh:', bold=True)
        elif t.strip() == 'B1. Chọn vị trí chèn':
            set_p_text_keep_style(p, 'B1. Chọn vị trí cần chèn hình ảnh trong văn bản.   (0,25 điểm)', bold=False)
        elif 'InsertPicture' in t:
            set_p_text_keep_style(p, 'B2. Chọn dải lệnh Insert → Pictures.   (0,5 điểm)', bold=False)
        elif t.strip().startswith('B3. Chọn hình'):
            set_p_text_keep_style(p, 'B3. Chọn tệp hình ảnh cần chèn → Chọn Insert.   (0,25 điểm)', bold=False)
        elif t.strip() == 'Câu 27. Các bước tạo biểu đồ hình cột.' and i > 100:
            set_p_text_keep_style(p, 'Câu 27: (1,0 điểm) Các bước tạo biểu đồ hình cột:', bold=True)
        elif 'Chọn một ô trong bảng dữ liệu cần vẽ biểu đồ' in t:
            set_p_text_keep_style(p, 'B1. Chọn một ô trong bảng dữ liệu cần vẽ biểu đồ.   (0,25 điểm)', bold=False)
        elif 'Insert Column or Bar Chart' in t:
            set_p_text_keep_style(p, 'B2. Chọn dải lệnh Insert, trong nhóm lệnh Charts chọn lệnh Insert Column or Bar Chart.   (0,5 điểm)', bold=False)
        elif 'Clustered Column' in t:
            set_p_text_keep_style(p, 'B3. Trong nhóm biểu đồ 2-D Column chọn kiểu Clustered Column.   (0,25 điểm)', bold=False)

    for p in del_paras:
        p._element.getparent().remove(p._element)

    # 3. Fix TABLE 2 (Câu 16: A -> D)
    t2 = doc.tables[2]
    set_cell_text(t2.rows[3].cells[6], 'D', bold=False)

    # 4. Fix TABLE 3 (header a..d & Câu 24 ý d: Sai -> Đúng)
    t3 = doc.tables[3]
    for ci, lbl in enumerate(['Câu', 'a)', 'b)', 'c)', 'd)']):
        set_cell_text(t3.rows[0].cells[ci], lbl, bold=True)
    set_cell_text(t3.rows[4].cells[4], 'Đúng', bold=False)

    out_p = os.path.join(DST_DIR, fn)
    doc.save(out_p)
    print(f'[FIXED] {out_p}')


def reorder_ab_cd_pair(p1, p2):
    """Given line1='A. ... C. ...' and line2='B. ... D. ...', rewrite as line1='A. ... B. ...' and line2='C. ... D. ...'."""
    t1 = p1.text.strip()
    t2 = p2.text.strip()
    m1 = re.match(r'^(A\..+?)\s+(C\..+)$', t1)
    m2 = re.match(r'^(B\..+?)\s+(D\..+)$', t2)
    if m1 and m2:
        set_p_text_keep_style(p1, f'{m1.group(1).strip()}          {m2.group(1).strip()}', bold=False)
        set_p_text_keep_style(p2, f'{m1.group(2).strip()}          {m2.group(2).strip()}', bold=False)


def fix_tin9_chinh_thuc():
    fn = 'DE TIN 9 - HKI - 2026-2027.docx'
    doc = docx.Document(os.path.join(SRC_DIR, fn))

    # Reorder A/C - B/D pairs (Câu 5, 6, 13, 21, 23)
    paras = doc.paragraphs
    for i in range(len(paras) - 1):
        if paras[i].text.strip().startswith('A.') and 'C.' in paras[i].text and paras[i + 1].text.strip().startswith('B.') and 'D.' in paras[i + 1].text:
            reorder_ab_cd_pair(paras[i], paras[i + 1])

    del_paras = []
    for p in paras:
        t = p.text
        if 'A. 1.' in t and 'C. 3.' in t and 'B. 2.' in t:
            set_p_text_keep_style(p, 'A. 1.               B. 2.               C. 3.               D. 4.', bold=False)
        elif 'chức năng năng gì?' in t:
            set_p_text_keep_style(p, t.replace('chức năng năng gì?', 'chức năng gì?'), bold=False)
        elif 'D. xlsx.' in t:
            set_p_text_keep_style(p, t.replace('D. xlsx.', 'D. .xlsx.'), bold=False)
        elif t.startswith('Câu 29: (2 điểm)'):
            set_p_text_keep_style(p, 'Câu 29: (2,0 điểm) Em hãy nêu ý nghĩa, công thức chung và giải thích các tham số của hàm COUNTIF.', bold=False)
        elif t.startswith('Câu 30:') and 'ý nghĩa gì' in t:
            set_p_text_keep_style(p, 'Câu 30: (1,0 điểm) Em hãy cho biết hàm COUNTIF sau đây có ý nghĩa gì?', bold=False)
        elif '= Countif(A2:A7,' in t:
            set_p_text_keep_style(p, '=COUNTIF(A2:A7, ">1000")', bold=False)
        elif t.strip() == 'PHẦN TRẮC NGHIỆM':
            del_paras.append(p)
        elif t.startswith('Câu 29 (2 điểm)'):
            set_p_text_keep_style(p, 'Câu 29: (2,0 điểm) – Ý nghĩa: Hàm COUNTIF dùng để đếm số ô tính trong vùng dữ liệu (range) thỏa mãn điều kiện (criteria).   (0,5 điểm)', bold=False)
        elif 'Công thức: = Countif(Range,criteria)' in t:
            set_p_text_keep_style(p, '– Công thức chung: =COUNTIF(range, criteria)   (0,5 điểm)', bold=False)
        elif t.startswith('Range: Phạm vi'):
            set_p_text_keep_style(p, '– range: Phạm vi chứa các ô tính cần kiểm tra để đếm.   (0,5 điểm)', bold=False)
        elif t.startswith('Criteria: điều kiện'):
            set_p_text_keep_style(p, '– criteria: Điều kiện kiểm tra các ô tính trong phạm vi range.   (0,5 điểm)', bold=False)
        elif t.startswith('Đây là hàm đếm số ô trong vùng A2:A7'):
            set_p_text_keep_style(p, '– Ý nghĩa: Đếm số ô trong vùng A2:A7 chứa giá trị số lớn hơn 1000.   (1,0 điểm)', bold=False)

    for p in del_paras:
        p._element.getparent().remove(p._element)

    # Fix TABLE 2: Câu 24 (R4[10]): B -> A
    t2 = doc.tables[2]
    set_cell_text(t2.rows[4].cells[10], 'A', bold=False)

    out_p = os.path.join(DST_DIR, fn)
    doc.save(out_p)
    print(f'[FIXED] {out_p}')


def fix_tin9_hoa_nhap():
    fn = 'DE TIN 9- HKI - 2026-2027 (HOA NHAP).docx'
    doc = docx.Document(os.path.join(SRC_DIR, fn))

    paras = doc.paragraphs
    for i in range(len(paras) - 1):
        if paras[i].text.strip().startswith('A.') and 'C.' in paras[i].text and paras[i + 1].text.strip().startswith('B.') and 'D.' in paras[i + 1].text:
            reorder_ab_cd_pair(paras[i], paras[i + 1])

    for p in paras:
        t = p.text
        if 'D. xlsx.' in t:
            set_p_text_keep_style(p, t.replace('D. xlsx.', 'D. .xlsx.'), bold=False)
        elif 'A. 1.' in t and 'C. 3.' in t and 'B. 2.' in t:
            set_p_text_keep_style(p, 'A. 1.               B. 2.               C. 3.               D. 4.', bold=False)
        elif t.startswith('Câu 15: (2 điểm)'):
            set_p_text_keep_style(p, 'Câu 15: (3,0 điểm) Em hãy nêu ý nghĩa, công thức chung và giải thích các tham số của hàm COUNTIF.', bold=False)
        elif t.startswith('Câu 15 Hàm Countif'):
            set_p_text_keep_style(p, 'Câu 15: (3,0 điểm) – Ý nghĩa: Hàm COUNTIF dùng để đếm số ô tính trong vùng dữ liệu (range) thỏa mãn điều kiện (criteria).   (0,75 điểm)', bold=False)
        elif 'Công thức: = Countif(Range,criteria)' in t:
            set_p_text_keep_style(p, '– Công thức chung: =COUNTIF(range, criteria)   (0,75 điểm)', bold=False)
        elif t.startswith('Range: Phạm vi'):
            set_p_text_keep_style(p, '– range: Phạm vi chứa các ô tính cần kiểm tra để đếm.   (0,75 điểm)', bold=False)
        elif t.startswith('Criteria: điều kiện'):
            set_p_text_keep_style(p, '– criteria: Điều kiện kiểm tra các ô tính trong phạm vi range.   (0,75 điểm)', bold=False)

    out_p = os.path.join(DST_DIR, fn)
    doc.save(out_p)
    print(f'[FIXED] {out_p}')


if __name__ == '__main__':
    fix_tin6_chinh_thuc()
    fix_tin6_hoa_nhap()
    fix_tin7_chinh_thuc()
    fix_tin7_hoa_nhap()
    fix_tin8_chinh_thuc()
    fix_tin9_chinh_thuc()
    fix_tin9_hoa_nhap()
    print('ALL 7 TIN HOC EXAMS FIXED SUCCESSFULLY!')
