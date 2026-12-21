# -*- coding: utf-8 -*-
import os, shutil, docx
from docx.shared import Cm, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls
import win32com.client, pymupdf

SRC = os.path.abspath(r'TROLYTHIEN\4_DUYET_DE\Dau_vao\09.12-tham dinh de thi toan 6\TOAN 6')
OUT = os.path.abspath(r'TROLYTHIEN\4_DUYET_DE\Ket_qua\09.12\Da_Chinh_Sua_Toan_6')
PNG = os.path.abspath(r'TROLYTHIEN\TEMP\09.12\png_fixed')
os.makedirs(OUT, exist_ok=True)
os.makedirs(PNG, exist_ok=True)

def set_no_borders(table):
    tblPr = table._tbl.tblPr
    for old in tblPr.xpath('./*[local-name()="tblBorders"]'):
        tblPr.remove(old)
    tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="none"/><w:left w:val="none"/><w:bottom w:val="none"/>'
        '<w:right w:val="none"/><w:insideH w:val="none"/><w:insideV w:val="none"/>'
        '</w:tblBorders>'
    ))

def trim_trailing_empty_paras(doc):
    # Remove trailing empty paragraphs at end of body so no blank page appears
    body = doc._body._body
    while len(body) > 1:
        last = body[-1]
        if last.tag.endswith('}sectPr'):
            last = body[-2]
        if last.tag.endswith('}p') and not ''.join(last.itertext()).strip() and 'drawing' not in last.xml and 'pict' not in last.xml:
            body.remove(last)
        else:
            break

def tighten_for_2page_exam(doc, stop_before_text="I. PHẦN TRẮC NGHIỆM (3,0 điểm —"):
    sec = doc.sections[0]
    sec.top_margin = Cm(1.3)
    sec.bottom_margin = Cm(1.3)
    sec.left_margin = Cm(1.7)
    sec.right_margin = Cm(1.6)
    for p in doc.paragraphs:
        if stop_before_text in p.text:
            break
        p.paragraph_format.space_before = Pt(0.5)
        p.paragraph_format.space_after = Pt(1.0)
        p.paragraph_format.line_spacing = 1.06

def fill_teacher_sig(sig_tbl, name="Nguyễn Thị Thảo"):
    # Find cell with GIÁO VIÊN and put name in row below in same column
    gv_col = None
    for ri, row in enumerate(sig_tbl.rows):
        for ci, cell in enumerate(row.cells):
            if "GIÁO VIÊN" in cell.text.upper():
                gv_col = ci
                break
        if gv_col is not None:
            break
    if gv_col is not None and len(sig_tbl.rows) >= 2:
        c_target = sig_tbl.rows[1].cells[gv_col]
        if not c_target.text.strip() or '...' in c_target.text:
            p = c_target.paragraphs[-1]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.clear()
            r = p.add_run("\n\n" + name)
            r.font.name = "Times New Roman"; r.font.size = Pt(12); r.bold = True

# ==============================================================================
# 1. FIX ĐỀ CHÍNH THỨC
# ==============================================================================
ct_src = os.path.join(SRC, 'ĐỀ_CHÍNH_THỨC_HDC_CKI_TOÁN_6_2026_2027.docx')
ct_out = os.path.join(OUT, 'ĐỀ_CHÍNH_THỨC_HDC_CKI_TOÁN_6_2026_2027_Chuan_Hoa.docx')
doc_ct = docx.Document(ct_src)

# Fix Câu 2 spacing (TABLE 2)
t2 = doc_ct.tables[2]
for ci, txt in enumerate(["A. {1; 19}.", "B. {-1; -19}.", "C. {-19; -1; 1; 19}.", "D. {0; 19; 38; ...}."]):
    p = t2.cell(0, ci).paragraphs[0]
    p.clear()
    r1 = p.add_run(txt[:2]); r1.font.name = "Times New Roman"; r1.font.size = Pt(12); r1.bold = True
    r2 = p.add_run(txt[2:]); r2.font.name = "Times New Roman"; r2.font.size = Pt(12)

# Fix HDC Bài 2c (TABLE 16, R9 & R10) -> Hình 1, 3, 4 & Hình 2, 4!
t_hdc = doc_ct.tables[16]
for ri in range(len(t_hdc.rows)):
    c1 = t_hdc.rows[ri].cells[1]
    if "Hình A, Hình C, Hình D" in c1.text:
        p = c1.paragraphs[0]; p.clear()
        r = p.add_run("Các hình có trục đối xứng là: Hình 1, Hình 3, Hình 4.")
        r.font.name = "Times New Roman"; r.font.size = Pt(11.5)
    elif "Hình A, Hình B, Hình D" in c1.text:
        p = c1.paragraphs[0]; p.clear()
        r = p.add_run("Các hình có tâm đối xứng là: Hình 2, Hình 4.")
        r.font.name = "Times New Roman"; r.font.size = Pt(11.5)

