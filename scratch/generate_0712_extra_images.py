import os, math
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Polygon, Rectangle, FancyBboxPatch, Wedge

OUT_DIR = "TROLYTHIEN/TEMP/07.12/images"
os.makedirs(OUT_DIR, exist_ok=True)
plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['mathtext.fontset'] = 'stix'

def save_fig(fig, name, dpi=300):
    path = os.path.join(OUT_DIR, name)
    fig.savefig(path, dpi=dpi, bbox_inches='tight', facecolor='white', edgecolor='none', pad_inches=0.1)
    plt.close(fig)
    print(f"Saved: {name}")

# 1. Chong chóng 2 cánh quay nửa vòng quanh O (Toán 6 Bài 22 - H.5.6)
fig, axes = plt.subplots(1, 3, figsize=(9.2, 2.8))
fig.patch.set_facecolor('white')
angles = [0, 60, 180]
lbls = ["Vị trí ban đầu ($0^\\circ$)", "Đang quay ($60^\\circ$)", "Quay nửa vòng ($180^\\circ$ - trùng khít)"]
for ax, ang, t in zip(axes, angles, lbls):
    ax.set_aspect('equal'); ax.axis('off'); ax.set_xlim(-1.5, 1.5); ax.set_ylim(-1.4, 1.5)
    ax.set_title(t, fontsize=9, fontweight='bold', pad=4)
    # Outline of initial position
    base_blade1 = [(0,0), (-0.28, 1.15), (0.22, 1.15)]
    base_blade2 = [(0,0), (0.28, -1.15), (-0.22, -1.15)]
    ax.add_patch(Polygon(base_blade1, closed=True, fill=False, ec='#2563EB', lw=1.2, ls='--'))
    ax.add_patch(Polygon(base_blade2, closed=True, fill=False, ec='#2563EB', lw=1.2, ls='--'))
    # Rotated blades
    rad = math.radians(ang)
    def rot(pts):
        return [(x*math.cos(rad)-y*math.sin(rad), x*math.sin(rad)+y*math.cos(rad)) for x,y in pts]
    ax.add_patch(Polygon(rot(base_blade1), closed=True, fc='#EF4444', ec='#991B1B', lw=1.3, alpha=0.85))
    ax.add_patch(Polygon(rot(base_blade2), closed=True, fc='#EF4444', ec='#991B1B', lw=1.3, alpha=0.85))
    ax.plot(0, 0, 'o', color='#FACC15', mec='#111827', ms=6.5, zorder=5)
    ax.text(0.18, -0.15, "$O$", fontsize=10.5, fontweight='bold')
save_fig(fig, "hinh_toan6_bai22_chong_chong.png")

# 2. Ngôi sao 4 cánh gấp cắt (Toán 6 Luyện tập chung Chương V)
fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.0))
fig.patch.set_facecolor('white')
# Left: Star with 4 axes
ax = axes[0]; ax.set_aspect('equal'); ax.axis('off'); ax.set_xlim(-1.5, 1.5); ax.set_ylim(-1.5, 1.5)
ax.set_title("Ngôi sao 4 cánh (4 trục & tâm O)", fontsize=9.5, fontweight='bold')
star = [(0,1.2),(0.35,0.35),(1.2,0),(0.35,-0.35),(0,-1.2),(-0.35,-0.35),(-1.2,0),(-0.35,0.35)]
ax.add_patch(Polygon(star, closed=True, fc='#FCA5A5', ec='#111827', lw=1.6))
for (x1,y1,x2,y2) in [(-1.35,0,1.35,0),(0,-1.35,0,1.35),(-1.1,-1.1,1.1,1.1),(-1.1,1.1,1.1,-1.1)]:
    ax.plot([x1,x2],[y1,y2], ls='--', color='#2563EB', lw=1.1)
ax.plot(0,0,'o',color='#DC2626',ms=5)

