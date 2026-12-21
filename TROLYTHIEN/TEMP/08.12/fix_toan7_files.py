# -*- coding: utf-8 -*-
import os
import win32com.client
from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

SRC = r"C:\Users\HoangThien\Documents\GitHub\giangbai\TROLYTHIEN\4_DUYET_DE\Dau_vao\08.12-Tham dinh Toan 7"
OUT = r"C:\Users\HoangThien\Documents\GitHub\giangbai\TROLYTHIEN\4_DUYET_DE\Ket_qua\08.12\Da_Chinh_Sua_Toan_7"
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

# 1. Fix MA TRẬN THI CUỐI KI.docx
doc_mt = Document(os.path.join(SRC, "MA TRẬN THI CUỐI KI.docx"))
for tbl in doc_mt.tables:
    for row in tbl.rows:
        for c in unique_cells(row):
            for p in c.paragraphs:
                replace_in_runs_only(p, "bằng nhau bằng nhau", "bằng nhau")
                replace_in_runs_only(p, "thẳng thẳng", "thẳng")
                replace_in_runs_only(p, "số học Số thực", "số học. Số thực")
dst_mt = os.path.join(OUT, "MA TRẬN THI CUỐI KI_Chuan_Hoa.docx")
doc_mt.save(dst_mt)
print("FIXED:", dst_mt)

# 2. Fix MA TRAN TOAN 7. CKI 26- 27.docx (Mục tiêu + Bảng Đặc tả)
doc_sp = Document(os.path.join(SRC, "MA TRAN TOAN 7. CKI 26- 27.docx"))
for p in doc_sp.paragraphs:
    replace_in_runs_only(p, "- nhận biết được", "- Nhận biết được")
    replace_in_runs_only(p, "bẳng nhau", "bằng nhau")

t2 = doc_sp.tables[1]
# Add "Tổng" header to blank rightmost column R0
c_hdr = unique_cells(t2.rows[0])[-1]
if not c_hdr.text.strip():
    p = c_hdr.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("Tổng")
    r.font.name = "Times New Roman"; r.font.size = Pt(12); r.bold = True

# R4 (CD 2 So thuc): "(B2)" -> "1\n(B2)"
for c in unique_cells(t2.rows[4]):
    if c.text.strip() == "(B2)":
        p0 = c.paragraphs[0]
        p0.text = ""
        r1 = p0.add_run("1\n(B2)")
        r1.font.name = "Times New Roman"; r1.font.size = Pt(12)

# R8 (CD 5 Tam giac bang nhau): keep 1 (B5a) in TH (col -3), move 1 (B5b) to VD (col -2)
cs8 = unique_cells(t2.rows[8])
# unique_cells R8: 0:TT, 1:CD, 2:DVKT, 3:YCCD, 4:NB, 5:TH, 6:VD, 7:Total
c_th = cs8[5]
c_vd = cs8[6]
if "B5b" in c_th.text:
    c_th.paragraphs[0].text = ""
    for ex in c_th.paragraphs[1:]:
        ex._element.getparent().remove(ex._element)
    r = c_th.paragraphs[0].add_run("1\n(B5a)")
    r.font.name = "Times New Roman"; r.font.size = Pt(12)
    c_th.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER

    c_vd.paragraphs[0].text = ""
    r2 = c_vd.paragraphs[0].add_run("1\n(B5b)")
    r2.font.name = "Times New Roman"; r2.font.size = Pt(12)
    c_vd.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER

dst_sp = os.path.join(OUT, "MA TRAN TOAN 7. CKI 26- 27_Chuan_Hoa.docx")
doc_sp.save(dst_sp)
print("FIXED:", dst_sp)

# 3. Convert .doc Outline to .docx via Word COM, then apply safe run-level fixes
src_doc = os.path.join(SRC, "ĐỀ CƯƠNG TOÁN 7 - CUỐI HKI  2026-20267.doc")
dst_dc = os.path.join(OUT, "ĐỀ CƯƠNG TOÁN 7 - CUỐI HKI 2026-2027_Chuan_Hoa.docx")

word = win32com.client.DispatchEx("Word.Application")
word.Visible = False
word.DisplayAlerts = 0
try:
    d = word.Documents.Open(src_doc, ConfirmConversions=False, ReadOnly=True, AddToRecentFiles=False)
    d.SaveAs2(dst_dc, FileFormat=16) # wdFormatXMLDocument
    d.Close(False)
finally:
    word.Quit()

doc_dc = Document(dst_dc)
to_remove = []
paras = doc_dc.paragraphs
for i, p in enumerate(paras):
    t = p.text
    replace_in_runs_only(p, "Câu 5. Quan sát biểu đồ", "Bài 5. Quan sát biểu đồ")
    replace_in_runs_only(p, "Câu 6. Lớp trưởng khảo sát", "Bài 6. Lớp trưởng khảo sát")
    replace_in_runs_only(p, "môn môn cờ vua", "môn cờ vua")
    replace_in_runs_only(p, "môn môn thể thao", "môn thể thao")
    replace_in_runs_only(p, "Tính số đo  IKL", "Tính số đo góc IKL")
    replace_in_runs_only(p, "Tính số đo IKL", "Tính số đo góc IKL")
    # Merge Bài 7 auto-numbering split (a + b, c + d)
    if "Biểu đồ biểu diễn thông tin về vấn đề gì?" in t and i + 1 < len(paras) and "mỗi đối tượng so với toàn thể" in paras[i + 1].text:
        p.runs[-1].text = p.runs[-1].text.rstrip() + " " + paras[i + 1].text.strip()
        to_remove.append(paras[i + 1])
    if "Cho biết lớp 7A có 40 học sinh." in t and i + 1 < len(paras) and "xếp loại học lực Tốt" in paras[i + 1].text:
        p.runs[-1].text = p.runs[-1].text.rstrip() + " " + paras[i + 1].text.strip()
        to_remove.append(paras[i + 1])
    # Fix Đề 2 Bài 4 total points (3,0 -> 3,5 so 2,0 + 2,0 + 1,5 + 1,0 + 3,5 = 10,0đ)
    if "Bài 4. (3,0 điểm)" in t:
        replace_in_runs_only(p, "(3,0 điểm)", "(3,5 điểm)")

for p in to_remove:
    p._element.getparent().remove(p._element)

doc_dc.save(dst_dc)
print("FIXED:", dst_dc)
