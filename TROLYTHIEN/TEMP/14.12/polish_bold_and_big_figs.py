import os, re, shutil, subprocess, pathlib
import pymupdf

BASE = pathlib.Path(r'TROLYTHIEN\TEMP\14.12')

# 1. Width upgrades per script (exact replacements)
WIDTH_MAP = {
    'build_de_chinh_thuc_678.py': [
        ("add_center_pic(doc, fig('t6_image1.png'), 9.2)", "add_center_pic(doc, fig('t6_image1.png'), 14.8)"),
        ("add_center_pic(doc, fig('t6_image2.png'), 9.2)", "add_center_pic(doc, fig('t6_image2.png'), 14.8)"),
        ("add_center_pic(doc, fig('t6_image3.png'), 9.0)", "add_center_pic(doc, fig('t6_image3.png'), 13.5)"),
        ("], fig('t6_image4.png'), pic_w_cm=4.1, size=13)", "], fig('t6_image4.png'), pic_w_cm=6.4, size=13)"),
        ("add_center_pic(doc, fig('t7_c7.png'), 4.6)", "add_center_pic(doc, fig('t7_c7.png'), 6.8)"),
        ("], fig('t7_c12.png'), pic_w_cm=4.1, size=13)", "], fig('t7_c12.png'), pic_w_cm=7.5, size=13)"),
        ("], fig('t7_b4b.png'), pic_w_cm=3.8, size=13)", "], fig('t7_b4b.png'), pic_w_cm=6.8, size=13)"),
        ("add_center_pic(doc, fig('t8_c6.png'), 10.6)", "add_center_pic(doc, fig('t8_c6.png'), 15.8)"),
        ("], fig('t8_c7.png'), pic_w_cm=3.6, size=13)", "], fig('t8_c7.png'), pic_w_cm=5.6, size=13)"),
        ("], fig('t8_b3.png'), pic_w_cm=4.0, size=13)", "], fig('t8_b3.png'), pic_w_cm=7.4, size=13)"),
        ("], fig('t8_b41.png'), pic_w_cm=3.7, size=13)", "], fig('t8_b41.png'), pic_w_cm=5.8, size=13)"),
        ("], fig('t8_b5.png'), pic_w_cm=3.8, size=13)", "], fig('t8_b5.png'), pic_w_cm=6.6, size=13)"),
        ("pp.add_run().add_picture(pic_opt, width=Cm(4.2))", "pp.add_run().add_picture(pic_opt, width=Cm(6.0))"),
    ],
    'build_de_du_phong_6789.py': [
        ("add_center_pic(doc, fig('t6dp_image1.png'), 9.0)", "add_center_pic(doc, fig('t6dp_image1.png'), 14.8)"),
        ("add_center_pic(doc, fig('t6dp_image2.png'), 9.0)", "add_center_pic(doc, fig('t6dp_image2.png'), 14.8)"),
        ("add_center_pic(doc, fig('t6dp_image3.png'), 8.8)", "add_center_pic(doc, fig('t6dp_image3.png'), 14.8)"),
        ("], fig('t6dp_image4.png'), pic_w_cm=4.1, size=13)", "], fig('t6dp_image4.png'), pic_w_cm=7.0, size=13)"),
        ("add_center_pic(doc, fig('t7dp_c7.png'), 4.6)", "add_center_pic(doc, fig('t7dp_c7.png'), 6.8)"),
        ("], fig('t7dp_c12.png'), pic_w_cm=4.1, size=13)", "], fig('t7dp_c12.png'), pic_w_cm=7.5, size=13)"),
        ("], fig('t7dp_b4b.png'), pic_w_cm=4.1, size=13)", "], fig('t7dp_b4b.png'), pic_w_cm=6.8, size=13)"),
        ("add_center_pic(doc, fig('t8dp_image1.png'), 10.4)", "add_center_pic(doc, fig('t8dp_image1.png'), 15.8)"),
        ("], fig('t8dp_image2.png'), pic_w_cm=3.5, size=13)", "], fig('t8dp_image2.png'), pic_w_cm=5.4, size=13)"),
        ("], fig('t8dp_image3.png'), pic_w_cm=4.6, size=13)", "], fig('t8dp_image3.png'), pic_w_cm=7.4, size=13)"),
        ("], fig('t8dp_image4.png'), pic_w_cm=3.7, size=13)", "], fig('t8dp_image4.png'), pic_w_cm=5.8, size=13)"),
        ("], fig('t8dp_image5.png'), pic_w_cm=4.1, size=13)", "], fig('t8dp_image5.png'), pic_w_cm=6.6, size=13)"),
        ("], fig('t9dp_image1.png'), pic_w_cm=3.6, size=13)", "], fig('t9dp_image1.png'), pic_w_cm=6.6, size=13)"),
        ("], fig('t9dp_image2.png'), pic_w_cm=3.8, size=13)", "], fig('t9dp_image2.png'), pic_w_cm=6.0, size=13)"),
        ("], fig('t9dp_image3.png'), pic_w_cm=3.7, size=13)", "], fig('t9dp_image3.png'), pic_w_cm=5.2, size=13)"),
        ("pp.add_run().add_picture(pic_opt, width=Cm(4.0))", "pp.add_run().add_picture(pic_opt, width=Cm(6.0))"),
    ],
    'build_de_hoa_nhap_679.py': [
        ("add_center_pic(doc, cfig('t6_image1.png'), 9.0)", "add_center_pic(doc, cfig('t6_image1.png'), 14.8)"),
        ("add_center_pic(doc, cfig('t6_image2.png'), 9.0)", "add_center_pic(doc, cfig('t6_image2.png'), 14.8)"),
        ("add_center_pic(doc, cfig('t6_image3.png'), 8.8)", "add_center_pic(doc, cfig('t6_image3.png'), 13.5)"),
        ("], cfig('t6_image4.png'), pic_w_cm=4.0, size=13)", "], cfig('t6_image4.png'), pic_w_cm=6.4, size=13)"),
        ("add_center_pic(doc, cfig('t7_c7.png'), 4.5)", "add_center_pic(doc, cfig('t7_c7.png'), 6.8)"),
        ("], cfig('t7_c12.png'), pic_w_cm=4.0, size=13)", "], cfig('t7_c12.png'), pic_w_cm=7.5, size=13)"),
        ("], cfig('t7_b4b.png'), pic_w_cm=3.8, size=13)", "], cfig('t7_b4b.png'), pic_w_cm=6.8, size=13)"),
        ("], hfig('t9hn_image1.png'), pic_w_cm=4.0, size=13)", "], hfig('t9hn_image1.png'), pic_w_cm=5.4, size=13)"),
        ("], hfig('t9hn_image2.png'), pic_w_cm=3.8, size=13)", "], hfig('t9hn_image2.png'), pic_w_cm=5.2, size=13)"),
    ]
}