# Right: Folded triangle + 1 cut line
ax = axes[1]; ax.set_aspect('equal'); ax.axis('off'); ax.set_xlim(-0.2, 1.5); ax.set_ylim(-0.2, 1.5)
ax.set_title("Gấp giấy & cắt 1 nhát", fontsize=9.5, fontweight='bold')
ax.add_patch(Polygon([(0,0),(1.2,0),(1.2,1.2)], closed=True, fc='#E0F2FE', ec='#111827', lw=1.5))
ax.plot([0.35, 1.2], [0.35, 0], ls='--', color='#DC2626', lw=2.0)
ax.text(0.85, 0.35, "Đường cắt", color='#DC2626', fontsize=9, fontweight='bold')
save_fig(fig, "hinh_toan6_ltc5_ngoi_sao.png")

# 3. Vẽ mặt cười đối xứng qua trục d trên lưới ô vuông (Toán 6 BTCC V - Bài 5.19)
fig, ax = plt.subplots(figsize=(4.4, 3.6))
ax.set_aspect('equal'); ax.set_xlim(-4.5, 4.5); ax.set_ylim(-4.2, 4.5)
for g in range(-4, 5):
    ax.axhline(g, color='#CBD5E1', lw=0.6, zorder=0)
    ax.axvline(g, color='#CBD5E1', lw=0.6, zorder=0)
ax.axis('off')
ax.add_patch(Circle((0, 0), 3.2, fc='#FEF08A', ec='#CA8A04', lw=1.8, zorder=2))
ax.plot([0, 0], [-4.0, 4.2], ls='--', color='#2563EB', lw=1.8, zorder=4)
ax.text(0.2, 4.0, "$d$", fontsize=12, color='#2563EB', fontweight='bold')
# Eyes
ax.plot([-1.2, 1.2], [1.0, 1.0], 'o', color='#111827', ms=8, zorder=5)
# Smile arc
th = [math.radians(a) for a in range(210, 331, 5)]
ax.plot([1.8*math.cos(a) for a in th], [0.2 + 1.8*math.sin(a) for a in th], color='#111827', lw=2.4, zorder=5)
save_fig(fig, "hinh_toan6_btcc5_mat_cuoi.png")

# 4. Mẫu thiết kế tấm thiệp đối xứng STEM (Toán 6 HĐTN Tiết 21)
fig, ax = plt.subplots(figsize=(5.8, 3.4))
ax.set_aspect('equal'); ax.axis('off'); ax.set_xlim(-3.2, 3.2); ax.set_ylim(-2.0, 2.0)
ax.add_patch(FancyBboxPatch((-2.8, -1.6), 5.6, 3.2, boxstyle="round,pad=0.1", fc='#FFF7ED', ec='#EA580C', lw=2.0))
ax.plot([0, 0], [-1.85, 1.85], ls='--', color='#2563EB', lw=1.5)
ax.text(0.12, 1.72, "Trục đối xứng $d$", fontsize=9, color='#2563EB', fontweight='bold')
# Symmetric flower / heart motifs
for s in [-1, 1]:
    ax.add_patch(Polygon([(0, 0.2), (s*1.2, 0.9), (s*1.8, 0.2), (s*1.2, -0.5)], closed=True, fc='#FDBA74', ec='#C2410C', lw=1.4))
    ax.add_patch(Circle((s*2.1, 1.0), 0.32, fc='#FDE047', ec='#CA8A04', lw=1.2))
    ax.add_patch(Circle((s*2.1, -1.0), 0.32, fc='#FDE047', ec='#CA8A04', lw=1.2))
ax.text(0, -1.15, "CHÚC MỪNG NGÀY 20/11", ha='center', va='center', fontsize=10, fontweight='bold', color='#9A3412')
save_fig(fig, "hinh_toan6_hdtn_tam_thiep.png")

