# -*- coding: utf-8 -*-
import os, zipfile, xml.etree.ElementTree as ET
from pptx import Presentation

docx_path = os.path.abspath(r"TROLYTHIEN\1_SOAN_KHBD\Ket_qua\14.12\AI09.02_Bai2_AI_tac_dong_den_xa_hoi_KHBD_1Tiet.docx")
pptx_path = os.path.abspath(r"TROLYTHIEN\1_SOAN_KHBD\Ket_qua\14.12\AI09.02_Bai2_AI_tac_dong_den_xa_hoi_1Tiet.pptx")

print("=== AUDIT DOCX BAI 2 ===")
with zipfile.ZipFile(docx_path) as z:
    doc_xml = z.read("word/document.xml").decode("utf-8")
    hdr_xml = z.read("word/header1.xml").decode("utf-8") if "word/header1.xml" in z.namelist() else ""
    ftr_xml = z.read("word/footer1.xml").decode("utf-8") if "word/footer1.xml" in z.namelist() else ""

root = ET.fromstring(doc_xml)
all_text = "".join(t.text for t in root.iter("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t") if t.text)
for bad in ['"', "***", "**", "phantom", "khbd-ill:", "⇔", "⌒"]:
    print(f"  Bad token {bad!r}: {all_text.count(bad)}")
print("  Header #5B9BD5:", "5B9BD5" in hdr_xml, "| Footer #5B9BD5:", "5B9BD5" in ftr_xml)
print("  Total chars:", len(all_text))

print("\n=== AUDIT PPTX BAI 2 ===")
prs = Presentation(pptx_path)
notes_ok = sum(1 for sl in prs.slides if sl.has_notes_slide and sl.notes_slide.notes_text_frame.text.strip())
print(f"  Total slides: {len(prs.slides)} | Notes: {notes_ok}/{len(prs.slides)}")
