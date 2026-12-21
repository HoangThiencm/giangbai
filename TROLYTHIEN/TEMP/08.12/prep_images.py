# -*- coding: utf-8 -*-
import os
from PIL import Image, ImageDraw, ImageFont

OUT_IMG = r"TROLYTHIEN\TEMP\08.12\fixed_img"
os.makedirs(OUT_IMG, exist_ok=True)

# 1. Crop Tin 6 Câu 7 image1.png (remove Chrome UI, taskbar, and green ĐÁP ÁN ĐÚNG)
img6 = Image.open(r"TROLYTHIEN\TEMP\08.12\img\DE__CUONG_TIN_6_-_HKI_-_2026-2027\image1.png")
w, h = img6.size
# The illustration sits roughly at x: 35%..71%, y: 27%..62%
crop6 = img6.crop((int(w * 0.35), int(h * 0.275), int(w * 0.705), int(h * 0.618)))
crop6.save(os.path.join(OUT_IMG, "tin6_cau7_clean.png"))
print("Saved tin6_cau7_clean.png:", crop6.size)

# 2. Crop Tin 7 Câu 12 image1.png (remove pink callout box on right side)
img7 = Image.open(r"TROLYTHIEN\TEMP\08.12\img\DE__CUONG_TIN_7_-_HKI_-_2026-2027\image1.png")
w7, h7 = img7.size
# Table columns A..G end around x = 77% (pink box starts around 79%)
crop7 = img7.crop((0, 0, int(w7 * 0.77), h7))
crop7.save(os.path.join(OUT_IMG, "tin7_cau12_clean.png"))
print("Saved tin7_cau12_clean.png:", crop7.size)

# 3. Create clean Excel-style table for Tin 7 Phần III Câu 3 highlighting E6, F6, G7
W, H = 760, 320
im = Image.new("RGB", (W, H), "white")
dr = ImageDraw.Draw(im)
try:
    font_b = ImageFont.truetype(r"C:\Windows\Fonts\timesbd.ttf", 18)
    font_r = ImageFont.truetype(r"C:\Windows\Fonts\times.ttf", 17)
    font_h = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 15)
except Exception:
    font_b = font_r = font_h = ImageFont.load_default()

cols = ["", "A", "B", "C", "D", "E", "F", "G"]
col_w = [36, 65, 95, 95, 95, 165, 95, 95]
xs = [10]
for cw in col_w:
    xs.append(xs[-1] + cw)

row_h = 30
ys = [10 + i * row_h for i in range(10)] # header + rows 1..8 (indices 0..8)

# Draw column headers (row 0)
for ci, label in enumerate(cols):
    dr.rectangle([xs[ci], ys[0], xs[ci+1], ys[1]], fill="#E6E6E6", outline="#B0B0B0")
    dr.text((xs[ci] + col_w[ci]//2 - 6, ys[0] + 6), label, fill="#222222", font=font_h)

# Draw row headers 1..8
for r in range(1, 9):
    dr.rectangle([xs[0], ys[r], xs[1], ys[r+1]], fill="#E6E6E6", outline="#B0B0B0")
    dr.text((xs[0] + 12, ys[r] + 6), str(r), fill="#222222", font=font_h)
    for ci in range(1, len(cols)):
        dr.rectangle([xs[ci], ys[r], xs[ci+1], ys[r+1]], fill="white", outline="#D9D9D9")

# Title in row 2
dr.text((xs[1] + 20, ys[2] + 5), "SỐ CÂY HOA ĐÃ TRỒNG CỦA LỚP 7/1", fill="#000000", font=font_b)

# Table data (rows 4..8)
data = {
    4: ["", "Hoa hồng", "Hoa lan", "Hoa cúc", "Tổng số cây hoa", "", ""],
    5: ["Tổ 1", "14", "16", "22", "=SUM(B5:D5)", "", ""],
    6: ["Tổ 2", "23", "17", "23", "", "", ""],
    7: ["Tổ 3", "21", "12", "24", "", "", ""],
    8: ["Tổ 4", "33", "34", "13", "", "", ""],
}
highlights = {(6, 5): "#FFF2CC", (6, 6): "#D9E1F2", (7, 7): "#FCE4D6"} # (row, col_idx): E6, F6, G7

for r in range(4, 9):
    for ci in range(1, 8):
        fill = highlights.get((r, ci), "white")
        dr.rectangle([xs[ci], ys[r], xs[ci+1], ys[r+1]], fill=fill, outline="#000000")
        txt = data[r][ci - 1]
        if txt:
            f = font_b if r == 4 else font_r
            dr.text((xs[ci] + 6, ys[r] + 6), txt, fill="#000000", font=f)

# Label E6, F6, G7 subtly inside highlighted cells
dr.text((xs[5] + 62, ys[6] + 6), "(E6)", fill="#7F6000", font=font_h)
dr.text((xs[6] + 30, ys[6] + 6), "(F6)", fill="#1F4E79", font=font_h)
dr.text((xs[7] + 30, ys[7] + 6), "(G7)", fill="#833C0C", font=font_h)

im.save(os.path.join(OUT_IMG, "tin7_tl3_clean.png"))
print("Saved tin7_tl3_clean.png:", im.size)
