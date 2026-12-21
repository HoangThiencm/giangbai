# -*- coding: utf-8 -*-
"""Trích xuất toàn bộ text/tables/OMML/OLE + render PNG mọi trang cho Toán 9 (09.12) + đọc Ma trận Toán 9 (08.12)."""
import os
import glob
import docx
import win32com.client
import pymupdf

SRC_DIR = os.path.abspath(r'TROLYTHIEN\4_DUYET_DE\Dau_vao\09.12-Tham dinh Toan 9')
OUT_DIR = os.path.abspath(r'TROLYTHIEN\TEMP\09.12\toan9')
PNG_DIR = os.path.join(OUT_DIR, 'png')
os.makedirs(PNG_DIR, exist_ok=True)

FILES = [
    ('01_DE_DP', os.path.join(SRC_DIR, 'Đề dự phòng Toán 9.docx')),
    ('02_DE_HN', os.path.join(SRC_DIR, 'Đề hoà nhập Toán 9.docx')),
]

# Also find Toán 9 matrix from 08.12
mt_candidates = glob.glob(os.path.abspath(r'TROLYTHIEN\4_DUYET_DE\Ket_qua\08.12\**\*Toan*9*Chuan*.docx'), recursive=True)
if not mt_candidates:
    mt_candidates = glob.glob(os.path.abspath(r'TROLYTHIEN\4_DUYET_DE\Dau_vao\08.12-Tham dinh Toan 9\*ma*tran*.docx'))
if mt_candidates:
    FILES.append(('00_MT', mt_candidates[0]))
    print('[MT FOUND]', mt_candidates[0])

for tag, path in FILES:
    doc = docx.Document(path)
    xml = doc.element.xml
    omath = xml.count('<m:oMath')
    ole = xml.count('<o:OLEObject')
    imgs = xml.count('<a:blip') + xml.count('<v:imagedata')
    lines = [f'=== {os.path.basename(path)} | oMath={omath}, OLE={ole}, Img={imgs}, paras={len(doc.paragraphs)}, tables={len(doc.tables)} ===']
    for i, p in enumerate(doc.paragraphs):
        t = p.text.strip()
        if t:
            lines.append(f'P{i}: {t}')
    for ti, tbl in enumerate(doc.tables):
        lines.append(f'\n--- TABLE {ti} ({len(tbl.rows)}x{len(tbl.columns)}) ---')
        for ri, row in enumerate(tbl.rows):
            vals = [' | '.join(p.text.strip() for p in c.paragraphs if p.text.strip()) for c in row.cells]
            lines.append(f'  R{ri}: {vals}')
    with open(os.path.join(OUT_DIR, f'{tag}.txt'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))
    print(f'[TXT] {tag}: oMath={omath}, OLE={ole}, Img={imgs}, paras={len(doc.paragraphs)}, tables={len(doc.tables)}')

word = win32com.client.DispatchEx('Word.Application')
word.Visible = False
word.DisplayAlerts = 0
try:
    for tag, path in FILES:
        if tag == '00_MT':
            continue
        pdf_p = os.path.join(OUT_DIR, f'{tag}.pdf')
        d = word.Documents.Open(path, ReadOnly=True)
        d.ExportAsFixedFormat(pdf_p, 17)
        d.Close(False)
        pdf = pymupdf.open(pdf_p)
        print(f'[PDF] {tag}: {len(pdf)} pages')
        for pi in range(len(pdf)):
            pdf[pi].get_pixmap(dpi=145).save(os.path.join(PNG_DIR, f'{tag}_p{pi+1:02d}.png'))
        pdf.close()
finally:
    word.Quit()
print('DONE EXTRACT & RENDER TOAN 9!')
