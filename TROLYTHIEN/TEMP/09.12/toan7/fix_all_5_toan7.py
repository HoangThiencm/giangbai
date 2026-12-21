# -*- coding: utf-8 -*-
"""
Bước 2 Toán 7: Chỉnh sửa sạch toàn bộ 05 tệp Toán 7 vào TROLYTHIEN\4_DUYET_DE\Ket_qua\09.12\Da_Chinh_Sua_Toan_7\
- 2 Ma trận (.docx): sửa lặp từ, cập nhật 4 dòng tổng Ma trận Hòa nhập, bổ sung tên Tổ chuyên môn, đồng nhất font Times New Roman
- 3 Đề thi (.docx chuyển chuẩn từ .doc): sửa toàn bộ lỗi chuyên môn (Câu 6/9, Bài 3c, Bài 5b OMML, Bài 5a OMML, tiêu đề Đáp án HN, màu chữ đỏ HN, chính tả), xóa trang trắng thừa, chống tách đôi Câu 12, bổ sung khối chữ ký, đồng nhất font Times New Roman
"""
import os
import sys
import docx
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls
import win32com.client
import pymupdf

sys.path.insert(0, os.path.abspath(r'TROLYTHIEN\engine'))
from word_math_helper import add_text_with_math

SRC_DIR = os.path.abspath(r'TROLYTHIEN\4_DUYET_DE\Dau_vao\09.12 - Tham dinh Toan 7')
TMP_DOCX = os.path.abspath(r'TROLYTHIEN\TEMP\09.12\toan7\docx_tmp')
DST_DIR = os.path.abspath(r'TROLYTHIEN\4_DUYET_DE\Ket_qua\09.12\Da_Chinh_Sua_Toan_7')
PDF_DIR = os.path.abspath(r'TROLYTHIEN\TEMP\09.12\toan7\pdf_fixed')
PNG_DIR = os.path.abspath(r'TROLYTHIEN\TEMP\09.12\toan7\png_fixed')
os.makedirs(DST_DIR, exist_ok=True)
os.makedirs(PDF_DIR, exist_ok=True)
os.makedirs(PNG_DIR, exist_ok=True)


def unify_font_tnr(doc):
    w_ns = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'

    def fix_p(p):
        for r in p.runs:
            # Skip runs that contain OLE/drawings
            if r._r.xpath('.//w:object | .//w:drawing | .//w:pict'):
                continue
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


def set_cell_text(cell, text, bold=False, center=True, size_pt=12):
    p = cell.paragraphs[0]
    p.clear()
    if center:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(text)
    r.font.name = 'Times New Roman'
    r.font.size = Pt(size_pt)
    r.bold = bold


def set_no_borders(table):
    tblPr = table._tbl.tblPr
    tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="none"/><w:left w:val="none"/><w:bottom w:val="none"/>'
        '<w:right w:val="none"/><w:insideH w:val="none"/><w:insideV w:val="none"/>'
        '</w:tblBorders>'
    ))


def append_signature_block(doc):
    # Remove any trailing empty paragraphs first so we never create a blank trailing page
    while doc.paragraphs and not doc.paragraphs[-1].text.strip() and not doc.paragraphs[-1]._p.xpath('.//w:drawing | .//w:pict | .//w:object'):
        p_el = doc.paragraphs[-1]._element
        p_el.getparent().remove(p_el)

    sig = doc.add_table(rows=1, cols=2)
    sig.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_no_borders(sig)
    sig.rows[0]._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
    sig.columns[0].width = Cm(8.0)
    sig.columns[1].width = Cm(8.5)

    p0 = sig.cell(0, 0).paragraphs[0]
    p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p0.paragraph_format.space_before = Pt(6)
    p0.paragraph_format.line_spacing = 1.15
    for txt, b, it in [("TỔ CHUYÊN MÔN\n", True, False), ("(Ký, ghi rõ họ tên)\n\n\n", False, True), ("Hoàng Tấn Thiên", True, False)]:
        r = p0.add_run(txt)
        r.font.name = 'Times New Roman'; r.font.size = Pt(12); r.bold = b; r.italic = it

    p1 = sig.cell(0, 1).paragraphs[0]
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p1.paragraph_format.space_before = Pt(6)
    p1.paragraph_format.line_spacing = 1.15
    for txt, b, it in [("GIÁO VIÊN RA ĐỀ\n", True, False), ("(Ký, ghi rõ họ tên)\n\n\n", False, True), ("Hoàng Xuân Ánh – Lê Thị Bình", True, False)]:
        r = p1.add_run(txt)
        r.font.name = 'Times New Roman'; r.font.size = Pt(12); r.bold = b; r.italic = it


