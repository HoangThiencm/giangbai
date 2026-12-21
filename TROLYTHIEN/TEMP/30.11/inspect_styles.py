import re
import zipfile
import xml.etree.ElementTree as ET

src = "TROLYTHIEN/2_TAO_BAI_TAP/Dau_vao/30.11/Phieu_Toan9_Can_bac_hai_Phan_dang_bo_sung.docx"
with zipfile.ZipFile(src) as z:
    if "word/theme/theme1.xml" in z.namelist():
        t = z.read("word/theme/theme1.xml").decode("utf-8")
        print("THEME FONTS:", re.findall(r'<a:latin typeface="([^"]+)"', t))
    doc_xml = z.read("word/document.xml").decode("utf-8")
    i = doc_xml.find("<w:tbl>")
    print("TBL1 PREVIEW:")
    print(doc_xml[i:i+2600])
    # Also check paragraph colors/bold inside table cells across whole doc
    ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    root = ET.fromstring(doc_xml)
    tbl_colors = set()
    tbl_sizes = set()
    tbl_spacings = set()
    for tbl in root.findall(".//w:tbl", ns):
        for rPr in tbl.findall(".//w:rPr", ns):
            c = rPr.find("w:color", ns)
            if c is not None:
                tbl_colors.add(c.attrib.get(W + "val", ""))
            s = rPr.find("w:sz", ns)
            if s is not None:
                tbl_sizes.add(s.attrib.get(W + "val", ""))
        for pPr in tbl.findall(".//w:pPr", ns):
            sp = pPr.find("w:spacing", ns)
            if sp is not None:
                tbl_spacings.add(tuple(sorted((k.split("}")[-1], v) for k, v in sp.attrib.items())))
    print("TBL COLORS:", tbl_colors)
    print("TBL SIZES:", tbl_sizes)
    print("TBL SPACINGS:", tbl_spacings)
