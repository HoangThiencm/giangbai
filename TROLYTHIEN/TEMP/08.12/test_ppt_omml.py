# -*- coding: utf-8 -*-
import os, sys
from lxml import etree
from pptx import Presentation
from pptx.util import Inches, Pt
import win32com.client, pymupdf

sys.path.insert(0, os.path.abspath(r'TROLYTHIEN\engine'))
from de_cuong_docx_helper import latex_to_omml

A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
A14_NS = "http://schemas.microsoft.com/office/drawing/2010/main"
M_NS = "http://schemas.openxmlformats.org/officeDocument/2006/math"
MC_NS = "http://schemas.openxmlformats.org/markup-compatibility/2006"

def add_omml_to_ppt_paragraph(p, latex_str, size_pt=30, color_hex="1A202C", bold=False):
    omml = latex_to_omml(latex_str)
    if omml is None:
        r = p.add_run(); r.text = latex_str; r.font.size = Pt(size_pt)
        return
    # Remove any Word-specific w:rPr inside m:r and replace with DrawingML a:rPr for PowerPoint!
    sz_val = str(int(size_pt * 100))
    for mr in omml.xpath('.//m:r', namespaces={'m': M_NS}):
        # remove w:rPr if present
        for wrpr in mr.xpath('./*[local-name()="rPr"]'):
            if wrpr.tag.endswith('}rPr') and 'wordprocessingml' in wrpr.tag:
                mr.remove(wrpr)
        # insert a:rPr with font size & color
        arpr = etree.Element(f"{{{A_NS}}}rPr", lang="vi-VN", sz=sz_val, b="1" if bold else "0")
        sfill = etree.SubElement(arpr, f"{{{A_NS}}}solidFill")
        etree.SubElement(sfill, f"{{{A_NS}}}srgbClr", val=color_hex)
        etree.SubElement(arpr, f"{{{A_NS}}}latin", typeface="Cambria Math")
        # place a:rPr right after m:rPr if exists, else at index 0
        mrpr = mr.find(f"{{{M_NS}}}rPr")
        if mrpr is not None:
            mr.insert(list(mr).index(mrpr) + 1, arpr)
        else:
            mr.insert(0, arpr)

    # Wrap in <a14:m><m:oMathPara><m:oMath>...</m:oMath></m:oMathPara></a14:m> inside <mc:AlternateContent>
    mc_ac = etree.Element(f"{{{MC_NS}}}AlternateContent", nsmap={'mc': MC_NS, 'a14': A14_NS, 'm': M_NS})
    choice = etree.SubElement(mc_ac, f"{{{MC_NS}}}Choice", Requires="a14")
    a14m = etree.SubElement(choice, f"{{{A14_NS}}}m")
    ompara = etree.SubElement(a14m, f"{{{M_NS}}}oMathPara")
    ompara.append(omml)
    p._p.append(mc_ac)

prs = Presentation()
prs.slide_width = Inches(13.333); prs.slide_height = Inches(7.5)
sl = prs.slides.add_slide(prs.slide_layouts[6])
tb = sl.shapes.add_textbox(Inches(0.6), Inches(0.6), Inches(12.0), Inches(6.0))
tf = tb.text_frame; tf.word_wrap = True

samples = [
    ("Câu 1. ĐKXĐ của phương trình ", r"\frac{2}{x - 4} - \frac{5}{x + 1} = 1", " là:"),
    ("Câu 3. Hệ phương trình: ", r"\begin{cases} x + y = -1 \\ 2x - y = 4 \end{cases}", ""),
    ("Câu 8. Giá trị biểu thức ", r"\sqrt{(2 - \sqrt{5})^2} = |2 - \sqrt{5}| = \sqrt{5} - 2", ""),
    ("Câu 11. Góc ở tâm ", r"\widehat{AOB} = 100^\circ", " và cung nhỏ "),
]
for idx, (pre, math_s, post) in enumerate(samples):
    p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
    p.space_after = Pt(18)
    r1 = p.add_run(); r1.text = pre; r1.font.name = "Times New Roman"; r1.font.size = Pt(30)
    add_omml_to_ppt_paragraph(p, math_s, size_pt=30)
    if post:
        r2 = p.add_run(); r2.text = post; r2.font.name = "Times New Roman"; r2.font.size = Pt(30)
    if idx == 3:
        add_omml_to_ppt_paragraph(p, r"\wideparen{AB}", size_pt=30)

out_pptx = os.path.abspath(r'TROLYTHIEN\TEMP\08.12\test_omml.pptx')
out_pdf = os.path.abspath(r'TROLYTHIEN\TEMP\08.12\test_omml.pdf')
out_png = os.path.abspath(r'TROLYTHIEN\TEMP\08.12\test_omml.png')
prs.save(out_pptx)

ppt = win32com.client.DispatchEx("PowerPoint.Application")
try:
    pres = ppt.Presentations.Open(out_pptx, ReadOnly=True, Untitled=False, WithWindow=False)
    pres.SaveAs(out_pdf, 32)
    pres.Close()
finally:
    ppt.Quit()

pdf = pymupdf.open(out_pdf)
pdf[0].get_pixmap(dpi=130).save(out_png)
pdf.close()
print("TEST OMML PPT RENDERED OK:", out_png)