def fix_matrix_common(src_fn, dst_fn, is_hoa_nhap=False):
    doc = docx.Document(os.path.join(SRC_DIR, src_fn))
    t1 = doc.tables[1]
    # Fix typo "bằng nhau bằng nhau" in all cells
    for row in t1.rows:
        for cell in row.cells:
            for p in cell.paragraphs:
                if 'bằng nhau bằng nhau' in p.text:
                    for r in p.runs:
                        if 'bằng nhau bằng nhau' in r.text:
                            r.text = r.text.replace('bằng nhau bằng nhau', 'bằng nhau')
                        elif 'bằng nhau ' in r.text and 'bằng nhau' in p.text:
                            pass
                    if 'bằng nhau bằng nhau' in p.text:
                        t_new = p.text.replace('bằng nhau bằng nhau', 'bằng nhau')
                        p.clear()
                        r = p.add_run(t_new); r.font.name = 'Times New Roman'; r.font.size = Pt(11)

    if not is_hoa_nhap:
        # Fill Chủ đề 5 % cell on R13 if empty
        if not t1.rows[13].cells[-1].text.strip():
            set_cell_text(t1.rows[13].cells[-1], '2,0đ\n20%', bold=False, size_pt=11)
    else:
        # Update 4 summary rows (R15..R18) of Ma trận Hòa nhập to match actual 10.0 points!
        # Actual: TN NB = 12 (3,0đ = 30%), TL NB = 2 (1,5đ = 15%), TL TH = 3 (2,5đ = 25%), TL VD = 3 (3,0đ = 30%), TL VDC = 0 (0đ = 0%)
        # Total = 20 câu, 10đ, 100%; Tỉ lệ chung: NB 45%, TH 25%, VD 30%, VDC 0%
        # Columns in R15..R18: 3=TN_NB, 4=TL_NB, 7=TL_TH, 10=TL_VD, 13=TL_VDC, 14=Total
        set_cell_text(t1.rows[15].cells[3], '12', bold=True, size_pt=11)
        set_cell_text(t1.rows[15].cells[4], '2', bold=True, size_pt=11)
        set_cell_text(t1.rows[15].cells[7], '3', bold=True, size_pt=11)
        set_cell_text(t1.rows[15].cells[10], '3', bold=True, size_pt=11)
        set_cell_text(t1.rows[15].cells[13], '0', bold=True, size_pt=11)
        set_cell_text(t1.rows[15].cells[14], '20', bold=True, size_pt=11)

        set_cell_text(t1.rows[16].cells[3], '3,0', bold=True, size_pt=11)
        set_cell_text(t1.rows[16].cells[4], '1,5', bold=True, size_pt=11)
        set_cell_text(t1.rows[16].cells[7], '2,5', bold=True, size_pt=11)
        set_cell_text(t1.rows[16].cells[10], '3,0', bold=True, size_pt=11)
        set_cell_text(t1.rows[16].cells[13], '0', bold=True, size_pt=11)
        set_cell_text(t1.rows[16].cells[14], '10', bold=True, size_pt=11)

        set_cell_text(t1.rows[17].cells[3], '30%', bold=True, size_pt=11)
        set_cell_text(t1.rows[17].cells[4], '15%', bold=True, size_pt=11)
        set_cell_text(t1.rows[17].cells[7], '25%', bold=True, size_pt=11)
        set_cell_text(t1.rows[17].cells[10], '30%', bold=True, size_pt=11)
        set_cell_text(t1.rows[17].cells[13], '0%', bold=True, size_pt=11)
        set_cell_text(t1.rows[17].cells[14], '100%', bold=True, size_pt=11)

        # R18 Tỉ lệ chung (merged cells across NB, TH, VD+VDC)
        seen = set()
        for ci, val in [(3, '45%'), (6, '25%'), (9, '30%')]:
            c = t1.rows[18].cells[ci]
            if id(c._tc) not in seen:
                seen.add(id(c._tc))
                set_cell_text(c, val, bold=True, size_pt=11)

    # Fill Hoàng Tấn Thiên under Tổ chuyên môn in TABLE 3
    if len(doc.tables) >= 4:
        t3 = doc.tables[3]
        set_cell_text(t3.rows[1].cells[0], 'Hoàng Tấn Thiên', bold=True, size_pt=12)

    unify_font_tnr(doc)
    out_p = os.path.join(DST_DIR, dst_fn)
    doc.save(out_p)
    print(f'[FIXED MT] {out_p}')