tighten_for_2page_exam(doc_ct)
fill_teacher_sig(doc_ct.tables[-1], "Nguyễn Thị Thảo")
trim_trailing_empty_paras(doc_ct)
doc_ct.save(ct_out)
print("Fixed CT:", ct_out)

# ==============================================================================
# 2. FIX ĐỀ DỰ PHÒNG
# ==============================================================================
dp_src = os.path.join(SRC, 'ĐỀ_DỰ_PHÒNG_HDC_CKI_TOÁN_6_2026_2027.docx')
dp_out = os.path.join(OUT, 'ĐỀ_DỰ_PHÒNG_HDC_CKI_TOÁN_6_2026_2027_Chuan_Hoa.docx')
doc_dp = docx.Document(dp_src)

# Fix Câu 2 stem spacing
for p in doc_dp.paragraphs:
    if p.text.startswith("Câu 2.Tập hợp"):
        for r in p.runs:
            if "Câu 2." in r.text and not r.text.endswith(" "):
                r.text = r.text.replace("Câu 2.", "Câu 2. ")
            elif r.text.startswith("Tập hợp"):
                pass

# Fix Câu 2 options (TABLE 2): FATAL ERROR A. {-23;-1;1;-23} -> A. {-23; -1; 1; 23}.
t2_dp = doc_dp.tables[2]
for ci, txt in enumerate(["A. {-23; -1; 1; 23}.", "B. {-1; -23}.", "C. {1; 23}.", "D. {0; 23; 46; ...}."]):
    p = t2_dp.cell(0, ci).paragraphs[0]
    p.clear()
    r1 = p.add_run(txt[:2]); r1.font.name = "Times New Roman"; r1.font.size = Pt(12); r1.bold = True
    r2 = p.add_run(txt[2:]); r2.font.name = "Times New Roman"; r2.font.size = Pt(12)

tighten_for_2page_exam(doc_dp)
fill_teacher_sig(doc_dp.tables[-1], "Nguyễn Thị Thảo")
trim_trailing_empty_paras(doc_dp)
doc_dp.save(dp_out)
print("Fixed DP:", dp_out)

# ==============================================================================
# 3. FIX ĐỀ HÒA NHẬP (HSHN)
# ==============================================================================
hn_src = os.path.join(SRC, 'ĐỀ_HSHN_HDC_TOÁN_6_CKI_2026_2027.docx')
hn_out = os.path.join(OUT, 'ĐỀ_HSHN_HDC_TOÁN_6_CKI_2026_2027_Chuan_Hoa.docx')
doc_hn = docx.Document(hn_src)

# Remove black borders on Bài 3 table (TABLE 7)
set_no_borders(doc_hn.tables[7])
tighten_for_2page_exam(doc_hn, stop_before_text="I. PHẦN TRẮC NGHIỆM (3,0 điểm —")
# Ensure clean page break right after HẾT so HDC masthead starts on page 2
for p in doc_hn.paragraphs:
    if "HẾT" in p.text:
        p.add_run().add_break(docx.enum.text.WD_BREAK.PAGE)
        break
# Also clean stray dots row in signature table and fill teacher name
sig_hn = doc_hn.tables[-1]
if len(sig_hn.rows) >= 3:
    for c in sig_hn.rows[2].cells:
        if '...' in c.text:
            c.paragraphs[0].clear()
fill_teacher_sig(sig_hn, "Nguyễn Thị Thảo")
trim_trailing_empty_paras(doc_hn)
doc_hn.save(hn_out)
print("Fixed HN:", hn_out)

# Export all 3 fixed files to PDF -> PNG to verify page counts & visual perfection!
word = win32com.client.DispatchEx("Word.Application")
word.Visible = False; word.DisplayAlerts = 0
try:
    for tag, path in [("CT_fix", ct_out), ("DP_fix", dp_out), ("HN_fix", hn_out)]:
        pdf_p = os.path.join(PNG, f"{tag}.pdf")
        d = word.Documents.Open(path, ReadOnly=True)
        d.ExportAsFixedFormat(pdf_p, 17)
        d.Close(False)
        pdf = pymupdf.open(pdf_p)
        print(f"[{tag}] total pages = {len(pdf)}")
        for pi in range(len(pdf)):
            pdf[pi].get_pixmap(dpi=125).save(os.path.join(PNG, f"{tag}_p{pi+1:02d}.png"))
        pdf.close()
finally:
    word.Quit()
print("ALL 3 FIXED EXAMS RENDERED!")
