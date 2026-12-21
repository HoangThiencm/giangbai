# -*- coding: utf-8 -*-
import os
from docx import Document
from docx.shared import Pt
from docx.oxml.ns import qn

SRC = r"TROLYTHIEN\4_DUYET_DE\Dau_vao\08.12-Tham dinh Toan 8"
OUT = r"TROLYTHIEN\4_DUYET_DE\Ket_qua\08.12\Da_Chinh_Sua_Toan_8"
os.makedirs(OUT, exist_ok=True)

def replace_in_runs_only(p, old, new):
    """Safe run-level replacement: NEVER clears p.text, preserves 100% oMath & OLEObject."""
    for r in p.runs:
        if old in r.text:
            r.text = r.text.replace(old, new)
            return True
    # Check adjacent plain text runs (no drawing/object inside)
    runs = p.runs
    for i in range(len(runs) - 1):
        combined = runs[i].text + runs[i + 1].text
        if old in combined:
            idx = combined.index(old)
            before = combined[:idx]
            after = combined[idx + len(old):]
            runs[i].text = before + new
            runs[i + 1].text = after
            return True
    return False

def unique_cells(row):
    out, prev = [], None
    for c in row.cells:
        if prev is not None and c._tc is prev:
            continue
        prev = c._tc
        out.append(c)
    return out

# 1. Fix Matran_TOAN8
src_mt = os.path.join(SRC, "Matran_TOAN8_KiemtraCK_1-2026-2027 (1).docx")
dst_mt = os.path.join(OUT, "Matran_TOAN8_KiemtraCK_1-2026-2027_Chuan_Hoa.docx")
doc = Document(src_mt)

for p in doc.paragraphs:
    t = p.text.strip()
    if "phân tích đa thức thành nhân tử phân tích đa thức thành nhân tử" in t:
        replace_in_runs_only(p, "phân tích đa thức thành nhân tử phân tích đa thức thành nhân tử", "phân tích đa thức thành nhân tử")
    if "Nhận dấu hiệu nhận biết" in t:
        replace_in_runs_only(p, "Nhận dấu hiệu nhận biết", "Nhận biết được dấu hiệu nhận biết")
    if t == "KHUNG MA TRẬN":
        # Remove auto-numbering numPr that shows "I." and prepend "II. "
        pPr = p._p.find(qn('w:pPr'))
        if pPr is not None:
            numPr = pPr.find(qn('w:numPr'))
            if numPr is not None:
                pPr.remove(numPr)
        if p.runs:
            p.runs[0].text = "II. " + p.runs[0].text
    if t.startswith("II. BẢN MÔ TẢ"):
        replace_in_runs_only(p, "II. BẢN MÔ TẢ", "III. BẢN MÔ TẢ")

# Table 2 (Khung Ma tran) R5: "27,5%)" -> "(27,5%)"
t2 = doc.tables[1]
for p in unique_cells(t2.rows[5])[-1].paragraphs:
    if "27,5%)" in p.text and "(27,5%)" not in p.text:
        replace_in_runs_only(p, "27,5%)", "(27,5%)")

# Table 3 (Ban dac ta): move Bài 1a to R2 NB, Bài 1b to R5 NB
t3 = doc.tables[2]
for c in unique_cells(t3.rows[2]):
    if "Câu 5" in c.text and "Bài 1a" not in c.text:
        np = c.add_paragraph()
        np.alignment = c.paragraphs[0].alignment
        r = np.add_run("Bài 1a")
        r.font.name = "Times New Roman"; r.font.size = Pt(13); r.bold = True
for c in unique_cells(t3.rows[3]):
    if c.text.strip() == "Bài 1b":
        c.paragraphs[0].text = ""

for c in unique_cells(t3.rows[5]):
    if "Câu 4" in c.text and "Bài 1b" not in c.text:
        np = c.add_paragraph()
        np.alignment = c.paragraphs[0].alignment
        r = np.add_run("Bài 1b")
        r.font.name = "Times New Roman"; r.font.size = Pt(13); r.bold = True
for c in unique_cells(t3.rows[6]):
    if c.text.strip() == "Bài 1a":
        c.paragraphs[0].text = ""

for c in unique_cells(t3.rows[11]):
    for p in c.paragraphs:
        replace_in_runs_only(p, "vàdấu hiệu", "và dấu hiệu")
        replace_in_runs_only(p, "tính chất của chữ nhật", "tính chất của hình chữ nhật")

# Remove trailing empty paragraphs after signature table
body = doc.element.body
for el in reversed(list(body)):
    if el.tag.endswith('sectPr'):
        continue
    if el.tag.endswith('p'):
        txt = ''.join(t.text or '' for t in el.iter('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t')).strip()
        if not txt:
            body.remove(el)
            continue
    break

doc.save(dst_mt)
print("FIXED:", dst_mt)

# 2. Fix De cuong Toan 8 (100% run-safe — zero OLE/oMath touched)
src_dc = os.path.join(SRC, "Đề cương Toán 8 cuối HKI NH 2026-2027.docx")
dst_dc = os.path.join(OUT, "Đề cương Toán 8 cuối HKI NH 2026-2027_Chuan_Hoa.docx")
doc2 = Document(src_dc)

for p in doc2.paragraphs:
    t = p.text
    if "tìm bậc của đơn thức" in t:
        replace_in_runs_only(p, "? tìm bậc", "? Tìm bậc")
        replace_in_runs_only(p, "tìm bậc", "Tìm bậc")
    if "Bài 3." in t and "(AB < AC)" in t:
        replace_in_runs_only(p, " (AB < AC)", "")
    if "a)Thực hiện" in t:
        replace_in_runs_only(p, "a)Thực hiện", "a) Thực hiện")
    if "Gọi M, N lần lượt là trung điểm của AB, BC." in t:
        replace_in_runs_only(p, "Gọi M, N lần lượt là trung điểm của AB, BC.", "Gọi M là trung điểm của AB.")

doc2.save(dst_dc)
print("FIXED:", dst_dc)
