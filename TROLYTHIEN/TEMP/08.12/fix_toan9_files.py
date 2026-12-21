# -*- coding: utf-8 -*-
import os, zipfile
from docx import Document
from docx.shared import Pt
from docx.oxml.ns import qn

SRC = r"TROLYTHIEN\4_DUYET_DE\Dau_vao\08.12-Tham dinh Toan 9"
OUT = r"TROLYTHIEN\4_DUYET_DE\Ket_qua\08.12\Da_Chinh_Sua_Toan_9"
os.makedirs(OUT, exist_ok=True)

M_T = "{http://schemas.openxmlformats.org/officeDocument/2006/math}t"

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

# =====================================================================
# 1. Fix ma tran bang dac ta toan 9.docx
# =====================================================================
src_mt = os.path.join(SRC, "ma tran bang dac ta toan 9.docx")
dst_mt = os.path.join(OUT, "ma tran bang dac ta toan 9_Chuan_Hoa.docx")
doc_mt = Document(src_mt)

for p in doc_mt.paragraphs:
    if p.text.strip().startswith("I. MA TRẬN"):
        replace_in_runs_only(p, "I. MA TRẬN", "II. MA TRẬN")

# Fix Table 3 R14 (Chủ đề 4 — Bài 5a): replace Đường tròn YCCĐ with Hệ thức lượng YCCĐ
t3 = doc_mt.tables[2]
c_yccd = unique_cells(t3.rows[14])[3]
if "độ dài cung tròn" in c_yccd.text:
    # Keep first paragraph ("Vận dụng:") and replace the bullet paragraphs cleanly
    for extra in c_yccd.paragraphs[1:]:
        extra._element.getparent().remove(extra._element)
    p0 = c_yccd.paragraphs[0]
    p0.text = ""
    r0 = p0.add_run("Vận dụng:")
    r0.font.name = "Times New Roman"; r0.font.size = Pt(11); r0.bold = True
    p1 = c_yccd.add_paragraph()
    r1 = p1.add_run("– Vận dụng được tỉ số lượng giác của góc nhọn và một số hệ thức về cạnh và góc trong tam giác vuông để giải quyết một số vấn đề thực tiễn (đơn giản, quen thuộc).")
    r1.font.name = "Times New Roman"; r1.font.size = Pt(11)

doc_mt.save(dst_mt)
print("FIXED:", dst_mt)

# =====================================================================
# 2. Fix DE CUONG TOAN 9 HKI.docx (100% OMML-safe surgical edits)
# =====================================================================
src_dc = os.path.join(SRC, "DE CUONG TOAN 9 HKI.docx")
dst_dc = os.path.join(OUT, "DE CUONG TOAN 9 HKI_Chuan_Hoa.docx")
doc_dc = Document(src_dc)

# Collect all paragraphs (including inside tables)
all_paras = list(doc_dc.paragraphs)
for tbl in doc_dc.tables:
    for row in tbl.rows:
        for cell in unique_cells(row):
            all_paras.extend(cell.paragraphs)

for p in all_paras:
    mts = list(p._p.iter(M_T))
    m_joined = "".join(t.text or "" for t in mts)

    # 1. Bai 4c: 2/(x+1) + 1/(x-2) = (3x+1)/(x-2) -> (2x+1)/((x+1)(x-2)) [x = 4]
    if p.text.strip().startswith("c)") and "2x+ 1+1x- 2=3x+ 1x- 2" in m_joined:
        # mts indices: 0:'2', 1:'x', 2:'+ 1', 3:'+', 4:'1', 5:'x', 6:'- 2', 7:'=', 8:'3', 9:'x', 10:'+ 1', 11:'x', 12:'- 2'
        if len(mts) >= 13 and mts[8].text == "3" and mts[11].text == "x" and mts[12].text == "- 2":
            mts[8].text = "2"
            mts[11].text = "(x + 1)(x"
            mts[12].text = "- 2)"
            print("  Fixed Bai 4c -> (2x+1)/((x+1)(x-2))")

    # 2. De 1 Cau 2 B: 3x+y=1 -> 3x+y=5
    if p.text.strip() == "B." and m_joined == "3x+y=1x-2y=5":
        for mt in mts:
            if mt.text == "1":
                mt.text = "5"
                print("  Fixed De 1 Cau 2 B -> 3x+y=5")
                break

    # 3. De 1 Cau 2 C: 2x+y=0 -> 2x+y=4
    if p.text.strip() == "C." and m_joined == "2x+y=0x+3y=-5":
        for mt in mts:
            if mt.text == "0":
                mt.text = "4"
                print("  Fixed De 1 Cau 2 C -> 2x+y=4")
                break

    # 4. De 2 Cau 2 B: x-2y=5 -> x-2y=1
    if p.text.strip() == "B." and m_joined == "x-2y=53x+2y=7":
        for mt in mts:
            if mt.text == "5":
                mt.text = "1"
                print("  Fixed De 2 Cau 2 B -> x-2y=1")
                break

    # 5. De 1 Bai 3: fix "ACcủa" -> "AC của"
    if "Kẻ hai tiếp tuyến" in p.text and "của đường tròn" in p.text:
        for r in p.runs:
            if r.text.startswith("của đường tròn"):
                r.text = " " + r.text
                print("  Fixed De 1 Bai 3 spacing -> 'AC của'")
                break

    # 6. De 2 Bai 2a: 11m2 -> 6m2 (x=18m, y=16m)
    if "Một mảnh đất hình chữ nhật có chu vi là" in p.text and "11m2" in m_joined:
        for mt in mts:
            if mt.text == "11":
                mt.text = "6"
                print("  Fixed De 2 Bai 2a -> 6m^2 (x=18m, y=16m)")
                break

    # 7. Hinh hoc Bai 15: "Cho ΔABC nhọn nội tiếp đường tròn (O; R)."
    if "nhọn nội tiếp đường tròn (O; R)." in p.text:
        replace_in_runs_only(p, "nhọn nội tiếp đường tròn (O; R).", "nhọn có ba đỉnh nằm trên đường tròn (O; R).")
        print("  Fixed HH Bai 15 wording")

doc_dc.save(dst_dc)
print("FIXED:", dst_dc)

# Verify oMath count preserved 100%
with zipfile.ZipFile(dst_dc) as z:
    xml = z.read("word/document.xml").decode("utf-8", "ignore")
    print("DC preserved: oMath =", xml.count("oMath"), "ole =", xml.count("OLEObject"), "media =", len([n for n in z.namelist() if n.startswith("word/media/")]))
