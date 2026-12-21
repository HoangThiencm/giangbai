# -*- coding: utf-8 -*-
import os, sys, docx
from docx.shared import Pt

sys.path.insert(0, os.path.abspath(r'TROLYTHIEN\engine'))
from de_cuong_docx_helper import latex_to_omml

SRC = os.path.abspath(r'TROLYTHIEN\4_DUYET_DE\Dau_vao\14.12-Tham dinh de thi da chot\TOAN 7')
OUT = os.path.abspath(r'TROLYTHIEN\4_DUYET_DE\Ket_qua\14.12\TOAN 7')
os.makedirs(OUT, exist_ok=True)

# 1. HDC_TOAN7_KiemtraCK_1 đề dự phòng.docx -> Fix Bài 3c (mức Tốt: 4*100/18 = 22,(2)%)
fp_dp_hdc = os.path.join(SRC, 'HDC_TOAN7_KiemtraCK_1 đề dự phòng.docx')
d = docx.Document(fp_dp_hdc)
fixed_3c = False
for tbl in d.tables:
    for row in tbl.rows:
        for cell in row.cells:
            for p in cell.paragraphs:
                if 'nấu ăn đạt chiếm tỉ lệ' in p.text.lower() or ('chiếm tỉ lệ phần trăm' in p.text.lower() and 'lớp 7a' in p.text.lower()):
                    p_el = p._element
                    for child in list(p_el):
                        if not child.tag.endswith('}pPr'):
                            p_el.remove(child)
                    r1 = p.add_run("c. Số bạn nam nấu ăn tốt chiếm tỉ lệ phần trăm so với số bạn học sinh nam của lớp 7A là: ")
                    r1.font.name = "Times New Roman"; r1.font.size = Pt(12)
                    omml = latex_to_omml(r"\frac{4 \cdot 100}{18} = 22,(2)\%")
                    if omml is not None:
                        p_el.append(omml)
                    else:
                        r2 = p.add_run("4.100 / 18 = 22,(2)%")
                        r2.font.name = "Times New Roman"; r2.font.size = Pt(12)
                    fixed_3c = True
out_dp_hdc = os.path.join(OUT, 'HDC_TOAN7_KiemtraCK_1 đề dự phòng_Da_Sua.docx')
d.save(out_dp_hdc)
print(f"1. {os.path.basename(out_dp_hdc)} | fixed_3c={fixed_3c}")

# 2. HDC_TOAN7_KiemtraCK_1 đề chính thức.docx -> Fix Bài 4a ("thì bằng nhau" -> "bằng nhau")
fp_ct_hdc = os.path.join(SRC, 'HDC_TOAN7_KiemtraCK_1 đề chính thức.docx')
d = docx.Document(fp_ct_hdc)
fixed_4a = 0
for tbl in d.tables:
    for row in tbl.rows:
        for cell in row.cells:
            for p in cell.paragraphs:
                if 'thì bằng nhau' in p.text:
                    for r in p.runs:
                        if 'thì bằng nhau' in r.text:
                            r.text = r.text.replace('thì bằng nhau', 'bằng nhau')
                            fixed_4a += 1
                    if fixed_4a == 0:
                        for r in p.runs:
                            if 'thì ' in r.text:
                                r.text = r.text.replace('thì ', '')
                                fixed_4a += 1
out_ct_hdc = os.path.join(OUT, 'HDC_TOAN7_KiemtraCK_1 đề chính thức_Da_Sua.docx')
d.save(out_ct_hdc)
print(f"2. {os.path.basename(out_ct_hdc)} | fixed_4a={fixed_4a}")

# 3a. kiemtra_Cuối_HKI_Toan_7_2026_2027 đề Hoà nhập.docx -> Renumber Bài 3->2, Bài 4->3
fp_hn_de = os.path.join(SRC, 'kiemtra_Cuối_HKI_Toan_7_2026_2027 đề Hoà nhập.docx')
d = docx.Document(fp_hn_de)
renum_de = []
for p in d.paragraphs:
    for r in p.runs:
        if 'Bài 3' in r.text:
            r.text = r.text.replace('Bài 3', 'Bài 2')
            renum_de.append('Bài 3->Bài 2')
        elif 'Bài 4' in r.text:
            r.text = r.text.replace('Bài 4', 'Bài 3')
            renum_de.append('Bài 4->Bài 3')
out_hn_de = os.path.join(OUT, 'kiemtra_Cuối_HKI_Toan_7_2026_2027 đề Hoà nhập_Da_Sua.docx')
d.save(out_hn_de)
print(f"3a. {os.path.basename(out_hn_de)} | renum={renum_de}")

# 3b. HDC_TOAN7_KiemtraCK_1 đề hoà nhập.docx -> Fix header "(6,0 điểm)" & Renumber 3->2, 4->3
fp_hn_hdc = os.path.join(SRC, 'HDC_TOAN7_KiemtraCK_1 đề hoà nhập.docx')
d = docx.Document(fp_hn_hdc)
fixed_hn_hdr = False
for p in d.paragraphs:
    if 'TRẮC NGHIỆM' in p.text and '6,0 điểm)' in p.text and '(6,0' not in p.text:
        for r in p.runs:
            if 'TRẮC NGHIỆM.' in r.text:
                r.text = r.text.replace('TRẮC NGHIỆM. ', 'TRẮC NGHIỆM (').replace('TRẮC NGHIỆM.', 'TRẮC NGHIỆM (')
                fixed_hn_hdr = True
renum_hdc = []
seen_tcs = set()
for tbl in d.tables:
    for row in tbl.rows:
        c0 = row.cells[0]
        if c0._tc in seen_tcs: continue
        seen_tcs.add(c0._tc)
        txt = c0.text.strip()
        if txt.startswith('3') and '1,5' in txt:
            for p in c0.paragraphs:
                for r in p.runs:
                    if r.text.strip() == '3':
                        r.text = r.text.replace('3', '2'); renum_hdc.append('3->2')
        elif txt.startswith('4') and '1,5' in txt:
            for p in c0.paragraphs:
                for r in p.runs:
                    if r.text.strip() == '4':
                        r.text = r.text.replace('4', '3'); renum_hdc.append('4->3')
out_hn_hdc = os.path.join(OUT, 'HDC_TOAN7_KiemtraCK_1 đề hoà nhập_Da_Sua.docx')
d.save(out_hn_hdc)
print(f"3b. {os.path.basename(out_hn_hdc)} | fixed_hdr={fixed_hn_hdr} | renum={renum_hdc}")

# 4. MA TRAN DE HOA NHAP TOAN 7 CKI NH26-27.docx -> Fix "20" -> "2,0"
fp_mt_hn = os.path.join(SRC, 'MA TRAN DE HOA NHAP TOAN 7 CKI NH26-27.docx')
d = docx.Document(fp_mt_hn)
fixed_mt = False
for tbl in d.tables:
    for row in tbl.rows:
        if any('Tổng số điểm' in c.text for c in row.cells):
            for cell in row.cells:
                if cell.text.strip() == '20':
                    for p in cell.paragraphs:
                        if p.text.strip() == '20' and p.runs:
                            p.runs[0].text = '2,0'
                            for r in p.runs[1:]: r.text = ''
                            fixed_mt = True
out_mt_hn = os.path.join(OUT, 'MA TRAN DE HOA NHAP TOAN 7 CKI NH26-27_Da_Sua.docx')
d.save(out_mt_hn)
print(f"4. {os.path.basename(out_mt_hn)} | fixed_mt={fixed_mt}")
