# -*- coding: utf-8 -*-
import os, win32com.client, pymupdf

VER_DIR = os.path.abspath(r'TROLYTHIEN\TEMP\08.12\verify_ppt')
os.makedirs(VER_DIR, exist_ok=True)

p6 = os.path.abspath(r'TROLYTHIEN\4_DUYET_DE\Ket_qua\08.12\Bo_5_De_Toan_6_HKI_2026_2027\Dap_An_Bo_5_De_Toan_6_HKI_2026_2027.pptx')
p9 = os.path.abspath(r'TROLYTHIEN\4_DUYET_DE\Ket_qua\08.12\Bo_5_De_Toan_9_HKI_2026_2027\Dap_An_Bo_5_De_Toan_9_HKI_2026_2027.pptx')

ppt = win32com.client.DispatchEx("PowerPoint.Application")
try:
    for tag, src, sample_slides in [
        ("P6", p6, [1, 3, 5, 10, 12]),
        ("P9", p9, [1, 3, 7, 10, 13]),
    ]:
        pdf_path = os.path.join(VER_DIR, f"{tag}.pdf")
        pres = ppt.Presentations.Open(src, ReadOnly=True, Untitled=False, WithWindow=False)
        pres.SaveAs(pdf_path, 32)  # 32 = ppSaveAsPDF
        pres.Close()
        pdf = pymupdf.open(pdf_path)
        print(f"[{tag}] Exported {len(pdf)} slides")
        for s in sample_slides:
            if s <= len(pdf):
                pdf[s - 1].get_pixmap(dpi=120).save(os.path.join(VER_DIR, f"{tag}_s{s:02d}.png"))
        pdf.close()
finally:
    ppt.Quit()
print("PPT VISUAL VERIFY RENDERED OK!")
