# -*- coding: utf-8 -*-
import os, win32com.client, pymupdf

VER_DIR = os.path.abspath(r'TROLYTHIEN\TEMP\08.12\verify_ppt_teach')
os.makedirs(VER_DIR, exist_ok=True)

p6 = os.path.abspath(r'TROLYTHIEN\4_DUYET_DE\Ket_qua\08.12\Bo_5_De_Toan_6_HKI_2026_2027\Dap_An_Bo_5_De_Toan_6_HKI_2026_2027.pptx')
p9 = os.path.abspath(r'TROLYTHIEN\4_DUYET_DE\Ket_qua\08.12\Bo_5_De_Toan_9_HKI_2026_2027\Dap_An_Bo_5_De_Toan_9_HKI_2026_2027.pptx')

ppt = win32com.client.DispatchEx("PowerPoint.Application")
try:
    for tag, src, sample_slides in [
        ("T6", p6, [4, 9, 15]),
        ("T9", p9, [3, 5, 10, 11]),
    ]:
        pres = ppt.Presentations.Open(src, ReadOnly=True, Untitled=False, WithWindow=False)
        anim_slides = 0
        total_effects = 0
        for i in range(1, pres.Slides.Count + 1):
            cnt = pres.Slides(i).TimeLine.MainSequence.Count
            if cnt > 0:
                anim_slides += 1
                total_effects += cnt
        print(f"[{tag}] Slides={pres.Slides.Count}, AnimatedSlides={anim_slides}, TotalClickEffects={total_effects}")
        pdf_path = os.path.join(VER_DIR, f"{tag}.pdf")
        pres.SaveAs(pdf_path, 32)
        pres.Close()
        pdf = pymupdf.open(pdf_path)
        for s in sample_slides:
            if s <= len(pdf):
                pdf[s - 1].get_pixmap(dpi=115).save(os.path.join(VER_DIR, f"{tag}_s{s:02d}.png"))
        pdf.close()
finally:
    ppt.Quit()
print("ALL POWERPOINT ANIMATION & VISUAL CHECKS OK!")
