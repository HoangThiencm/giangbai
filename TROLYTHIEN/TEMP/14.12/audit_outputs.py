# -*- coding: utf-8 -*-
import os, zipfile, xml.etree.ElementTree as ET
from pptx import Presentation

docx_path = os.path.abspath(r"TROLYTHIEN\1_SOAN_KHBD\Ket_qua\14.12\AI09.01_Bai1_Thach_thuc_xa_hoi_trong_ki_nguyen_AI_KHBD_1Tiet.docx")
pptx_path = os.path.abspath(r"TROLYTHIEN\1_SOAN_KHBD\Ket_qua\14.12\AI09.01_Bai1_Thach_thuc_xa_hoi_trong_ki_nguyen_AI_1Tiet.pptx")

print("=== AUDIT DOCX ===")
with zipfile.ZipFile(docx_path) as z:
    doc_xml = z.read("word/document.xml").decode("utf-8")
    hdr_xml = z.read("word/header1.xml").decode("utf-8") if "word/header1.xml" in z.namelist() else ""
    ftr_xml = z.read("word/footer1.xml").decode("utf-8") if "word/footer1.xml" in z.namelist() else ""

root = ET.fromstring(doc_xml)
all_text = "".join(t.text for t in root.iter("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t") if t.text)
for bad in ['"', "***", "**", "phantom", "khbd-ill:", "⇔", "⌒"]:
    print(f"  Check bad token {bad!r}: {all_text.count(bad)}")
print("  Header has #5B9BD5:", "5B9BD5" in hdr_xml, "| Footer has #5B9BD5:", "5B9BD5" in ftr_xml)
print("  Total chars in KHBD:", len(all_text))

print("\n=== AUDIT PPTX ===")
prs = Presentation(pptx_path)
print("  Total slides:", len(prs.slides))
notes_ok = 0
timing_slides = []
with zipfile.ZipFile(pptx_path) as z:
    for i, sl in enumerate(prs.slides, 1):
        if sl.has_notes_slide and sl.notes_slide.notes_text_frame.text.strip():
            notes_ok += 1
        sxml = z.read(f"ppt/slides/slide{i}.xml").decode("utf-8")
        if "<p:timing>" in sxml:
            timing_slides.append(i)
print(f"  Slides with Speaker Notes: {notes_ok}/{len(prs.slides)}")
print(f"  Slides with Click Animations (p:timing): {timing_slides}")