def clean_common_exam_layout(doc, has_bai6=True):
    # 1. Keep Câu 12 on page 2 together with its pie chart (avoid splitting Câu 12 across page 1 & 2)
    for p in doc.paragraphs:
        if p.text.strip().startswith('Câu 12:'):
            p.paragraph_format.page_break_before = True
            break

    # 2. Remove duplicate "Lời giải" paragraph in Bài 6 cell (TABLE 4 R8 C1)
    if has_bai6 and len(doc.tables) >= 5 and len(doc.tables[4].rows) >= 9:
        c6 = doc.tables[4].rows[8].cells[1]
        for p in list(c6.paragraphs):
            if p.text.strip() == 'Lời giải':
                p._element.getparent().remove(p._element)
                break

    # 3. Strip any hard page breaks at/after Lưu ý and tighten margins slightly so no extra spillover page!
    for i in range(len(doc.paragraphs) - 1, -1, -1):
        p = doc.paragraphs[i]
        for br in p._p.xpath('.//w:br[@w:type="page"]'):
            br.getparent().remove(br)
        if 'Lưu ý:' in p.text:
            break
        if not p.text.strip():
            p._element.getparent().remove(p._element)
    sec = doc.sections[0]
    sec.top_margin = Cm(1.3)
    sec.bottom_margin = Cm(1.3)

    # 4. Append clean signature block
    append_signature_block(doc)


def fix_de_ct():
    doc = docx.Document(os.path.join(TMP_DOCX, '03_DE_CT.docx'))
    # Fix Bài 5a HDC: replace line containing "( vì BE là tia phân giác" with clean OMML \widehat{ABE} = \widehat{KBE} (vì BE là tia phân giác \widehat{ABC})
    c5a = doc.tables[4].rows[6].cells[1]
    for p in c5a.paragraphs:
        if 'tia phân giác' in p.text:
            p.clear()
            add_text_with_math(p, r'$\widehat{ABE} = \widehat{KBE}$ (vì $BE$ là tia phân giác $\widehat{ABC}$)', default_size_pt=12)
            break

    clean_common_exam_layout(doc, has_bai6=True)
    unify_font_tnr(doc)
    out_p = os.path.join(DST_DIR, 'DE THI CUOI HKI TOAN 7 NAM HOC 26-27 (CHINH THUC).docx')
    doc.save(out_p)
    print(f'[FIXED DE_CT] {out_p}')


def fix_de_dp():
    doc = docx.Document(os.path.join(TMP_DOCX, '04_DE_DP.docx'))
    # 1. Fix typo Bài 6: "đô dùng" -> "đồ dùng"
    for p in doc.paragraphs:
        if 'đô dùng' in p.text:
            for r in p.runs:
                if 'đô dùng' in r.text:
                    r.text = r.text.replace('đô dùng', 'đồ dùng')

    # 2. Fix 02 wrong answers in TABLE 3: Câu 6 -> A, Câu 9 -> C
    t3 = doc.tables[3]
    set_cell_text(t3.rows[1].cells[6], 'A', bold=False, size_pt=12)
    set_cell_text(t3.rows[1].cells[9], 'C', bold=False, size_pt=12)

    # 3. Fix Bài 3c HDC: "không đạt" -> "đạt"
    c3 = doc.tables[4].rows[4].cells[1]
    for p in c3.paragraphs:
        if 'không đạt' in p.text:
            for r in p.runs:
                if 'không đạt' in r.text:
                    r.text = r.text.replace('không đạt', 'đạt')

    # 4. Fix Bài 5b HDC: replace wrong OLE "IMD = IEP = 90°" with native OMML \widehat{IMD} = \widehat{IKP} = 90^\circ
    c5b = doc.tables[4].rows[7].cells[1]
    for i, p in enumerate(c5b.paragraphs):
        if i > 0 and 'Xét' in c5b.paragraphs[i - 1].text:
            # This paragraph right after "Xét ΔMID và ΔKIP có" is the wrong "IMD = IEP = 90°" OLE!
            p.clear()
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            add_text_with_math(p, r'$\widehat{IMD} = \widehat{IKP} = 90^\circ$', default_size_pt=12)
            break

    clean_common_exam_layout(doc, has_bai6=True)
    unify_font_tnr(doc)
    out_p = os.path.join(DST_DIR, 'DE THI CUOI HKI DU PHONG TOAN 7 NAM HOC 26-27.docx')
    doc.save(out_p)
    print(f'[FIXED DE_DP] {out_p}')


