# -*- coding: utf-8 -*-
import os, glob, zipfile, subprocess
import win32com.client

SRC = r"C:\Users\HoangThien\Documents\GitHub\giangbai\TROLYTHIEN\4_DUYET_DE\Dau_vao\08.12-Tham dinh Toan 8"
PDF_DIR = r"C:\Users\HoangThien\Documents\GitHub\giangbai\TROLYTHIEN\TEMP\08.12\toan8_pdf"
PNG_DIR = r"C:\Users\HoangThien\Documents\GitHub\giangbai\TROLYTHIEN\TEMP\08.12\toan8_png"
os.makedirs(PDF_DIR, exist_ok=True)
os.makedirs(PNG_DIR, exist_ok=True)

files = sorted(glob.glob(os.path.join(SRC, "*.docx")))
for p in files:
    with zipfile.ZipFile(p) as z:
        media = [n for n in z.namelist() if n.startswith("word/media/")]
        xml = z.read("word/document.xml").decode("utf-8", "ignore")
        print(f"{os.path.basename(p)}: media={len(media)}, oMath={xml.count('oMath')}, ole={xml.count('OLEObject')}")

# Export to PDF using Word COM with DisplayAlerts = 0
word = win32com.client.DispatchEx("Word.Application")
word.Visible = False
word.DisplayAlerts = 0
try:
    for p in files:
        doc = word.Documents.Open(p, ConfirmConversions=False, ReadOnly=True, AddToRecentFiles=False)
        pdf_path = os.path.join(PDF_DIR, os.path.splitext(os.path.basename(p))[0] + ".pdf")
        doc.ExportAsFixedFormat(pdf_path, 17)
        doc.Close(False)
        print("PDF:", pdf_path, os.path.getsize(pdf_path))
finally:
    word.Quit()
