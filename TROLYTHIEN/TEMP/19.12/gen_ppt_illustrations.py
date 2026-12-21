import os
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import Circle, FancyBboxPatch, Polygon, Arc, Wedge

out_dir = "TROLYTHIEN/TEMP/19.12/ppt_imgs"
os.makedirs(out_dir, exist_ok=True)

def new_fig(bg="#FFFFFF"):
    fig, ax = plt.subplots(figsize=(5.5, 4.5), dpi=300)
    fig.patch.set_facecolor(bg)
    ax.set_facecolor(bg)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 82)
    ax.axis("off")
    return fig, ax

# 1. Cover illustration: Safety shield + house + nature elements
fig, ax = new_fig("#F0F9FF")
# Shield
shield_pts = [(50, 74), (80, 64), (76, 32), (50, 10), (24, 32), (20, 64)]
ax.add_patch(Polygon(shield_pts, closed=True, facecolor="#DBEAFE", edgecolor="#1D4ED8", lw=3.5, zorder=2))
shield_inner = [(50, 69), (75, 60.5), (71.5, 34), (50, 15), (28.5, 34), (25, 60.5)]
ax.add_patch(Polygon(shield_inner, closed=True, facecolor="#FFFFFF", edgecolor="#60A5FA", lw=1.8, zorder=3))
# House inside shield
ax.add_patch(Polygon([(34, 42), (50, 56), (66, 42)], closed=True, facecolor="#EA580C", edgecolor="#9A3412", lw=2, zorder=4))
ax.add_patch(FancyBboxPatch((38, 28), 24, 14, boxstyle="round,pad=0.2", facecolor="#FEF3C7", edgecolor="#D97706", lw=2, zorder=4))
ax.add_patch(FancyBboxPatch((46.5, 28), 7, 9, boxstyle="round,pad=0.1", facecolor="#93C5FD", edgecolor="#1D4ED8", lw=1.5, zorder=5))
# Sun / Rainbow arc / Protection badge
ax.add_patch(Circle((65, 58), 5.5, facecolor="#FBBF24", edgecolor="#D97706", lw=1.5, zorder=4))
ax.text(50, 5, "AN TOÀN TRƯỚC THIÊN TAI", ha="center", va="center", fontsize=11, fontweight="bold", color="#1E3A8A", family="DejaVu Sans")
plt.tight_layout(pad=0.2)
plt.savefig(f"{out_dir}/slide1_cover.png", dpi=300, facecolor="#F0F9FF", bbox_inches="tight")
plt.close()

# 2. Storm signs: Dark clouds + cyclone spiral + wind lines + rain
fig, ax = new_fig("#F8FAFC")
# Dark storm clouds
for cx, cy, r in [(32, 60, 11), (46, 64, 13), (62, 60, 11), (48, 56, 12)]:
    ax.add_patch(Circle((cx, cy), r, facecolor="#475569", edgecolor="#334155", lw=1.5, zorder=2))
# Cyclone spiral
theta = np.linspace(0, 4.5 * np.pi, 300)
rad = np.linspace(1, 14, 300)
sx = 50 + rad * np.cos(theta)
sy = 33 + 0.65 * rad * np.sin(theta)
ax.plot(sx, sy, color="#0284C7", lw=3.0, zorder=3)
ax.add_patch(Circle((50, 33), 2.5, facecolor="#0369A1", zorder=4))
# Wind streaks
for y in [46, 40, 22]:
    ax.plot([15, 32], [y, y - 2], color="#64748B", lw=2.2, linestyle="-", zorder=2)
    ax.plot([68, 85], [y + 2, y], color="#64748B", lw=2.2, linestyle="-", zorder=2)
# Raindrops
for rx, ry in [(28, 42), (35, 38), (66, 42), (72, 36), (30, 26), (70, 24)]:
    ax.plot([rx, rx - 2], [ry, ry - 5], color="#3B82F6", lw=2.2, zorder=2)
ax.text(50, 10, "Mây đen dày • Gió xoáy mạnh • Mưa lớn", ha="center", va="center", fontsize=10.5, fontweight="bold", color="#1E293B", family="DejaVu Sans")
plt.tight_layout(pad=0.2)
plt.savefig(f"{out_dir}/slide2_bao_dau_hieu.png", dpi=300, facecolor="#F8FAFC", bbox_inches="tight")
plt.close()

# 3. Storm safety: Reinforced house + breaker off + emergency kit
fig, ax = new_fig("#ECFDF5")
# House
ax.add_patch(Polygon([(18, 46), (40, 65), (62, 46)], closed=True, facecolor="#F97316", edgecolor="#9A3412", lw=2.2, zorder=3))
ax.add_patch(FancyBboxPatch((23, 22), 34, 24, boxstyle="round,pad=0.2", facecolor="#FFFFFF", edgecolor="#047857", lw=2.2, zorder=3))
# Sandbags / braces on roof
for bx in [25, 33, 45, 53]:
    ax.add_patch(FancyBboxPatch((bx, 46), 5, 3, boxstyle="round,pad=0.2", facecolor="#FDE047", edgecolor="#CA8A04", lw=1.2, zorder=4))
