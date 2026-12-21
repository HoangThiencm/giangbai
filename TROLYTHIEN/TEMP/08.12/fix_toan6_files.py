# -*- coding: utf-8 -*-
import os, zipfile
from docx import Document
from docx.shared import Pt, Mm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls

SRC_MT = r"TROLYTHIEN\4_DUYET_DE\Dau_vao\08.12-Tham dinh Toan 6\MA_ TRẬN_ CKI_TOÁN_ 6_2026_2027.docx"
SRC_DC = r"TROLYTHIEN\TEMP\08.12\toan6_pdf\F2_conv.docx"
OUT = r"TROLYTHIEN\4_DUYET_DE\Ket_qua\08.12\Da_Chinh_Sua_Toan_6"
os.makedirs(OUT, exist_ok=True)

def replace_in_runs_only(p, old, new):
    for r in p.runs:
        if old in r.text:
            r.text = r.text.replace(old, new)
            return True
    runs = p.runs
    for i in range(len(runs) - 1):
        combined = runs[i].text + runs[i + 1].text
        if old in combined:
            idx = combined.index(old)
            runs[i].text = combined[:idx] + new
            runs[i + 1].text = combined[idx + len(old):]
            return True
    return False

def unique_cells(row):
    out, prev = [], None
    for c in row.cells:
        if prev is not None and c._tc is prev: continue
        prev = c._tc
        out.append(c)
    return out

def set_cell_lines(cell, lines, bold=False, size=12, align=WD_ALIGN_PARAGRAPH.CENTER):
    p0 = cell.paragraphs[0]
    for ex in cell.paragraphs[1:]:
        ex._element.getparent().remove(ex._element)
    p0.text = ""
    for li, line in enumerate(lines):
        tp = p0 if li == 0 else cell.add_paragraph()
        tp.alignment = align
        r = tp.add_run(line)
        r.font.name = "Times New Roman"; r.font.size = Pt(size); r.bold = bold

# =====================================================================
# 1. Fix MA_TRẬN_CKI_TOÁN_6_2026_2027
# =====================================================================
dst_mt = os.path.join(OUT, "MA_TRAN_CKI_TOAN_6_2026_2027_Chuan_Hoa.docx")
doc = Document(SRC_MT)

# Insert "I. MỤC TIÊU" before "1. Kiến thức:"
for p in doc.paragraphs:
    if p.text.strip().startswith("1. Kiến thức"):
        new_p = p.insert_paragraph_before()
        r = new_p.add_run("I. MỤC TIÊU")
        r.font.name = "Times New Roman"; r.font.size = Pt(13); r.bold = True
        break

t3 = doc.tables[2]
# R11: remove stray 'x'
for c in unique_cells(t3.rows[11]):
    for p in c.paragraphs:
        replace_in_runs_only(p, "các số nguyên.x", "các số nguyên.")

# R12 (CD 2 So nguyen, TH): add TL2d alongside TL1.b
cs12 = unique_cells(t3.rows[12])
# unique_cells in Table 3 rows: 0:TT, 1:CD, 2:DVKT, 3:YCCD, 4:NB, 5:TH, 6:VD, 7:VDC
set_cell_lines(cs12[5], ["TL1.b", "TL2d"], size=11)

# R21 (CD 3 Hinh phang, TH): keep only TN 11 & TL4a (remove TL2d, TL3b)
cs21 = unique_cells(t3.rows[21])
set_cell_lines(cs21[5], ["TN 11", "TL4a"], size=11)

# R23 (CD 4 Truc doi xung): add TL2c to NB (col 4), clear TL3a from TH (col 5)
cs23 = unique_cells(t3.rows[23])
set_cell_lines(cs23[4], ["TN7,9", "TL2c"], size=11)
set_cell_lines(cs23[5], [""], size=11)

# R26 (CD 4 Tam doi xung): clear duplicate TL3a from TH (col 5)
cs26 = unique_cells(t3.rows[26])
set_cell_lines(cs26[5], [""], size=11)

# Delete blank rows R25, R24, R14 (in reverse order)
for ri in (25, 24, 14):
    tr = t3.rows[ri]._tr
    t3._tbl.remove(tr)

# Table 4 (Signatures): fill Hoàng Tấn Thiên in DUYỆT CỦA TỔ TRƯỞNG
t4 = doc.tables[3]
c_tt = unique_cells(t4.rows[1])[0]
if not c_tt.text.strip():
    p = c_tt.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("Hoàng Tấn Thiên")
    r.font.name = "Times New Roman"; r.font.size = Pt(13); r.bold = True