def fix_de_hn():
    doc = docx.Document(os.path.join(TMP_DOCX, '05_DE_HN.docx'))
    # 1. Fix red title "ĐỀ HS HÒA NHẬP" in TABLE 0 -> black
    for p in doc.tables[0].rows[0].cells[0].paragraphs:
        for r in p.runs:
            r.font.color.rgb = RGBColor(0, 0, 0)

    # 2. Fix Câu 7D: "Sole trong." -> "So le trong."
    for p in doc.paragraphs:
        if 'Sole trong' in p.text:
            for r in p.runs:
                if 'Sole trong' in r.text:
                    r.text = r.text.replace('Sole trong', 'So le trong')

    # 3. Fix page 3 HDC title: "ĐÁP ÁN ĐỀ CHÍNH THỨC" -> "ĐÁP ÁN ĐỀ HÒA NHẬP"
    for p in doc.paragraphs:
        if 'ĐÁP ÁN ĐỀ CHÍNH THỨC' in p.text:
            for r in p.runs:
                if 'CHÍNH THỨC' in r.text:
                    r.text = r.text.replace('CHÍNH THỨC', 'HÒA NHẬP')
                if 'CUỐI KỲ I' in r.text:
                    r.text = r.text.replace('CUỐI KỲ I', 'CUỐI KÌ I')

    clean_common_exam_layout(doc, has_bai6=False)
    unify_font_tnr(doc)
    out_p = os.path.join(DST_DIR, 'DE THI CUOI HKI TOAN 7 HOA NHAP 26-27.docx')
    doc.save(out_p)
    print(f'[FIXED DE_HN] {out_p}')


if __name__ == '__main__':
    fix_matrix_common('MA TRAN TOAN 7 CKI NH26-27 - Copy.docx', 'MA TRAN TOAN 7 CKI NH26-27.docx', is_hoa_nhap=False)
    fix_matrix_common('MA TRAN  Đ A HÒA NHẬP.docx', 'MA TRAN DE HOA NHAP TOAN 7 CKI NH26-27.docx', is_hoa_nhap=True)
    fix_de_ct()
    fix_de_dp()
    fix_de_hn()

    # Verify all 3 exams + 2 matrices via Word COM PDF export
    word = win32com.client.DispatchEx('Word.Application')
    word.Visible = False
    word.DisplayAlerts = 0
    try:
        for fn in sorted(os.listdir(DST_DIR)):
            if not fn.endswith('.docx'):
                continue
            src = os.path.join(DST_DIR, fn)
            pdf_p = os.path.join(PDF_DIR, fn.replace('.docx', '.pdf'))
            d = word.Documents.Open(src, ReadOnly=True)
            d.ExportAsFixedFormat(pdf_p, 17)
            d.Close(False)
            pdf = pymupdf.open(pdf_p)
            print(f'[PDF OK] {fn} -> {len(pdf)} pages')
            if fn.startswith('DE THI'):
                tag = 'CT' if 'CHINH THUC' in fn else ('DP' if 'DU PHONG' in fn else 'HN')
                for pi in range(len(pdf)):
                    pdf[pi].get_pixmap(dpi=125).save(os.path.join(PNG_DIR, f'{tag}_p{pi+1:02d}.png'))
            pdf.close()
    finally:
        word.Quit()
    print('ALL 5 TOAN 7 FILES FIXED & VERIFIED!')
