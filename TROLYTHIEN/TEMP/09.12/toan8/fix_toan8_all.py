# -*- coding: utf-8 -*-
"""
Bước 2 Toán 8: Chỉnh sửa sạch 4 file Đề thi & HDC vào TROLYTHIEN\4_DUYET_DE\Ket_qua\09.12\Da_Chinh_Sua_Toan_8\
- Đề dự phòng: xóa ô vuông lỗi □ trong image2.png (Câu 7), đóng khung bảng tiêu đề, xóa viền mờ thừa, chống rớt phương án D Câu 11
- Đề chính thức: sửa khoảng trắng Bài 1/2, chuẩn hóa Bài 3 (1,0 điểm), thêm OMML mũ góc BAC ở Bài 5 (giữ nguyên 100% 29 công thức MathType)
- HDC Đề chính thức: co nhẹ bảng kéo khối chữ ký về trang 2 (tổng 2 trang), chuẩn hóa tên GV ra đề
- HDC Đề dự phòng: chuẩn hóa tên GV ra đề (tổng 2 trang)
"""
import os
import zipfile
import shutil
import docx
from docx.shared import Pt
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls
from PIL import Image
import win32com.client
import pymupdf

SRC_DIR = os.path.abspath(r'TROLYTHIEN\4_DUYET_DE\Dau_vao\09.12 - Tham dinh de Toan 8\KIỂM TRA TOÁN 8 CKI')
DST_DIR = os.path.abspath(r'TROLYTHIEN\4_DUYET_DE\Ket_qua\09.12\Da_Chinh_Sua_Toan_8')
TEMP_DIR = os.path.abspath(r'TROLYTHIEN\TEMP\09.12\toan8')
PNG_DIR = os.path.join(TEMP_DIR, 'png_fixed')
os.makedirs(DST_DIR, exist_ok=True)
os.makedirs(PNG_DIR, exist_ok=True)


def clean_image2_square(img_bytes_path, out_path):
    """Locate and erase the stray small black square □ inside image2.png below MN."""
    im = Image.open(img_bytes_path).convert('RGBA')
    w, h = im.size
    # In image2.png, the stray square is located in the interior region:
    # roughly x in [0.22*w, 0.34*w], y in [0.52*h, 0.65*h] (safely inside triangle, clear of AB and MN!)
    px = im.load()
    x0, x1 = int(0.24 * w), int(0.33 * w)
    y0, y1 = int(0.53 * h), int(0.64 * h)
    for y in range(y0, y1):
        for x in range(x0, x1):
            px[x, y] = (255, 255, 255, 255)
    im.save(out_path)
    print(f'[IMG CLEAN] Cleaned stray square in image2.png ({w}x{h}) rect=({x0},{y0})-({x1},{y1})')


def set_table_borders(table, val='single', sz='4', color='000000'):
    tblPr = table._tbl.tblPr
    for old in tblPr.xpath('./w:tblBorders'):
        tblPr.remove(old)
    tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:right w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        '</w:tblBorders>'
    ))


def make_omml_angle(letters='BAC'):
    """Create native Word Equation OMML for \widehat{BAC}."""
    m_ns = 'http://schemas.openxmlformats.org/officeDocument/2006/math'
    w_ns = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
    xml = (
        f'<m:oMath xmlns:m="{m_ns}" xmlns:w="{w_ns}">'
        '<m:acc>'
        '<m:accPr><m:chr m:val="&#x0302;"/></m:accPr>'
        '<m:e>'
        '<m:r>'
        '<w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math"/><w:sz w:val="24"/></w:rPr>'
        f'<m:t>{letters}</m:t>'
        '</m:r>'
        '</m:e>'
        '</m:acc>'
        '</m:oMath>'
    )
    return parse_xml(xml)


def unify_font_tnr(doc):
    """Đồng nhất 100% font Times New Roman trên toàn bộ đoạn văn và ô bảng (không đụng <m:oMath>)."""
    w_ns = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'

    def fix_p(p):
        for r in p.runs:
            r.font.name = 'Times New Roman'
            rPr = r._r.get_or_add_rPr()
            for rf in rPr.xpath('./w:rFonts'):
                rPr.remove(rf)
            rPr.insert(0, parse_xml(
                f'<w:rFonts xmlns:w="{w_ns}" w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/>'
            ))

    for p in doc.paragraphs:
        fix_p(p)
    for tbl in doc.tables:
        for row in tbl.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    fix_p(p)


