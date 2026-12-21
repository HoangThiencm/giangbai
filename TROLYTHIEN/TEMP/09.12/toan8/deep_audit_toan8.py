# -*- coding: utf-8 -*-
"""Kiểm tra sâu toàn bộ 5 file Toán 8: trích ảnh gốc word/media/ của Đề dự phòng, kiểm tra text & bảng thực tế."""
import os
import zipfile
import docx

SRC_DIR = os.path.abspath(r'TROLYTHIEN\4_DUYET_DE\Dau_vao\09.12 - Tham dinh de Toan 8\KIỂM TRA TOÁN 8 CKI')
OUT_DIR = os.path.abspath(r'TROLYTHIEN\TEMP\09.12\toan8\media_dp')
os.makedirs(OUT_DIR, exist_ok=True)

# 1. Extract all media from DE_DP to inspect Câu 7 image directly
dp_path = os.path.join(SRC_DIR, 'kiemtra_Cuối_HKI_Toan_8_2026_2027 dự phòng.docx')
with zipfile.ZipFile(dp_path) as z:
    for name in z.namelist():
        if name.startswith('word/media/'):
            out = os.path.join(OUT_DIR, os.path.basename(name))
            with open(out, 'wb') as f:
                f.write(z.read(name))
            print('[MEDIA DP]', os.path.basename(name), os.path.getsize(out))

# 2. Check exact text of Câu 7, Bài 1, Bài 2, Bài 3, Bài 4, Bài 5 in DE_CT and DE_DP
for fn in [
    'kiemtra_Cuối_HKI_Toan_8_2026_2027 chính thức.docx',
    'kiemtra_Cuối_HKI_Toan_8_2026_2027 dự phòng.docx',
]:
    print(f'\n=== {fn} ===')
    doc = docx.Document(os.path.join(SRC_DIR, fn))
    for i, p in enumerate(doc.paragraphs):
        t = p.text
        if any(k in t for k in ['Bài 1', 'Bài 2', 'Bài 3', 'Bài 4', 'Bài 5', 'Câu 7', 'Câu 11', 'BAC', 'góc']):
            print(f'  P{i}: {repr(t)}')
    for ti, tbl in enumerate(doc.tables):
        for ri, row in enumerate(tbl.rows):
            for ci, cell in enumerate(row.cells):
                ct = cell.text.strip()
                if any(k in ct for k in ['Bài 1', 'Bài 2', 'Bài 3', 'Bài 4', 'Bài 5', 'Câu 7', 'BAC', 'góc']):
                    print(f'  T{ti}R{ri}C{ci}: {repr(ct[:160])}')
