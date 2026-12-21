import os
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, PathPatch
from matplotlib.path import Path

os.makedirs("TROLYTHIEN/TEMP/19.12", exist_ok=True)

fig, ax = plt.subplots(figsize=(12, 7.2), dpi=300)
fig.patch.set_facecolor("#FFFFFF")
ax.set_facecolor("#FFFFFF")
ax.set_xlim(0, 120)
ax.set_ylim(0, 72)
ax.axis("off")

def draw_curve(x1, y1, x2, y2, color, lw=2.8):
    mid_x = (x1 + x2) / 2.0
    verts = [(x1, y1), (mid_x, y1), (mid_x, y2), (x2, y2)]
    codes = [Path.MOVETO, Path.CURVE4, Path.CURVE4, Path.CURVE4]
    patch = PathPatch(Path(verts, codes), facecolor="none", edgecolor=color, lw=lw, zorder=1)
    ax.add_patch(patch)

def draw_box(cx, cy, w, h, text, bg, border, text_color="#111827", fontsize=10, bold=True, radius=1.6, zorder=3):
    x = cx - w / 2.0
    y = cy - h / 2.0
    box = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0.3,rounding_size={radius}",
        facecolor=bg, edgecolor=border, linewidth=1.8, zorder=zorder
    )
    ax.add_patch(box)
    ax.text(
        cx, cy, text,
        ha="center", va="center",
        fontsize=fontsize,
        fontweight="bold" if bold else "normal",
        color=text_color,
        family="DejaVu Sans",
        linespacing=1.35,
        zorder=zorder + 1
    )

# Center node
cx, cy = 60, 36
draw_box(
    cx, cy, 28, 12,
    "SẢN PHẨM 1\nCHỦ ĐỘNG PHÒNG,\nCHỐNG THIÊN TAI",
    bg="#FEF3C7", border="#D97706", text_color="#92400E", fontsize=11.5, bold=True, radius=2.2, zorder=5
)

# Branch 1: Top-Left (Blue)
b1x, b1y = 30, 56
draw_curve(cx - 10, cy + 4, b1x + 12, b1y, "#2563EB", 3.2)
draw_box(b1x, b1y, 24, 8, "1. CHỌN 2 LOẠI THIÊN TAI\n& DẤU HIỆU NHẬN BIẾT", "#DBEAFE", "#2563EB", "#1E3A8A", 9.5, True)

draw_curve(b1x - 12, b1y + 1.5, 13, 64, "#60A5FA", 2.0)
draw_box(8.5, 64, 15, 6, "Bão, Dông sét,\nLũ lụt, Sạt lở đất", "#EFF6FF", "#60A5FA", "#1E40AF", 8.5, False)

draw_curve(b1x - 12, b1y - 1.5, 13, 49, "#60A5FA", 2.0)
draw_box(8.5, 49, 15, 6.5, "Nêu dấu hiệu hoặc\ncảnh báo nhận biết", "#EFF6FF", "#60A5FA", "#1E40AF", 8.5, False)

# Branch 2: Bottom-Left (Green)
b2x, b2y = 30, 16
draw_curve(cx - 10, cy - 4, b2x + 12, b2y, "#059669", 3.2)
draw_box(b2x, b2y, 24, 8, "2. TỰ BẢO VỆ AN TOÀN\n& GIẢI THÍCH LÝ DO", "#D1FAE5", "#059669", "#065F46", 9.5, True)

draw_curve(b2x - 12, b2y + 1.5, 13, 23, "#34D399", 2.0)
draw_box(8.5, 23, 15, 6.5, "Ít nhất 2 việc cần làm\ncho mỗi loại thiên tai", "#ECFDF5", "#34D399", "#065F46", 8.5, False)

draw_curve(b2x - 12, b2y - 1.5, 13, 8, "#34D399", 2.0)
draw_box(8.5, 8, 15, 6, "Giải thích ngắn gọn\nvì sao cần làm vậy", "#ECFDF5", "#34D399", "#065F46", 8.5, False)

# Branch 3: Top-Right (Orange/Red)
b3x, b3y = 90, 56
draw_curve(cx + 10, cy + 4, b3x - 12, b3y, "#EA580C", 3.2)
draw_box(b3x, b3y, 24, 8, "3. THÔNG ĐIỆP\nTUYÊN TRUYỀN", "#FFEDD5", "#EA580C", "#9A3412", 9.5, True)

draw_curve(b3x + 12, b3y + 1.5, 107, 64, "#FB923C", 2.0)
draw_box(111.5, 64, 15, 6, "01 thông điệp ngắn,\nrõ ràng, dễ nhớ", "#FFF7ED", "#FB923C", "#9A3412", 8.5, False)

draw_curve(b3x + 12, b3y - 1.5, 107, 49, "#FB923C", 2.0)
draw_box(111.5, 49, 15, 6.5, "Lan tỏa ý thức chủ động\nphòng, chống thiên tai", "#FFF7ED", "#FB923C", "#9A3412", 8.5, False)

# Branch 4: Bottom-Right (Purple)
b4x, b4y = 90, 16
draw_curve(cx + 10, cy - 4, b4x - 12, b4y, "#7C3AED", 3.2)
draw_box(b4x, b4y, 24, 8, "4. HÌNH THỨC THỂ HIỆN\n& TIÊU CHÍ ĐÁNH GIÁ", "#EDE9FE", "#7C3AED", "#5B21B6", 9.5, True)

draw_curve(b4x + 12, b4y + 1.5, 107, 23, "#A78BFA", 2.0)
draw_box(111.5, 23, 16, 8.2, "Vẽ tranh A3 • Poster A3/A2\nPowerPoint 4–6 slide\nSắm vai 3–5 phút", "#F5F3FF", "#A78BFA", "#5B21B6", 7.8, False)

draw_curve(b4x + 12, b4y - 1.5, 107, 8, "#A78BFA", 2.0)
draw_box(111.5, 8, 15, 6.5, "Xếp loại Đạt khi đủ\ntiêu chí 1, 2, 3 (Bảng 1)", "#F5F3FF", "#A78BFA", "#5B21B6", 8.2, False)

plt.tight_layout(pad=0.3)
out_path = "TROLYTHIEN/TEMP/19.12/mindmap_san_pham_1.png"
plt.savefig(out_path, dpi=300, facecolor="#FFFFFF", bbox_inches="tight")
print("Saved:", out_path)
