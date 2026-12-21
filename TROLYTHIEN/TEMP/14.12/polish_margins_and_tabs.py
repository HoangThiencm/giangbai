import re, pathlib

BASE = pathlib.Path(r'TROLYTHIEN\TEMP\14.12')
SCRIPTS = [
    'build_de_chinh_thuc_678.py',
    'build_de_du_phong_6789.py',
    'build_de_hoa_nhap_679.py',
]

for fn in SCRIPTS:
    p = BASE / fn
    txt = p.read_text(encoding='utf-8')

    # 1. Margins: left=2.0cm, right=1.5cm, top=1.0cm, bottom=1.0cm (usable width = 17.50cm)
    txt = txt.replace("sec.top_margin = Cm(0.70); sec.bottom_margin = Cm(0.70)",
                      "sec.top_margin = Cm(1.00); sec.bottom_margin = Cm(1.00)")
    txt = txt.replace("sec.left_margin = Cm(1.10); sec.right_margin = Cm(1.05)",
                      "sec.left_margin = Cm(2.00); sec.right_margin = Cm(1.50)")

    # 2. Header table & usable width 18.85 -> 17.50
    txt = txt.replace("c0.width = Cm(7.8); c1.width = Cm(10.6)", "c0.width = Cm(7.5); c1.width = Cm(10.0)")
    txt = txt.replace("c0.width = Cm(7.8); c1.width = Cm(10.7)", "c0.width = Cm(7.5); c1.width = Cm(10.0)")
    txt = txt.replace("18.85", "17.50")

    # 3. HDC table widths fit 17.50cm cleanly
    txt = txt.replace("cell.width = Cm(2.0 if i == 0 else 1.36)", "cell.width = Cm(1.9 if i == 0 else 1.30)")
    txt = txt.replace("cell.width = Cm(2.0 if i == 0 else 1.37)", "cell.width = Cm(1.9 if i == 0 else 1.30)")
    txt = txt.replace("c0.width = Cm(2.3); c1.width = Cm(14.3); c2.width = Cm(1.8)",
                      "c0.width = Cm(2.2); c1.width = Cm(13.5); c2.width = Cm(1.8)")
    txt = txt.replace("c0.width = Cm(2.2); c1.width = Cm(14.5); c2.width = Cm(1.8)",
                      "c0.width = Cm(2.2); c1.width = Cm(13.5); c2.width = Cm(1.8)")
    txt = txt.replace("c0.width = Cm(2.4); c1.width = Cm(14.3); c2.width = Cm(1.8)",
                      "c0.width = Cm(2.2); c1.width = Cm(13.5); c2.width = Cm(1.8)")
    txt = txt.replace("c.width = Cm(6.13)", "c.width = Cm(5.83)")
    txt = txt.replace("c.width = Cm(6.16)", "c.width = Cm(5.83)")

    # 4. Auto-indent 1 tab (1.0 cm) for a), b), c), d) in add_p
    old_add_p = "    pf.space_before = Pt(sb); pf.space_after = Pt(sa); pf.line_spacing = ls\n    if text:"
    new_add_p = (
        "    pf.space_before = Pt(sb); pf.space_after = Pt(sa); pf.line_spacing = ls\n"
        "    if text and re.match(r'^(\\*\\*)?[a-d]\\)(\\*\\*)?\\s+', text):\n"
        "        pf.first_line_indent = Cm(1.0)\n"
        "    if text:"
    )
    if "pf.first_line_indent = Cm(1.0)" not in txt:
        assert old_add_p in txt, f"Missing add_p anchor in {fn}"
        txt = txt.replace(old_add_p, new_add_p, 1)

    # 5. Auto-indent 1 tab (1.0 cm) for a), b), c), d) in add_text_with_right_pic
    old_side = "        p.paragraph_format.space_after = Pt(0.5); p.paragraph_format.line_spacing = 1.00\n        add_rich(p, ln, size=size)"
    new_side = (
        "        p.paragraph_format.space_after = Pt(0.5); p.paragraph_format.line_spacing = 1.00\n"
        "        if re.match(r'^(\\*\\*)?[a-d]\\)(\\*\\*)?\\s+', ln):\n"
        "            p.paragraph_format.first_line_indent = Cm(1.0)\n"
        "        add_rich(p, ln, size=size)"
    )
    if new_side not in txt:
        assert old_side in txt, f"Missing side_pic anchor in {fn}"
        txt = txt.replace(old_side, new_side, 1)

    # 6. Auto-indent 1 tab (1.0 cm) for column 0 of add_opts_row when used for a), b), c), d)
    old_opt = "            p = cell.paragraphs[0]; p.paragraph_format.space_after = Pt(1); p.paragraph_format.line_spacing = 1.00\n            add_rich(p, re.sub(r'^([A-D]\\.)(\\s+)', r'**\\1**\\2', opts[idx]), size=size)"
    new_opt = (
        "            p = cell.paragraphs[0]; p.paragraph_format.space_after = Pt(1); p.paragraph_format.line_spacing = 1.00\n"
        "            if c == 0 and re.match(r'^(\\*\\*)?[a-d]\\)(\\*\\*)?\\s+', opts[idx]):\n"
        "                p.paragraph_format.first_line_indent = Cm(1.0)\n"
        "            add_rich(p, re.sub(r'^([A-D]\\.)(\\s+)', r'**\\1**\\2', opts[idx]), size=size)"
    )
    if new_opt not in txt:
        assert old_opt in txt, f"Missing opts_row anchor in {fn}"
        txt = txt.replace(old_opt, new_opt, 1)

    p.write_text(txt, encoding='utf-8')
    print(f"Updated margins & tabs in {fn}")
