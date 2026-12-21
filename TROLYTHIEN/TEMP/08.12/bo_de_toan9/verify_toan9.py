# -*- coding: utf-8 -*-
import os, zipfile, re
import win32com.client
import pymupdf

OUT_DIR = os.path.abspath(r'TROLYTHIEN\4_DUYET_DE\Ket_qua\08.12\Bo_De_Thi_Toan_9_HKI_2026_2027')
VER_DIR = os.path.abspath(r'TROLYTHIEN\TEMP\08.12\bo_de_toan9\verify_png')
os.makedirs(VER_DIR, exist_ok=True)

files = [
    ("CT9", os.path.join(OUT_DIR, "De_Thi_Chinh_Thuc_Va_Dap_An_Toan_9_HKI_2026_2027.docx")),
    ("DP9", os.path.join(OUT_DIR, "De_Thi_Du_Phong_Va_Dap_An_Toan_9_HKI_2026_2027.docx")),
    ("HN9", os.path.join(OUT_DIR, "De_Thi_Hoa_Nhap_Va_Dap_An_Toan_9_HKI_2026_2027.docx")),
]

print("=== TOAN 9 XML HARD GATE AUDIT ===")
for tag, path in files:
    with zipfile.ZipFile(path) as z:
        doc_xml = z.read("word/document.xml").decode("utf-8", errors="ignore")
        hdr_xml = z.read("word/header1.xml").decode("utf-8", errors="ignore") if "word/header1.xml" in z.namelist() else ""
        ftr_xml = z.read("word/footer1.xml").decode("utf-8", errors="ignore") if "word/footer1.xml" in z.namelist() else ""
        omath_cnt = doc_xml.count("<m:oMath")
        blip_cnt = doc_xml.count("<a:blip")
        raw_dollar = len(re.findall(r'\$', re.sub(r'<[^>]+>', '', doc_xml)))
        bad_tokens = {
            "phantom": "phantom" in doc_xml,
            "***": "***" in doc_xml,
            "**": "**" in re.sub(r'<[^>]+>', '', doc_xml),
            "⇔": "⇔" in doc_xml,
            "⌒": "⌒" in doc_xml,
            "straight_quote": '"' in re.sub(r'<[^>]+>', '', doc_xml),
            "hdr_5B9BD5": "5B9BD5" in hdr_xml,
            "ftr_5B9BD5": "5B9BD5" in ftr_xml,
        }
        print(f"[{tag}] oMath={omath_cnt}, images={blip_cnt}, raw_$={raw_dollar}, checks={bad_tokens}")

print("\n=== EXPORT TOAN 9 PDF & RENDER PNG ===")
word = win32com.client.DispatchEx("Word.Application")
word.Visible = False
word.DisplayAlerts = 0
try:
    for tag, path in files:
        pdf_path = os.path.join(VER_DIR, f"{tag}.pdf")
        d = word.Documents.Open(path, ReadOnly=True)
        d.ExportAsFixedFormat(pdf_path, 17)
        d.Close(False)
        pdf = pymupdf.open(pdf_path)
        print(f"[{tag}] Total pages: {len(pdf)}")
        for i in range(len(pdf)):
            pix = pdf[i].get_pixmap(dpi=135)
            pix.save(os.path.join(VER_DIR, f"{tag}_p{i+1:02d}.png"))
        pdf.close()
finally:
    word.Quit()
print("ALL TOAN 9 RENDERED OK!")
