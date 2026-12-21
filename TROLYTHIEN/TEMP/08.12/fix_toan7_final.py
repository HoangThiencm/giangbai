# -*- coding: utf-8 -*-
import os, zipfile
from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

SRC_MT = r"TROLYTHIEN\4_DUYET_DE\Dau_vao\08.12-Tham dinh Toan 7\MA TRAN TOAN 7. CKI 26- 27.docx"
SRC_DC = r"TROLYTHIEN\TEMP\08.12\toan7_v2_pdf\DC_toan7_v2.docx"
OUT = r"TROLYTHIEN\4_DUYET_DE\Ket_qua\08.12\Da_Chinh_Sua_Toan_7_Final"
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

# 1. Fix revised MA TRAN TOAN 7
dst_mt = os.path.join(OUT, "MA TRAN TOAN 7. CKI 26- 27_Final.docx")
doc = Document(SRC_MT)
for p in doc.paragraphs:
    replace_in_runs_only(p, "- nhận biết được", "- Nhận biết được")
    replace_in_runs_only(p, "bẳng nhau", "bằng nhau")

# Table 2 (Ma tran) R9
for c in unique_cells(doc.tables[1].rows[9]):
    for p in c.paragraphs:
        replace_in_runs_only(p, "bằng nhau bằng nhau", "bằng nhau")
        replace_in_runs_only(p, "Tam giác cân..", "Tam giác cân.")

# Table 3 (Dac ta) R18 cut-off sentence
for c in unique_cells(doc.tables[2].rows[18]):
    for p in c.paragraphs:
        if p.text.strip().endswith("tạo") or p.text.strip().endswith("tạo"):
            if p.runs:
                p.runs[-1].text = p.runs[-1].text.rstrip() + " dựng các hình đã học."

# Table 4 (Signature): fill Tổ chuyên môn name Hoàng Tấn Thiên if blank
t4 = doc.tables[3]
c_sig = unique_cells(t4.rows[1])[0]
if not c_sig.text.strip():
    p = c_sig.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("Hoàng Tấn Thiên")
    r.font.name = "Times New Roman"; r.font.size = Pt(13); r.bold = True

doc.save(dst_mt)
print("FIXED:", dst_mt)

# 2. Fix revised DE CUONG TOAN 7 (100% run-safe)
dst_dc = os.path.join(OUT, "ĐỀ CƯƠNG TOÁN 7 - CUỐI HKI 2026-2027_Final.docx")
with zipfile.ZipFile(SRC_DC) as z:
    xml_before = z.read("word/document.xml").decode("utf-8", "ignore")
    before_stats = (xml_before.count("oMath"), xml_before.count("OLEObject"))

doc2 = Document(SRC_DC)
in_de2 = False
seen_c5_de2 = False

import re
def renumber_cau_prefix(p, new_num):
    """Replace leading 'Câu <digits>.' safely across runs without touching OLE/oMath."""
    # Accumulate text from leading plain runs until we cover the 'Câu XX.' match
    acc = ""
    used_runs = []
    for r in p.runs:
        acc += r.text
        used_runs.append(r)
        m = re.match(r'^(\s*Câu\s+)\d+(\.)', acc)
        if m:
            rest = acc[m.end():]
            used_runs[0].text = f"{m.group(1)}{new_num}{m.group(2)}" + rest
            for ur in used_runs[1:]:
                ur.text = ""
            return True
    return False

q_idx = 0
for p in doc2.paragraphs:
    t = p.text.strip()
    replace_in_runs_only(p, "môn môn cờ vua", "môn cờ vua")
    replace_in_runs_only(p, "môn môn thể thao", "môn thể thao")

    if t == "Đề 2.":
        in_de2 = True
        continue
    if in_de2 and t.startswith("II. TỰ LUẬN"):
        in_de2 = False
        continue
    if in_de2 and re.match(r'^Câu\s+\d+\.', t):
        q_idx += 1
        renumber_cau_prefix(p, q_idx)

doc2.save(dst_dc)
with zipfile.ZipFile(dst_dc) as z:
    xml_after = z.read("word/document.xml").decode("utf-8", "ignore")
    after_stats = (xml_after.count("oMath"), xml_after.count("OLEObject"))

print("FIXED:", dst_dc)
print("DC OLE/oMath before -> after:", before_stats, "->", after_stats)
# Verify De 2 question numbers
de2_qs = []
in_d2 = False
for p in Document(dst_dc).paragraphs:
    t = p.text.strip()
    if t == "Đề 2.": in_d2 = True
    elif in_d2 and t.startswith("II. TỰ LUẬN"): break
    elif in_d2 and t.startswith("Câu "): de2_qs.append(t[:8])
print("De 2 questions:", de2_qs)
