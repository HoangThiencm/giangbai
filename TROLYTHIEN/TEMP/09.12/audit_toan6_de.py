# -*- coding: utf-8 -*-
import os, zipfile, docx, win32com.client, pymupdf

SRC = os.path.abspath(r'TROLYTHIEN\4_DUYET_DE\Dau_vao\09.12-tham dinh de thi toan 6\TOAN 6')
TMP = os.path.abspath(r'TROLYTHIEN\TEMP\09.12')
PNG_DIR = os.path.join(TMP, 'png')
os.makedirs(PNG_DIR, exist_ok=True)

files = [
    ("MT",  "MA_TRAN_CKI_TOAN_6_2026_2027.docx"),
    ("CT",  "ĐỀ_CHÍNH_THỨC_HDC_CKI_TOÁN_6_2026_2027.docx"),
    ("DP",  "ĐỀ_DỰ_PHÒNG_HDC_CKI_TOÁN_6_2026_2027.docx"),
    ("HN",  "ĐỀ_HSHN_HDC_TOÁN_6_CKI_2026_2027.docx"),
    ("BB",  "mau bien ban tham dinh.docx"),
]

def dump_docx(tag, fname, out_txt):
    path = os.path.join(SRC, fname)
    with zipfile.ZipFile(path) as z:
        xml = z.read("word/document.xml").decode("utf-8", errors="ignore")
        om = xml.count("<m:oMath")
        ole = xml.count("OLEObject")
        img = xml.count("<a:blip")
    doc = docx.Document(path)
    lines = [f"=== [{tag}] {fname} | oMath={om}, OLE={ole}, Images={img} ==="]
    for i, p in enumerate(doc.paragraphs):
        t = p.text.strip()
        if t:
            lines.append(f"P{i}: {t}")
    for ti, tbl in enumerate(doc.tables):
        lines.append(f"\n--- TABLE {ti} ({len(tbl.rows)}x{len(tbl.columns)}) ---")
        for ri, row in enumerate(tbl.rows):
            vals = [c.text.strip().replace('\n', ' | ') for c in row.cells]
            lines.append(f"  R{ri}: {vals}")
    with open(out_txt, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))
    print(f"[{tag}] oMath={om}, OLE={ole}, Images={img}, paras={len(doc.paragraphs)}, tables={len(doc.tables)}")

for tag, fname in files:
    dump_docx(tag, fname, os.path.join(TMP, f"dump_{tag}.txt"))

# Export CT, DP, HN to PDF -> PNG via Word COM
word = win32com.client.DispatchEx("Word.Application")
word.Visible = False
word.DisplayAlerts = 0
try:
    for tag, fname in files[1:4]:
        src_p = os.path.join(SRC, fname)
        pdf_p = os.path.join(TMP, f"{tag}.pdf")
        d = word.Documents.Open(src_p, ReadOnly=True)
        d.ExportAsFixedFormat(pdf_p, 17)
        d.Close(False)
        pdf = pymupdf.open(pdf_p)
        print(f"[{tag}] PDF pages = {len(pdf)}")
        for pi in range(len(pdf)):
            pdf[pi].get_pixmap(dpi=135).save(os.path.join(PNG_DIR, f"{tag}_p{pi+1:02d}.png"))
        pdf.close()
finally:
    word.Quit()
print("EXTRACTION & RENDERING DONE!")