for fn, replacements in WIDTH_MAP.items():
    p = BASE / fn
    txt = p.read_text(encoding='utf-8')

    # A. Auto-bold A., B., C., D. inside add_opts_row
    old_call = "add_rich(p, opts[idx], size=size)"
    new_call = "add_rich(p, re.sub(r'^([A-D]\\.)(\\s+)', r'**\\1**\\2', opts[idx]), size=size)"
    if new_call not in txt:
        assert old_call in txt, f"Missing {old_call} in {fn}"
        txt = txt.replace(old_call, new_call, 1)

    # B. Bold inline A. B. C. D. lines inside add_text_with_right_pic (exact 4-option inline strings)
    # Match lines like: "A. $11\\%$.        B. $50\\%$.        C. $25\\%$.        D. $8\\%$."
    def bold_inline_opts(m):
        s = m.group(0)
        s = re.sub(r'(?<!\*\*)([A-D]\.)(\s+)', r'**\1**\2', s)
        return s

    txt = re.sub(r'"A\. [^"\n]+B\. [^"\n]+C\. [^"\n]+D\. [^"\n]+"', bold_inline_opts, txt)

    # C. Enlarge figures
    for old_s, new_s in replacements:
        if new_s not in txt:
            assert old_s in txt, f"Missing {old_s} in {fn}"
            txt = txt.replace(old_s, new_s, 1)

    p.write_text(txt, encoding='utf-8')
    print(f"Patched {fn} OK")
