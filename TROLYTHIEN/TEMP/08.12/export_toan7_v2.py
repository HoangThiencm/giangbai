# -*- coding: utf-8 -*-
import os, glob, win32com.client, pymupdf

SRC = r"C:\Users\HoangThien\Documents\GitHub\giangbai\TROLYTHIEN\4_DUYET_DE\Dau_vao\08.12-Tham dinh Toan 7"
PDF_DIR = r"C:\Users\HoangThien\Documents\GitHub\giangbai\TROLYTHIEN\TEMP\08.12\toan7_v2_pdf"
PNG_DIR = r"C:\Users\HoangThien\Documents\GitHub\giangbai\TROLYTHIEN\TEMP\08.12\toan7_v2_png"
os.makedirs(PDF_DIR, exist_ok=True)
os.makedirs(PNG_DIR, exist_ok=True)

mt_path = os.path.join(SRC, "MA TRAN TOAN 7. CKI 26- 27.docx")
dc_path = os.path.join(SRC, "ĐỀ CƯƠNG TOÁN 7 - CUỐI HKI  2026-20267.doc")
dc_docx = os.path.join(PDF_DIR, "DC_toan7_v2.docx")

word = win32com.client.DispatchEx("Word.Application")
word.Visible = False
word.DisplayAlerts = 0
pdfs = []
try:
    for p, tag in [(mt_path, "MT"), (dc_path, "DC")]:
        d = word.Documents.Open(p, ConfirmConversions=False, ReadOnly=True, AddToRecentFiles=False)
        pdf = os.path.join(PDF_DIR, f"{tag}_v2.pdf")
        d.ExportAsFixedFormat(pdf, 17)
        if tag == "DC":
            d.SaveAs2(dc_docx, FileFormat=16)
        d.Close(False)
        pdfs.append((tag, pdf))
finally:
    word.Quit()

for tag, pdf in pdfs:
    doc = pymupdf.open(pdf)
    print(f"{tag}_v2: {len(doc)} pages")
    for i, page in enumerate(doc, 1):
        pix = page.get_pixmap(dpi=160)
        pix.save(os.path.join(PNG_DIR, f"{tag}_p{i:02d}.png"))