def fix_de_chinh_thuc():
    fn = 'kiemtra_Cuối_HKI_Toan_8_2026_2027 chính thức.docx'
    doc = docx.Document(os.path.join(SRC_DIR, fn))

    # Fix spacing in Bài 1, Bài 2, Bài 3 cleanly
    import re
    for p in doc.paragraphs:
        txt = p.text
        if '2,25điểm' in txt or '1,25điểm' in txt or '(1 điểm)' in txt:
            new_txt = txt.replace('2,25điểm', '2,25 điểm').replace('1,25điểm', '1,25 điểm').replace('(1 điểm)', '(1,0 điểm)')
            m = re.match(r'^(Bài \d+)(.*)$', new_txt, re.DOTALL)
            if m:
                p.clear()
                r1 = p.add_run(m.group(1))
                r1.bold = True
                r1.font.size = Pt(12)
                r2 = p.add_run(m.group(2))
                r2.bold = False
                r2.font.size = Pt(12)

    # Replace plain "góc BAC" in Bài 5 (TABLE 4 R0 C0) with "góc " + OMML \widehat{BAC}
    cell = doc.tables[4].rows[0].cells[0]
    for p in cell.paragraphs:
        if 'góc BAC' in p.text:
            for r in p.runs:
                if 'BAC' in r.text:
                    idx = r.text.find('BAC')
                    before = r.text[:idx]
                    after = r.text[idx + 3:]
                    r.text = before
                    omath = make_omml_angle('BAC')
                    r._r.addnext(omath)
                    if after:
                        new_r = parse_xml(
                            f'<w:r {nsdecls("w")}>'
                            '<w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman"/><w:sz w:val="24"/></w:rPr>'
                            f'<w:t xml:space="preserve">{after}</w:t></w:r>'
                        )
                        omath.addnext(new_r)
                    break

    # Keep Câu 11 together on page 2 (avoid splitting Câu 11 prompt on p1 and A,B,C,D on p2)
    for p in doc.paragraphs:
        if p.text.strip().startswith('Câu 11.'):
            p.paragraph_format.page_break_before = True
            break

    unify_font_tnr(doc)
    out_p = os.path.join(DST_DIR, fn)
    doc.save(out_p)
    print(f'[FIXED] {out_p}')


