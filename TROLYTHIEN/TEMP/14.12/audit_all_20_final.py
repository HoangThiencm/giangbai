import zipfile, re, pathlib, xml.etree.ElementTree as ET
import pymupdf

ROOT = pathlib.Path(r'TROLYTHIEN\4_DUYET_DE\Ket_qua\14.12')
STEP_DIRS = [
    ROOT / 'DE CHINH THUC',
    ROOT / 'DE DU PHONG',
    ROOT / 'DE HOÀ NHẬP',
]

NS = {
    'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main',
    'm': 'http://schemas.openxmlformats.org/officeDocument/2006/math',
    'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
}

BAD_PATTERNS = [
    (r'\*\*|\*\*\*', 'Markdown asterisk leak'),
    (r'\$', 'Raw LaTeX $ leak'),
    (r'\\(?:frac|sqrt|widehat|Delta|cdot|le|ge|ne|mathbb|text|begin|end|cases|left|right)', 'Raw LaTeX command leak'),
    (r'phantom', 'phantom garbage'),
    (r'⇔|⇐|⇒', 'Equivalence arrow'),
    (r'\bS\s*=\s*\{', 'Solution set S={...}'),
    (r'⌒', 'Raw arc char U+2312'),
    (r'khbd-ill:', 'khbd-ill tag'),
]

print("=== 1. XML & HYGIENE AUDIT ON ALL 20 DOCX ===")
issues = 0
for sdir in STEP_DIRS:
    for dp in sorted(sdir.glob('*.docx')):
        if dp.name.startswith('~$'): continue
        with zipfile.ZipFile(dp) as z:
            xml_bytes = z.read('word/document.xml')
        root = ET.fromstring(xml_bytes)
        texts = [t.text for t in root.findall('.//w:t', NS) if t.text]
        full_text = ''.join(texts)
        omaths = root.findall('.//m:oMath', NS)
        blips = root.findall('.//a:blip', NS)

        file_errs = []
        for pat, label in BAD_PATTERNS:
            m = re.search(pat, full_text)
            if m:
                idx = m.start()
                ctx = full_text[max(0, idx-20):min(len(full_text), idx+30)]
                file_errs.append(f"{label}: '{ctx}'")

        # Check unbolded A., B., C., D. in paragraphs
        for p in root.findall('.//w:p', NS):
            p_runs = p.findall('.//w:r', NS)
            for r in p_runs:
                t_el = r.find('w:t', NS)
                if t_el is not None and t_el.text and re.match(r'^\s*[A-D]\.\s*$', t_el.text):
                    rpr = r.find('w:rPr', NS)
                    b = rpr.find('w:b', NS) if rpr is not None else None
                    if b is None:
                        file_errs.append(f"Unbolded option label: '{t_el.text}'")

        # Check PDF page count
        pdf_p = dp.with_suffix('.pdf')
        n_pages = -1
        if pdf_p.exists():
            d = pymupdf.open(str(pdf_p))
            n_pages = len(d)
            d.close()

        status = "OK" if not file_errs else f"ISSUES({len(file_errs)})"
        print(f"{dp.name:60s} | p={n_pages} | oMath={len(omaths):3d} | img={len(blips):2d} | {status}")
        for e in file_errs:
            print(f"    -> {e}")
            issues += 1

print(f"\nTOTAL XML/HYGIENE ISSUES: {issues}")
