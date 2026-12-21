# -*- coding: utf-8 -*-
import os, glob, zipfile
import win32com.client
import pymupdf

SRC = r"C:\Users\HoangThien\Documents\GitHub\giangbai\TROLYTHIEN\4_DUYET_DE\Dau_vao\08.12-Tham dinh Toan 6"
PDF_DIR = r"C:\Users\HoangThien\Documents\GitHub\giangbai\TROLYTHIEN\TEMP\08.12\toan6_pdf"
PNG_DIR = r"C:\Users\HoangThien\Documents\GitHub\giangbai\TROLYTHIEN\TEMP\08.12\toan6_png"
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

word = win32com.client.DispatchEx("Word.Application")
word.Visible = False
word.DisplayAlerts = 0
pdfs = []
try:
    for idx, p in enumerate(files, 1):
        if os.path.isdir(p): continue
        ext = os.path.splitext(p)[1].lower()
        if ext in (".docx", ".doc"):
            doc = word.Documents.Open(p, ConfirmConversions=False, ReadOnly=True, AddToRecentFiles=False)
            pdf_path = os.path.join(PDF_DIR, f"F{idx}_" + os.path.splitext(os.path.basename(p))[0] + ".pdf")
            doc.ExportAsFixedFormat(pdf_path, 17)
            if ext == ".doc":
                doc.SaveAs2(os.path.join(PDF_DIR, f"F{idx}_conv.docx"), FileFormat=16)
            doc.Close(False)
            pdfs.append((f"F{idx}", pdf_path))
        elif ext == ".pdf":
            pdfs.append((f"F{idx}", p))
finally:
    word.Quit()

for tag, pdf in pdfs:
    doc = pymupdf.open(pdf)
    print(f"{tag} = {os.path.basename(pdf)} ({len(doc)} pages)")
    for i, page in enumerate(doc, 1):
        pix = page.get_pixmap(dpi=160)
        pix.save(os.path.join(PNG_DIR, f"{tag}_p{i:02d}.png"))
