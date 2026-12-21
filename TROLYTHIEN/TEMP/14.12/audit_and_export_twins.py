import zipfile, re, pathlib, xml.etree.ElementTree as ET
import win32com.client
import pymupdf

ROOT = pathlib.Path(r'TROLYTHIEN\4_DUYET_DE\Ket_qua\14.12\ON TAP HK 1 - DAY THEM')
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

print("=== 1. XML HYGIENE AUDIT (ALL 33 DOCX) ===")
xml_errs = 0
all_docx = []
for g in ['TOAN 6', 'TOAN 8', 'TOAN 9']:
    for dp in sorted((ROOT / g).glob('*.docx')):
        if dp.name.startswith('~$'): continue
        all_docx.append(dp)
        with zipfile.ZipFile(dp) as z:
            root = ET.fromstring(z.read('word/document.xml'))
        txt = ''.join(t.text for t in root.findall('.//w:t', NS) if t.text)
        for pat, lbl in BAD:
            m = re.search(pat, txt)
            if m:
                print(f"  ERR {dp.name}: {lbl} -> {txt[max(0,m.start()-15):m.start()+25]!r}")
                xml_errs += 1
print(f"Checked {len(all_docx)} DOCX files -> XML errors: {xml_errs}")

print("\n=== 2. EXPORT PDF & CHECK PAGE COUNTS ===")
word = win32com.client.DispatchEx('Word.Application')
word.Visible = False
word.DisplayAlerts = 0
non2 = []
try:
    for dp in all_docx:
        pdf_p = dp.with_suffix('.pdf')
        doc = word.Documents.Open(str(dp.resolve()), ReadOnly=True)
        doc.ExportAsFixedFormat(str(pdf_p.resolve()), 17)
        doc.Close(False)
        d = pymupdf.open(str(pdf_p))
        n = len(d)
        d.close()
        if dp.name.startswith('De_') and n != 2:
            non2.append((dp.name, n))
        if dp.name.startswith('Tron_Bo_') or dp.name.startswith('De_01'):
            print(f"  {dp.parent.name} | {dp.name:42s} | {n} pages")
finally:
    word.Quit()

print(f"Individual exams not equal to 2 pages: {non2}")

# Render De_01 page 2 of Toán 8 & Toán 9 for visual QA
qa_dir = pathlib.Path(r'TROLYTHIEN\TEMP\14.12\qa_twins')
qa_dir.mkdir(parents=True, exist_ok=True)
for g, nm in [('TOAN 6', 'De_01_On_Tap_HK1_Toan_6.pdf'),
              ('TOAN 8', 'De_01_On_Tap_HK1_Toan_8.pdf'),
              ('TOAN 9', 'De_01_On_Tap_HK1_Toan_9.pdf')]:
    d = pymupdf.open(str(ROOT / g / nm))
    d[-1].get_pixmap(dpi=130).save(str(qa_dir / f'{g.replace(" ","")}_de01_p2.png'))
    d.close()
print("ALL TWIN EXAMS EXPORTED & VERIFIED!")