ax.plot([23, 57], [34, 34], color="#059669", lw=2, linestyle="--", zorder=4)
# Emergency kit box on right
ax.add_patch(FancyBboxPatch((68, 24), 22, 20, boxstyle="round,pad=0.4", facecolor="#FEE2E2", edgecolor="#DC2626", lw=2.2, zorder=3))
ax.plot([79, 79], [30, 38], color="#DC2626", lw=4, zorder=4)
ax.plot([75, 83], [34, 34], color="#DC2626", lw=4, zorder=4)
ax.text(79, 18, "Túi khẩn cấp", ha="center", va="center", fontsize=9.5, fontweight="bold", color="#991B1B", family="DejaVu Sans")
ax.text(40, 14, "Chằng chống nhà • Ngắt điện", ha="center", va="center", fontsize=10, fontweight="bold", color="#065F46", family="DejaVu Sans")
plt.tight_layout(pad=0.2)
plt.savefig(f"{out_dir}/slide3_bao_bao_ve.png", dpi=300, facecolor="#ECFDF5", bbox_inches="tight")
plt.close()

# 4. Lightning signs: Dark thundercloud + lightning bolt + 30s warning
fig, ax = new_fig("#FFFBEB")
for cx, cy, r in [(30, 60, 11), (46, 63, 13), (62, 60, 11), (48, 54, 11)]:
    ax.add_patch(Circle((cx, cy), r, facecolor="#334155", edgecolor="#1E293B", lw=1.5, zorder=2))
# Lightning bolt
bolt = [(48, 52), (40, 36), (48, 36), (42, 18), (58, 39), (49, 39), (55, 52)]
ax.add_patch(Polygon(bolt, closed=True, facecolor="#FACC15", edgecolor="#CA8A04", lw=2, zorder=4))
# Warning triangle
tri = [(72, 22), (88, 22), (80, 37)]
ax.add_patch(Polygon(tri, closed=True, facecolor="#FEF08A", edgecolor="#DC2626", lw=2.2, zorder=4))
ax.text(80, 27, "!", ha="center", va="center", fontsize=14, fontweight="bold", color="#DC2626", zorder=5)
ax.text(50, 9, "Mây dông tối sầm • Chớp sáng • Sấm rền", ha="center", va="center", fontsize=10, fontweight="bold", color="#92400E", family="DejaVu Sans")
plt.tight_layout(pad=0.2)
plt.savefig(f"{out_dir}/slide4_dong_set_dau_hieu.png", dpi=300, facecolor="#FFFBEB", bbox_inches="tight")
plt.close()

# 5. Lightning safety: Safe house (checkmark) vs Tall tree (cross X)
fig, ax = new_fig("#EFF6FF")
# Left: Safe house
ax.add_patch(Polygon([(12, 42), (28, 56), (44, 42)], closed=True, facecolor="#3B82F6", edgecolor="#1D4ED8", lw=2, zorder=3))
ax.add_patch(FancyBboxPatch((16, 22), 24, 20, boxstyle="round,pad=0.2", facecolor="#FFFFFF", edgecolor="#1D4ED8", lw=2, zorder=3))
ax.text(28, 63, "NÊN: Vào nhà kín", ha="center", va="center", fontsize=10, fontweight="bold", color="#15803D", family="DejaVu Sans")
ax.add_patch(Circle((28, 32), 6, facecolor="#DCFCE7", edgecolor="#16A34A", lw=2, zorder=4))
ax.plot([25, 27.5, 31.5], [32, 29.5, 34.5], color="#16A34A", lw=2.8, zorder=5)

# Right: Tall tree with red X
ax.add_patch(FancyBboxPatch((72, 22), 4, 16, boxstyle="round,pad=0.1", facecolor="#92400E", edgecolor="#78350F", lw=1.5, zorder=3))
ax.add_patch(Circle((74, 46), 11, facecolor="#22C55E", edgecolor="#15803D", lw=2, zorder=3))
ax.plot([63, 85], [25, 53], color="#DC2626", lw=4, zorder=5)
ax.plot([63, 85], [53, 25], color="#DC2626", lw=4, zorder=5)
ax.text(74, 63, "TRÁNH: Cây cao", ha="center", va="center", fontsize=10, fontweight="bold", color="#DC2626", family="DejaVu Sans")

ax.text(50, 10, "Không trú dưới cây cao, cột điện", ha="center", va="center", fontsize=10, fontweight="bold", color="#1E3A8A", family="DejaVu Sans")
plt.tight_layout(pad=0.2)
plt.savefig(f"{out_dir}/slide5_dong_set_bao_ve.png", dpi=300, facecolor="#EFF6FF", bbox_inches="tight")
plt.close()

# 6. Message slide: Heart + Earth + Megaphone/Community
fig, ax = new_fig("#FFF7ED")
ax.add_patch(Circle((50, 44), 22, facecolor="#DBEAFE", edgecolor="#2563EB", lw=3, zorder=2))
# Continents-like green patches
ax.add_patch(Circle((42, 48), 7, facecolor="#34D399", edgecolor="none", zorder=3))
ax.add_patch(Circle((57, 41), 8, facecolor="#10B981", edgecolor="none", zorder=3))
ax.add_patch(Circle((48, 33), 5, facecolor="#34D399", edgecolor="none", zorder=3))
# Protective ring
ax.add_patch(Arc((50, 44), 52, 52, angle=0, theta1=0, theta2=360, edgecolor="#EA580C", lw=3.5, linestyle="--", zorder=4))
ax.text(50, 10, "CHUNG TAY PHÒNG, CHỐNG THIÊN TAI", ha="center", va="center", fontsize=10.5, fontweight="bold", color="#9A3412", family="DejaVu Sans")
plt.tight_layout(pad=0.2)
plt.savefig(f"{out_dir}/slide6_thong_diep.png", dpi=300, facecolor="#FFF7ED", bbox_inches="tight")
plt.close()

print("Generated 6 slide illustrations in", out_dir)
