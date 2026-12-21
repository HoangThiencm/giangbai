# -*- coding: utf-8 -*-
import os, re, zipfile, subprocess
from lxml import etree

path = os.path.abspath(r"TROLYTHIEN/2_TAO_BAI_TAP/Ket_qua/14.12/Phieu_Bai_Tap_Toan_6_On_Tap_Cuoi_HK1.docx")
with zipfile.ZipFile(path) as z:
    xml_bytes = z.read("word/document.xml")
xml_str = xml_bytes.decode("utf-8")
root = etree.fromstring(xml_bytes)
ns = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "m": "http://schemas.openxmlformats.org/officeDocument/2006/math",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
}

omaths = root.xpath(".//m:oMath", namespaces=ns)
blips = root.xpath(".//a:blip", namespaces=ns)
w_texts = "".join(root.xpath(".//w:t/text()", namespaces=ns))
m_texts = root.xpath(".//m:t/text()", namespaces=ns)

print("m:oMath count:", len(omaths))
print("a:blip count:", len(blips))
print("Has raw $ in w:t:", "$" in w_texts)
print("Has raw \\ in m:t:", [t for t in m_texts if "\\" in t])
print("Has empty <m:e/>:", "<m:e/>" in xml_str)
print("Has ASCII double quote in w:t:", '"' in w_texts)
print("Has phantom/iff:", bool(re.search(r"(phantom|⇔|\\iff)", w_texts)))

# Chuyển sang PDF bằng Word COM (win32com) để kiểm tra hiển thị chuẩn Microsoft Word
pdf_out = os.path.abspath(r"TROLYTHIEN/TEMP/14.12/phieu_preview.pdf")
try:
    import win32com.client
    word = win32com.client.DispatchEx("Word.Application")
    word.Visible = False
    doc = word.Documents.Open(path, ReadOnly=True)
    doc.SaveAs(pdf_out, FileFormat=17)  # wdFormatPDF = 17
    doc.Close(False)
    word.Quit()
    print("PDF exported via Word COM:", pdf_out)
except Exception as e:
    print("Word COM failed:", e)
    # Fallback LibreOffice
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", os.path.dirname(pdf_out), path], check=False)

# Render từng trang PDF sang PNG
if os.path.exists(pdf_out):
    import pymupdf
    pdf = pymupdf.open(pdf_out)
    print("Total pages:", len(pdf))
    for i, page in enumerate(pdf, 1):
        pix = page.get_pixmap(dpi=150)
        png_path = os.path.abspath(f"TROLYTHIEN/TEMP/14.12/phieu_page_{i}.png")
        pix.save(png_path)
        print("Saved:", png_path)
