import pathlib, zipfile, re, xml.etree.ElementTree as ET
import win32com.client
import pymupdf

OUT_DIR = pathlib.Path(r'TROLYTHIEN\4_DUYET_DE\Ket_qua\17.12\TOAN 8 - 5 DE ON TAP 4 TRANG')
NS = {
    'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main',
    'm': 'http://schemas.openxmlformats.org/officeDocument/2006/math',
    'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
}
BAD = [
    (r'\*\*|\*\*\*', 'Markdown asterisk'),
    (r'\$', 'Raw LaTeX $'),
    (r'\\(?:frac|sqrt|widehat|Delta|cdot|le|ge|ne|mathbb|text|begin|end|cases|left|right)', 'Raw LaTeX cmd'),
    (r'phantom|⇔|⇐|⇒|⌒', 'Forbidden char'),
]

xml_errs = 0
docx_list = sorted(OUT_DIR.glob('*.docx'))
for dp in docx_list:
    if dp.name.startswith('~$'): continue
    with zipfile.ZipFile(dp) as z:
        root = ET.fromstring(z.read('word/document.xml'))
    txt = ''.join(t.text for t in root.findall('.//w:t', NS) if t.text)
    for pat, lbl in BAD:
        m = re.search(pat, txt)
        if m:
            print(f"XML ERR {dp.name}: {lbl} -> {txt[max(0,m.start()-15):m.start()+25]!r}")
            xml_errs += 1
print(f"Checked {len(docx_list)} DOCX -> XML errors: {xml_errs}")

word = win32com.client.DispatchEx('Word.Application')
word.Visible = False
word.DisplayAlerts = 0
try:
    for dp in docx_list:
        if dp.name.startswith('~$'): continue
        pdf_p = dp.with_suffix('.pdf')
        doc = word.Documents.Open(str(dp.resolve()), ReadOnly=True)
        doc.ExportAsFixedFormat(str(pdf_p.resolve()), 17)
        doc.Close(False)
        d = pymupdf.open(str(pdf_p))
        n = len(d)
        last = d[-1]
        blocks = last.get_text('blocks')
        max_y = max((b[3] for b in blocks), default=0)
        free_cm = (last.rect.height - max_y) / 72 * 2.54
        d.close()
        print(f"{pdf_p.name:48s} | pages={n} | last_page_free={free_cm:.1f} cm")
finally:
    word.Quit()

# Render all pages of De_02 to PNG for visual inspection
qa_dir = pathlib.Path(r'TROLYTHIEN\TEMP\17.12\qa_4p')
qa_dir.mkdir(parents=True, exist_ok=True)
d = pymupdf.open(str(OUT_DIR / 'De_02_Toan_8_Phieu_Lam_Bai_4_Trang.pdf'))
for i, page in enumerate(d):
    page.get_pixmap(dpi=120).save(str(qa_dir / f'de02_p{i+1}.png'))
d.close()
print("EXPORT & QA RENDER DONE!")
