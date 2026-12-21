import os
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch, Polygon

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

# Extra 1: 4 disasters overview (2x2 grid)
fig, ax = new_fig("#F8FAFC")
items = [
    (26, 56, "#DBEAFE", "#2563EB", "BÃO\n(Đã chọn)"),
    (74, 56, "#FEF3C7", "#D97706", "DÔNG SÉT\n(Đã chọn)"),
    (26, 24, "#E2E8F0", "#64748B", "LŨ LỤT"),
    (74, 24, "#E2E8F0", "#64748B", "SẠT LỞ ĐẤT"),
]
for cx, cy, bg, bd, label in items:
    ax.add_patch(FancyBboxPatch((cx-20, cy-11), 40, 22, boxstyle="round,pad=0.3,rounding_size=2", facecolor=bg, edgecolor=bd, lw=2.5))
    ax.text(cx, cy, label, ha="center", va="center", fontsize=12, fontweight="bold", color="#0F172A", family="DejaVu Sans")
plt.tight_layout(pad=0.2)
plt.savefig(f"{out_dir}/extra_4_thien_tai.png", dpi=300, facecolor="#F8FAFC", bbox_inches="tight")
plt.close()

# Extra 2: Emergency kit (Flashlight, Water, Food, First Aid)
fig, ax = new_fig("#ECFDF5")
ax.add_patch(FancyBboxPatch((20, 20), 60, 44, boxstyle="round,pad=0.3,rounding_size=3", facecolor="#FFFFFF", edgecolor="#059669", lw=3))
ax.text(50, 56, "TÚI KHẨN CẤP", ha="center", va="center", fontsize=14, fontweight="bold", color="#065F46", family="DejaVu Sans")
ax.text(50, 42, "• Đèn pin & pin dự phòng\n• Nước uống đóng chai\n• Lương thực khô\n• Thuốc & bông băng", ha="center", va="center", fontsize=11.5, color="#1E293B", family="DejaVu Sans", linespacing=1.5)
plt.tight_layout(pad=0.2)
plt.savefig(f"{out_dir}/extra_tui_khan_cap.png", dpi=300, facecolor="#ECFDF5", bbox_inches="tight")
plt.close()

# Extra 3: 30-second rule
fig, ax = new_fig("#FFFBEB")
ax.add_patch(Circle((50, 44), 24, facecolor="#FEF08A", edgecolor="#D97706", lw=3.5))
ax.text(50, 50, "30s", ha="center", va="center", fontsize=28, fontweight="bold", color="#B45309", family="DejaVu Sans")
ax.text(50, 32, "Chớp -> Sấm < 30 giây\nNGUY HIỂM!", ha="center", va="center", fontsize=11, fontweight="bold", color="#DC2626", family="DejaVu Sans")
plt.tight_layout(pad=0.2)
plt.savefig(f"{out_dir}/extra_30s.png", dpi=300, facecolor="#FFFBEB", bbox_inches="tight")
plt.close()

print("Generated 3 extra illustrations.")
