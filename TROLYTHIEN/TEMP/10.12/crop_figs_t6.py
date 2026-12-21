# -*- coding: utf-8 -*-
import os, fitz

PDF6 = os.path.abspath(r'TROLYTHIEN\4_DUYET_DE\Dau_vao\09.12-tham dinh de thi toan 6\TOAN 6\ĐỀ_CƯƠNG_CKI_TOÁN_6_2026-2027.pdf')
OUT6 = os.path.abspath(r'TROLYTHIEN\TEMP\10.12\figs_dc_toan6_clean')
os.makedirs(OUT6, exist_ok=True)

doc = fitz.open(PDF6)
def crop(page_idx, x0, y0, x1, y1, name):
    p = doc[page_idx]
    r = p.rect
    rect = fitz.Rect(r.width*x0, r.height*y0, r.width*x1, r.height*y1)
    p.get_pixmap(dpi=250, clip=rect).save(os.path.join(OUT6, name))
    print("Saved:", name)

# Page 2 (idx 1): Bai 14.1, 14.2, 14.3
crop(1, 0.22, 0.465, 0.84, 0.565, 't6_b14_1.png')
crop(1, 0.13, 0.610, 0.78, 0.735, 't6_b14_2.png')
crop(1, 0.12, 0.775, 0.40, 0.885, 't6_b14_3.png')

# Page 3 (idx 2): De 1 Cau 7, Cau 8
crop(2, 0.12, 0.398, 0.83, 0.532, 't6_d1_c7.png')
crop(2, 0.12, 0.570, 0.71, 0.680, 't6_d1_c8.png')

# Page 4 (idx 3): De 1 Bai 3
crop(3, 0.12, 0.245, 0.64, 0.358, 't6_d1_b3.png')

# Page 5 (idx 4): De 2 Cau 8
crop(4, 0.37, 0.162, 0.66, 0.270, 't6_d2_c8.png')

# Page 6 (idx 5): De 2 Bai 4, Bai 6
crop(5, 0.12, 0.072, 0.75, 0.205, 't6_d2_b4.png')
crop(5, 0.50, 0.440, 0.82, 0.595, 't6_d2_b6.png')

doc.close()
print("ALL TOAN 6 CROPS DONE!")
