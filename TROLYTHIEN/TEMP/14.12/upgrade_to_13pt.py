# -*- coding: utf-8 -*-
import os, re

scripts = [
    r'TROLYTHIEN\TEMP\14.12\build_de_chinh_thuc_678.py',
    r'TROLYTHIEN\TEMP\14.12\build_de_du_phong_6789.py',
    r'TROLYTHIEN\TEMP\14.12\build_de_hoa_nhap_679.py',
]

omml_block_old = '''            if omml is not None:
                p._element.append(omml)'''
omml_block_new = '''            if omml is not None:
                sz2 = str(int(size * 2))
                for mr in omml.findall('.//{http://schemas.openxmlformats.org/officeDocument/2006/math}r'):
                    wrpr = mr.find('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}rPr')
                    if wrpr is None:
                        wrpr = OxmlElement('w:rPr')
                        mr.insert(0, wrpr)
                    for tag_n in ('w:sz', 'w:szCs'):
                        el = wrpr.find(qn(tag_n))
                        if el is None:
                            el = OxmlElement(tag_n); wrpr.append(el)
                        el.set(qn('w:val'), sz2)
                p._element.append(omml)'''

for sp in scripts:
    with open(sp, 'r', encoding='utf-8') as f:
        code = f.read()

    # 1. Margins compact for 13pt fitting cleanly into 2 A4 pages
    code = re.sub(r'sec\.top_margin\s*=\s*Cm\([0-9.]+\);\s*sec\.bottom_margin\s*=\s*Cm\([0-9.]+\)',
                  'sec.top_margin = Cm(0.70); sec.bottom_margin = Cm(0.70)', code)
    code = re.sub(r'sec\.left_margin\s*=\s*Cm\([0-9.]+\);\s*sec\.right_margin\s*=\s*Cm\([0-9.]+\)',
                  'sec.left_margin = Cm(1.10); sec.right_margin = Cm(1.05)', code)

    # 2. Default size=13 in helpers
    code = re.sub(r'def add_rich\(p, text, size=[0-9.]+,', 'def add_rich(p, text, size=13,', code)
    code = re.sub(r'def add_p\(container, text="", size=[0-9.]+, bold=False, italic=False, align=WD_ALIGN_PARAGRAPH\.JUSTIFY, sb=0, sa=[0-9.]+, ls=[0-9.]+\):',
                  'def add_p(container, text="", size=13, bold=False, italic=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY, sb=0, sa=0.5, ls=1.00):', code)
    code = re.sub(r'def add_opts_row\(doc, opts, cols=4, size=[0-9.]+\):',
                  'def add_opts_row(doc, opts, cols=4, size=13):', code)
    code = re.sub(r'def add_text_with_right_pic\(doc, lines, img_path, pic_w_cm=[0-9.]+, size=[0-9.]+\):',
                  'def add_text_with_right_pic(doc, lines, img_path, pic_w_cm=4.4, size=13):', code)

    # 3. Scale OMML math font size to match 13pt
    if omml_block_old in code:
        code = code.replace(omml_block_old, omml_block_new, 1)

    # 4. Split so HDC stays clean 11pt while entire Exam is 13pt
    parts = code.split('def add_hdc_section(')
    assert len(parts) == 2
    head_part = parts[0]
    idx_end_hdc = parts[1].find('# ========')
    hdc_part = parts[1][:idx_end_hdc]
    exams_part = parts[1][idx_end_hdc:]

    # Header & cell padding
    head_part = head_part.replace('size=11.5', 'size=13').replace('size=11', 'size=12')
    head_part = head_part.replace('set_cell_margins(cell, 10, 10, 40, 20)', 'set_cell_margins(cell, 2, 2, 18, 10)')
    head_part = head_part.replace('set_cell_margins(cell, 8, 8, 35, 18)', 'set_cell_margins(cell, 2, 2, 18, 10)')
    head_part = head_part.replace('Cm(18.4 / cols)', 'Cm(18.85 / cols)').replace('Cm(18.5 / cols)', 'Cm(18.85 / cols)')
    head_part = head_part.replace('Cm(18.4 - pic_w_cm - 0.3)', 'Cm(18.85 - pic_w_cm - 0.25)').replace('Cm(18.5 - pic_w_cm - 0.3)', 'Cm(18.85 - pic_w_cm - 0.25)')
    head_part = head_part.replace('p.paragraph_format.space_after = Pt(2); p.paragraph_format.line_spacing = 1.06', 'p.paragraph_format.space_after = Pt(0.5); p.paragraph_format.line_spacing = 1.00')
    head_part = head_part.replace('p.paragraph_format.space_after = Pt(1.8); p.paragraph_format.line_spacing = 1.05', 'p.paragraph_format.space_after = Pt(0.5); p.paragraph_format.line_spacing = 1.00')
    head_part = head_part.replace('p.paragraph_format.line_spacing = 1.05', 'p.paragraph_format.line_spacing = 1.00')
    head_part = head_part.replace('p.paragraph_format.line_spacing = 1.04', 'p.paragraph_format.line_spacing = 1.00')
    head_part = head_part.replace('p.paragraph_format.space_before = Pt(2); p.paragraph_format.space_after = Pt(2)', 'p.paragraph_format.space_before = Pt(1); p.paragraph_format.space_after = Pt(1)')

    # Upgrade ALL explicit exam sizes to 13pt
    exams_part = re.sub(r'size=(10\.[0-9]|11\.5|11|10\.8|10\.6|10\.5|10\.4|10\.2)', 'size=13', exams_part)
    # Compact spacing & image widths slightly so 13pt fits strictly in 2 pages A4
    exams_part = re.sub(r'sa=(2\.5|2|1\.5|1\.8|3)', 'sa=0.8', exams_part)
    exams_part = re.sub(r'sb=(3|2\.5|2|1\.5)', 'sb=1.5', exams_part)
    exams_part = exams_part.replace('11.5)', '9.2)').replace('11.2)', '9.0)').replace('11.0)', '8.8)').replace('12.8)', '10.6)').replace('12.6)', '10.4)').replace('10.8)', '8.8)')
    exams_part = exams_part.replace('pic_w_cm=6.5', 'pic_w_cm=5.0').replace('pic_w_cm=6.4', 'pic_w_cm=5.0').replace('pic_w_cm=6.2', 'pic_w_cm=4.8').replace('pic_w_cm=5.8', 'pic_w_cm=4.6').replace('pic_w_cm=5.4', 'pic_w_cm=4.4').replace('pic_w_cm=5.0', 'pic_w_cm=4.1').replace('pic_w_cm=4.8', 'pic_w_cm=4.0').replace('pic_w_cm=4.5', 'pic_w_cm=3.8').replace('pic_w_cm=4.4', 'pic_w_cm=3.8').replace('pic_w_cm=4.2', 'pic_w_cm=3.7')
    exams_part = exams_part.replace('add_dots(doc, 4)', 'add_dots(doc, 2)').replace('add_dots(doc, 3)', 'add_dots(doc, 1)').replace('add_dots(doc, 2)', 'add_dots(doc, 1)')

    with open(sp, 'w', encoding='utf-8') as f:
        f.write(head_part + 'def add_hdc_section(' + hdc_part + exams_part)
    print('Upgraded to 13pt:', os.path.basename(sp))