doc.save(dst_mt)
print("FIXED:", dst_mt)

# =====================================================================
# 2. Fix DE_CUONG_CKI_TOAN_6 (100% run-safe + OMML/OLE preserving)
# =====================================================================
dst_dc = os.path.join(OUT, "ĐỀ_CƯƠNG_CKI_TOÁN_6_2026-2027_Chuan_Hoa.docx")
with zipfile.ZipFile(SRC_DC) as z:
    xb = z.read("word/document.xml").decode("utf-8", "ignore")
    before = (xb.count("oMath"), xb.count("OLEObject"), len([n for n in z.namelist() if n.startswith("word/media/")]))

doc2 = Document(SRC_DC)
M_T = "{http://schemas.openxmlformats.org/officeDocument/2006/math}t"

for p in doc2.paragraphs:
    t = p.text
    # 1. Bai 11: -29°C -> -39°C (check both plain runs and m:t)
    if "Nam Cực" in t or "Sau 7 ngày" in t or "trung bình mỗi ngày" in t:
        replace_in_runs_only(p, "29", "39")
        for mt in p._p.iter(M_T):
            if mt.text and "29" in mt.text:
                mt.text = mt.text.replace("29", "39")

    # 2. De 2 Cau 3: C. 514 -> C. 614
    if "A. 218" in t and "514" in t:
        replace_in_runs_only(p, "514", "614")

    # 3. De 2 Cau 12: B. 2°C -> B. -2°C (avoiding C. 2°C)
    if "A. -6" in t and "B. 2" in t:
        replace_in_runs_only(p, "B. 2", "B. -2")

    # 4. De 1 Bai 1a: x ∈ N / 5 -> x ∈ ℕ | 5
    if "5 ≤ x < 12" in t or "5" in t and "12" in t and "N /" in t:
        replace_in_runs_only(p, "N /", "ℕ |")

    # 5. De 1 Bai 4: ngăn.Tính -> ngăn. Tính
    if "ngăn.Tính" in t:
        replace_in_runs_only(p, "ngăn.Tính", "ngăn. Tính")

# Add clean borderless 2-column signature block at end
stbl = doc2.add_table(rows=2, cols=2)
stbl.alignment = WD_TABLE_ALIGNMENT.CENTER
stbl._tbl.tblPr.append(parse_xml(
    f'<w:tblBorders {nsdecls("w")}>'
    '<w:top w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
    '<w:left w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
    '<w:bottom w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
    '<w:right w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
    '<w:insideH w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
    '<w:insideV w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
    '</w:tblBorders>'
))
for i, (h, n) in enumerate([("TỔ TRƯỞNG CHUYÊN MÔN", "Hoàng Tấn Thiên"), ("GIÁO VIÊN RA ĐỀ CƯƠNG", "Nguyễn Thị Thảo")]):
    c0 = stbl.rows[0].cells[i]; c0.width = Mm(82)
    p0 = c0.paragraphs[0]; p0.alignment = WD_ALIGN_PARAGRAPH.CENTER; p0.paragraph_format.space_before = Pt(10); p0.paragraph_format.space_after = Pt(36)
    r0 = p0.add_run(h); r0.font.name = "Times New Roman"; r0.font.size = Pt(12); r0.bold = True
    c1 = stbl.rows[1].cells[i]; c1.width = Mm(82)
    p1 = c1.paragraphs[0]; p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r1 = p1.add_run(n); r1.font.name = "Times New Roman"; r1.font.size = Pt(13); r1.bold = True

doc2.save(dst_dc)
with zipfile.ZipFile(dst_dc) as z:
    xa = z.read("word/document.xml").decode("utf-8", "ignore")
    after = (xa.count("oMath"), xa.count("OLEObject"), len([n for n in z.namelist() if n.startswith("word/media/")]))

print("FIXED:", dst_dc)
print("DC stats before -> after:", before, "->", after)
# Verify key text changes
d_chk = Document(dst_dc)
txt_all = "\n".join(p.text for p in d_chk.paragraphs)
print("Checks: 514 left =", "514" in txt_all, "| B. -2 =", "B. -2" in txt_all, "| ngăn. Tính =", "ngăn. Tính" in txt_all)
