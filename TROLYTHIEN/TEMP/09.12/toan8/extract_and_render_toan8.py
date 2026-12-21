# -*- coding: utf-8 -*-
"""Trích xuất toàn bộ text/tables/OMML/OLE + xuất PDF + render PNG mọi trang cho 5 file Toán 8 (09.12)."""
import os
import docx
import win32com.client
import pymupdf

SRC_DIR = os.path.abspath(r'TROLYTHIEN\4_DUYET_DE\Dau_vao\09.12 - Tham dinh de Toan 8\KIỂM TRA TOÁN 8 CKI')
OUT_DIR = os.path.abspath(r'TROLYTHIEN\TEMP\09.12\toan8')
PNG_DIR = os.path.join(OUT_DIR, 'png')
os.makedirs(PNG_DIR, exist_ok=True)

FILES = [
    ('01_MT', 'MA TRAN CUOI HOC KY I - TOAN 8 - NH 2026-2027.docx'),
    ('02_DE_CT', 'kiemtra_Cuối_HKI_Toan_8_2026_2027 chính thức.docx'),
    ('03_HDC_CT', 'HDC_TOAN8_KiemtraCK_1 đề chính thức.docx'),
    ('04_DE_DP', 'kiemtra_Cuối_HKI_Toan_8_2026_2027 dự phòng.docx'),
    ('05_HDC_DP', 'HDC_TOAN8_KiemtraCK_1 đề dự phòng.docx'),
]

# 1. Extract XML/text stats
for tag, fn in FILES:
    path = os.path.join(SRC_DIR, fn)
    doc = docx.Document(path)
    xml = doc.element.xml
    omath = xml.count('<m:oMath')
    ole = xml.count('<o:OLEObject')
    imgs = xml.count('<a:blip') + xml.count('<v:imagedata')
    lines = [f'=== {fn} | oMath={omath}, OLE={ole}, Img={imgs}, paras={len(doc.paragraphs)}, tables={len(doc.tables)} ===']
    for i, p in enumerate(doc.paragraphs):
        t = p.text.strip()
        if t:
            ul = [r.text for r in p.runs if r.underline and r.text.strip()]
            ul_s = f' [UNDERLINED: {ul}]' if ul else ''
            lines.append(f'P{i}: {t}{ul_s}')
    for ti, tbl in enumerate(doc.tables):
        lines.append(f'\n--- TABLE {ti} ({len(tbl.rows)}x{len(tbl.columns)}) ---')
        for ri, row in enumerate(tbl.rows):
            vals = [' | '.join(p.text.strip() for p in c.paragraphs if p.text.strip()) for c in row.cells]
            lines.append(f'  R{ri}: {vals}')
    with open(os.path.join(OUT_DIR, f'{tag}.txt'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))
    print(f'[TXT] {tag}: oMath={omath}, OLE={ole}, Img={imgs}, paras={len(doc.paragraphs)}, tables={len(doc.tables)}')

# 2. Export all 5 to PDF & render every page at 140 DPI for 100% visual inspection!
word = win32com.client.DispatchEx('Word.Application')
word.Visible = False
word.DisplayAlerts = 0
try:
    for tag, fn in FILES:
        src = os.path.join(SRC_DIR, fn)
        pdf_p = os.path.join(OUT_DIR, f'{tag}.pdf')
        d = word.Documents.Open(src, ReadOnly=True)
        d.ExportAsFixedFormat(pdf_p, 17)
        d.Close(False)
        pdf = pymupdf.open(pdf_p)
        print(f'[PDF] {tag}: {len(pdf)} pages')
        for pi in range(len(pdf)):
            out_png = os.path.join(PNG_DIR, f'{tag}_p{pi+1:02d}.png')
            pdf[pi].get_pixmap(dpi=145).save(out_png)
        pdf.close()
finally:
    word.Quit()
print('DONE EXTRACT & RENDER TOAN 8!')
