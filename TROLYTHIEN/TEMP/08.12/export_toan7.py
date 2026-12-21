# -*- coding: utf-8 -*-
import os, glob, zipfile
import win32com.client
import pymupdf

SRC = r"C:\Users\HoangThien\Documents\GitHub\giangbai\TROLYTHIEN\4_DUYET_DE\Dau_vao\08.12-Tham dinh Toan 7"
PDF_DIR = r"C:\Users\HoangThien\Documents\GitHub\giangbai\TROLYTHIEN\TEMP\08.12\toan7_pdf"
PNG_DIR = r"C:\Users\HoangThien\Documents\GitHub\giangbai\TROLYTHIEN\TEMP\08.12\toan7_png"
os.makedirs(PDF_DIR, exist_ok=True)
os.makedirs(PNG_DIR, exist_ok=True)

files = sorted(glob.glob(os.path.join(SRC, "*")))
for p in files:
    if os.path.isdir(p): continue
    ext = os.path.splitext(p)[1].lower()
    if ext == ".docx":
        with zipfile.ZipFile(p) as z:
            media = [n for n in z.namelist() if n.startswith("word/media/")]
            xml = z.read("word/document.xml").decode("utf-8", "ignore")
            print(f"{os.path.basename(p)}: size={os.path.getsize(p)}, media={len(media)}, oMath={xml.count('oMath')}, ole={xml.count('OLEObject')}")
    else:
        print(f"{os.path.basename(p)}: size={os.path.getsize(p)}, ext={ext}")

# Export docx/doc to PDF via Word COM
word = win32com.client.DispatchEx("Word.Application")
word.Visible = False
word.DisplayAlerts = 0
pdfs = []
try:
    for p in files:
        if os.path.isdir(p): continue
        ext = os.path.splitext(p)[1].lower()
        if ext in (".docx", ".doc"):
            doc = word.Documents.Open(p, ConfirmConversions=False, ReadOnly=True, AddToRecentFiles=False)
            pdf_path = os.path.join(PDF_DIR, os.path.splitext(os.path.basename(p))[0] + ".pdf")
            doc.ExportAsFixedFormat(pdf_path, 17)
            doc.Close(False)
            pdfs.append(pdf_path)
        elif ext == ".pdf":
            pdfs.append(p)
finally:
    word.Quit()

for idx, pdf in enumerate(pdfs, 1):
    doc = pymupdf.open(pdf)
    name = os.path.basename(pdf)
    tag = f"F{idx}"
    print(f"{tag} = {name} ({len(doc)} pages)")
    for i, page in enumerate(doc, 1):
        pix = page.get_pixmap(dpi=160)
        pix.save(os.path.join(PNG_DIR, f"{tag}_p{i:02d}.png"))
