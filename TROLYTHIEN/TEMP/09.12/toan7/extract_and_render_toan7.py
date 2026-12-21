# -*- coding: utf-8 -*-
"""Chuyển 3 file .doc tạm sang .docx, trích xuất text/tables tất cả 5 file Toán 7 và render PNG mọi trang đề thi."""
import os
import docx
import win32com.client
import pymupdf

SRC_DIR = os.path.abspath(r'TROLYTHIEN\4_DUYET_DE\Dau_vao\09.12 - Tham dinh Toan 7')
OUT_DIR = os.path.abspath(r'TROLYTHIEN\TEMP\09.12\toan7')
TMP_DOCX = os.path.join(OUT_DIR, 'docx_tmp')
PNG_DIR = os.path.join(OUT_DIR, 'png')
os.makedirs(TMP_DOCX, exist_ok=True)
os.makedirs(PNG_DIR, exist_ok=True)

FILES = [
    ('01_MT', 'MA TRAN TOAN 7 CKI NH26-27 - Copy.docx', False),
    ('02_MT_HN', 'MA TRAN  Đ A HÒA NHẬP.docx', True),
    ('03_DE_CT', 'ĐỀ THI CUỐI HKI TOÁN 7 NAM HOC 26-27 - Copy.doc', True),
    ('04_DE_DP', 'ĐỀ THI CUỐI HKI DỰ PHÒNG TOÁN 7 NAM HOC 26-27.doc', True),
    ('05_DE_HN', 'ĐỀ THI CUỐI HKI TOÁN 7 HÒA NHẬP 26-27.doc', True),
]

word = win32com.client.DispatchEx('Word.Application')
word.Visible = False
word.DisplayAlerts = 0
docx_paths = {}
try:
    for tag, fn, render_png in FILES:
        src = os.path.join(SRC_DIR, fn)
        d = word.Documents.Open(src, ReadOnly=True)
        # Export PDF
        pdf_p = os.path.join(OUT_DIR, f'{tag}.pdf')
        d.ExportAsFixedFormat(pdf_p, 17)
        # Convert .doc -> temp .docx for XML/table reading
        if fn.lower().endswith('.doc'):
            conv = os.path.join(TMP_DOCX, f'{tag}.docx')
            d.SaveAs2(conv, FileFormat=16)
            docx_paths[tag] = conv
        else:
            docx_paths[tag] = src
        d.Close(False)

        pdf = pymupdf.open(pdf_p)
        print(f'[PDF] {tag}: {len(pdf)} pages')
        if render_png:
            for pi in range(len(pdf)):
                pdf[pi].get_pixmap(dpi=145).save(os.path.join(PNG_DIR, f'{tag}_p{pi+1:02d}.png'))
        pdf.close()
finally:
    word.Quit()

# Extract text & tables from all 5 .docx
for tag, fn, _ in FILES:
    doc = docx.Document(docx_paths[tag])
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
print('DONE EXTRACT & RENDER TOAN 7!')