# 5. Dựng Tam giác đều, Hình vuông, Lục giác đều trên GeoGebra (Toán 6 HĐTN Tiết 22)
fig, axes = plt.subplots(1, 3, figsize=(9.6, 3.0))
fig.patch.set_facecolor('white')
specs = [(3, "Tam giác đều (n = 3)", "#DBEAFE", "#1D4ED8"),
         (4, "Hình vuông (n = 4)", "#DCFCE7", "#15803D"),
         (6, "Lục giác đều (n = 6)", "#FEF3C7", "#B45309")]
for ax, (n, title, fc, ec) in zip(axes, specs):
    ax.set_aspect('equal'); ax.set_xlim(-1.5, 1.5); ax.set_ylim(-1.4, 1.5)
    ax.grid(True, linestyle=':', color='#CBD5E1', lw=0.7)
    ax.set_xticks([]); ax.set_yticks([])
    ax.set_title(title, fontsize=9.5, fontweight='bold', pad=4)
    start = math.pi/2 if n == 3 else (math.pi/4 if n == 4 else 0)
    pts = [(1.05*math.cos(start + 2*math.pi*k/n), 1.05*math.sin(start + 2*math.pi*k/n)) for k in range(n)]
    ax.add_patch(Polygon(pts, closed=True, fc=fc, ec=ec, lw=1.8, alpha=0.85))
    for k, (x, y) in enumerate(pts):
        ax.plot(x, y, 'o', color='#1E40AF', ms=4.5)
        ax.text(x*1.22, y*1.22, f"${chr(65+k)}$", ha='center', va='center', fontsize=10)
save_fig(fig, "hinh_toan6_hdtn_geogebra.png")

# 6. Hình tổng hợp Ôn tập HK1 Hình học 9 (Tam giác vuông lượng giác + Quạt tròn)
fig, axes = plt.subplots(1, 2, figsize=(8.4, 3.3))
fig.patch.set_facecolor('white')
# Left: Right triangle ABC
ax = axes[0]; ax.set_aspect('equal'); ax.axis('off'); ax.set_xlim(-0.6, 4.4); ax.set_ylim(-0.6, 3.2)
ax.set_title("Hệ thức lượng trong tam giác vuông", fontsize=9.5, fontweight='bold')
A, B, C = (0,0), (0, 2.4), (3.6, 0)
ax.add_patch(Polygon([A, B, C], closed=True, fill=False, ec='#111827', lw=1.8))
ax.plot([0, 0.28, 0.28], [0.28, 0.28, 0], color='#DC2626', lw=1.3)
ax.text(-0.25, -0.2, "$A$", fontsize=11); ax.text(-0.25, 2.5, "$B$", fontsize=11); ax.text(3.75, -0.2, "$C$", fontsize=11)
ax.text(-0.35, 1.2, "$c$", fontsize=10.5); ax.text(1.8, -0.35, "$b$", fontsize=10.5); ax.text(2.0, 1.4, "$a$", fontsize=10.5)

# Right: Sector OAB (60 deg)
ax = axes[1]; ax.set_aspect('equal'); ax.axis('off'); ax.set_xlim(-1.8, 1.8); ax.set_ylim(-1.6, 1.7)
ax.set_title("Cung tròn & Hình quạt tròn", fontsize=9.5, fontweight='bold')
ax.add_patch(Circle((0,0), 1.35, fill=False, ec='#111827', lw=1.6))
ax.add_patch(Wedge((0,0), 1.35, 20, 80, fc='#DBEAFE', ec='#2563EB', lw=1.8))
ax.plot(0, 0, 'o', color='#111827', ms=4)
ax.text(-0.2, -0.2, "$O$", fontsize=11)
ax.text(1.48*math.cos(math.radians(20)), 1.48*math.sin(math.radians(20)), "$A$", fontsize=11)
ax.text(1.48*math.cos(math.radians(80)), 1.48*math.sin(math.radians(80)), "$B$", fontsize=11)
ax.text(0.55, 0.55, "$n^\\circ$", fontsize=10, color='#1D4ED8', fontweight='bold')
save_fig(fig, "hinh_toan9_ontap_hinhhoc_tonghop.png")

print("=== 6 EXTRA GEOMETRY IMAGES GENERATED ===")