def fix_de_du_phong():
    fn = 'kiemtra_Cuối_HKI_Toan_8_2026_2027 dự phòng.docx'
    src_p = os.path.join(SRC_DIR, fn)
    tmp_p = os.path.join(TEMP_DIR, 'dp_stage1.docx')
    out_p = os.path.join(DST_DIR, fn)

    doc = docx.Document(src_p)
    # 1. Frame top header table (TABLE 0) to match Đề chính thức
    set_table_borders(doc.tables[0], val='single', sz='4', color='000000')
    # 2. Remove stray faint borders on layout tables (TABLE 1 Câu 7, TABLE 2 Bài 3, TABLE 3 Bài 5)
    for ti in range(1, len(doc.tables)):
        set_table_borders(doc.tables[ti], val='none', sz='0', color='auto')

    # 3. Slightly reduce top/bottom margins & keep Câu 11 together (never split across pages!)
    sec = doc.sections[0]
    sec.top_margin = Pt(28)
    sec.bottom_margin = Pt(28)
    for p in doc.paragraphs:
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0.5)
        p.paragraph_format.line_spacing = 1.02
    for i, p in enumerate(doc.paragraphs):
        if p.text.strip().startswith('Câu 11.'):
            for k in range(i, min(i + 4, len(doc.paragraphs))):
                doc.paragraphs[k].paragraph_format.keep_with_next = True
            break

    unify_font_tnr(doc)
    doc.save(tmp_p)

    # 4. Replace word/media/image2.png with cleaned version inside the docx zip
    raw_img2 = os.path.join(TEMP_DIR, 'media_dp', 'image2.png')
    clean_img2 = os.path.join(TEMP_DIR, 'image2_clean.png')
    clean_image2_square(raw_img2, clean_img2)

    with zipfile.ZipFile(tmp_p, 'r') as zin, zipfile.ZipFile(out_p, 'w', zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            if item.filename == 'word/media/image2.png':
                zout.write(clean_img2, item.filename)
            else:
                zout.writestr(item, zin.read(item.filename))
    print(f'[FIXED] {out_p}')


def fix_hdc(fn, tighten_for_2_pages=False):
    doc = docx.Document(os.path.join(SRC_DIR, fn))

    # Clean signature table: put only Lê Thị Bình under Giáo viên ra đề
    sig_tbl = doc.tables[-1]
    for row in sig_tbl.rows:
        for cell in row.cells:
            for p in cell.paragraphs:
                if 'Lê Thị Bình' in p.text and 'Trần Long Hải' in p.text:
                    for r in p.runs:
                        if 'Trần Long Hải' in r.text:
                            r.text = r.text.replace('Trần Long Hải', '').rstrip()
                    # Also strip trailing spaces
                    full = p.text.strip()
                    if full == 'Lê Thị Bình':
                        p.clear()
                        r = p.add_run('Lê Thị Bình')
                        r.font.name = 'Times New Roman'
                        r.font.size = Pt(13)
                        r.bold = True

    # Fix Bài 4.2b in HDC Đề chính thức: "hai đường chéo AM và BM" -> "AM và BE", un-bold "Vậy"
    if 'chính thức' in fn:
        m_ns = '{http://schemas.openxmlformats.org/officeDocument/2006/math}'
        for tbl in doc.tables:
            for row in tbl.rows:
                for cell in row.cells:
                    for p in cell.paragraphs:
                        if 'hai đường chéo' in p.text and 'trung điểm' in p.text:
                            for mt in p._p.iter(f'{m_ns}t'):
                                if mt.text and 'BM' in mt.text:
                                    mt.text = mt.text.replace('BM', 'BE')
                                    print('[FIXED 4.2b OMML] BM -> BE')
                            for r in p.runs:
                                if 'BM' in r.text:
                                    r.text = r.text.replace('BM', 'BE')
                        if 'thẳng hàng' in p.text:
                            for r in p.runs:
                                if r.bold:
                                    r.bold = False

    if tighten_for_2_pages:
        # Remove empty paragraphs between Chú thích and signature table so BAN GIÁM HIỆU fits cleanly on page 2!
        del_p = []
        for i, p in enumerate(doc.paragraphs):
            if i >= 10 and not p.text.strip():
                del_p.append(p)
        for p in del_p:
            p._element.getparent().remove(p._element)
        sec = doc.sections[0]
        sec.top_margin = Pt(32)
        sec.bottom_margin = Pt(28)
        for p in doc.paragraphs:
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.line_spacing = 1.04
        for tbl in doc.tables:
            for row in tbl.rows:
                for cell in row.cells:
                    for p in cell.paragraphs:
                        p.paragraph_format.space_before = Pt(0.5)
                        p.paragraph_format.space_after = Pt(0.5)
                        p.paragraph_format.line_spacing = 1.04

    # Keep Câu 11 together on page 2 (avoid splitting Câu 11 prompt on p1 and A,B,C,D on p2)
    for p in doc.paragraphs:
        if p.text.strip().startswith('Câu 11.'):
            p.paragraph_format.page_break_before = True
            break

    unify_font_tnr(doc)
    out_p = os.path.join(DST_DIR, fn)
    doc.save(out_p)
    print(f'[FIXED] {out_p}')


if __name__ == '__main__':
    fix_de_chinh_thuc()
    fix_de_du_phong()
    fix_hdc('HDC_TOAN8_KiemtraCK_1 đề chính thức.docx', tighten_for_2_pages=True)
    fix_hdc('HDC_TOAN8_KiemtraCK_1 đề dự phòng.docx', tighten_for_2_pages=False)

    # Export all 4 fixed files to PDF & PNG via Word COM for visual verification!
    files = [
        ('DE_CT', 'kiemtra_Cuối_HKI_Toan_8_2026_2027 chính thức.docx'),
        ('DE_DP', 'kiemtra_Cuối_HKI_Toan_8_2026_2027 dự phòng.docx'),
        ('HDC_CT', 'HDC_TOAN8_KiemtraCK_1 đề chính thức.docx'),
        ('HDC_DP', 'HDC_TOAN8_KiemtraCK_1 đề dự phòng.docx'),
    ]
    word = win32com.client.DispatchEx('Word.Application')
    word.Visible = False
    word.DisplayAlerts = 0
    try:
        for tag, fn in files:
            src = os.path.join(DST_DIR, fn)
            pdf_p = os.path.join(TEMP_DIR, f'fixed_{tag}.pdf')
            d = word.Documents.Open(src, ReadOnly=True)
            d.ExportAsFixedFormat(pdf_p, 17)
            d.Close(False)
            pdf = pymupdf.open(pdf_p)
            print(f'[PDF FIXED] {tag}: {len(pdf)} pages')
            for pi in range(len(pdf)):
                pdf[pi].get_pixmap(dpi=130).save(os.path.join(PNG_DIR, f'{tag}_p{pi+1:02d}.png'))
            pdf.close()
    finally:
        word.Quit()
    print('ALL 4 TOAN 8 FILES FIXED & RENDERED!')
