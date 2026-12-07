import os
import math
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, Arc, Polygon, Circle, Rectangle

OUT_DIR = "TROLYTHIEN/TEMP/07.12/images"
os.makedirs(OUT_DIR, exist_ok=True)

plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['mathtext.fontset'] = 'stix'

def save_fig(fig, name, dpi=300):
    path = os.path.join(OUT_DIR, name)
    fig.savefig(path, dpi=dpi, bbox_inches='tight', facecolor='white', edgecolor='none', pad_inches=0.12)
    plt.close(fig)
    print(f"Saved: {name}")

# ==============================================================================
# 1. HÀM VẼ SƠ ĐỒ TƯ DUY (MINDMAP) VECTOR 300 DPI CHUẨN SƯ PHẠM
# ==============================================================================
def draw_mindmap(filename, center_title, branches):
    """
    branches: list of (branch_title, color_hex, [sub_item_1, sub_item_2, ...])
    """
    fig, ax = plt.subplots(figsize=(11.2, 5.6))
    ax.set_xlim(-11.2, 11.2)
    ax.set_ylim(-5.6, 5.6)
    ax.axis('off')
    fig.patch.set_facecolor('white')

    # Center box
    center_box = FancyBboxPatch((-2.6, -1.05), 5.2, 2.1, boxstyle="round,pad=0.25,rounding_size=0.4",
                                facecolor='#1E3A8A', edgecolor='#1E40AF', linewidth=2.2, zorder=5)
    ax.add_patch(center_box)
    ax.text(0, 0, center_title, color='white', fontsize=12, fontweight='bold',
            ha='center', va='center', zorder=6, linespacing=1.35)

    n = len(branches)
    # Place branches left and right cleanly
    left_idx = list(range(0, n // 2))
    right_idx = list(range(n // 2, n))

    def layout_side(indices, side):
        k = len(indices)
        if k == 0: return
        ys = [0] if k == 1 else [3.0 - i * (6.0 / (k - 1)) for i in range(k)]
        for pos_i, b_idx in enumerate(indices):
            title, col, items = branches[b_idx]
            y = ys[pos_i]
            card_w = 6.6
            x_box = -7.4 if side == 'left' else 7.4
            x_edge_center = -2.6 if side == 'left' else 2.6
            x_edge_box = x_box + card_w/2 if side == 'left' else x_box - card_w/2

            # Curved connector
            ax.annotate("", xy=(x_edge_box, y), xytext=(x_edge_center, y * 0.25),
                        arrowprops=dict(arrowstyle="-", color=col, lw=2.6,
                                        connectionstyle="arc3,rad=0.12" if side == 'right' else "arc3,rad=-0.12"),
                        zorder=2)

            # Branch card
            card_h = max(1.8, 0.65 + 0.44 * len(items))
            rect = FancyBboxPatch((x_box - card_w/2, y - card_h/2), card_w, card_h,
                                  boxstyle="round,pad=0.18,rounding_size=0.25",
                                  facecolor='#F8FAFC', edgecolor=col, linewidth=2.0, zorder=3)
            ax.add_patch(rect)

            # Header strip
            hdr_h = 0.56
            hdr = FancyBboxPatch((x_box - card_w/2, y + card_h/2 - hdr_h), card_w, hdr_h,
                                 boxstyle="round,pad=0.18,rounding_size=0.2",
                                 facecolor=col, edgecolor=col, linewidth=1.0, zorder=4)
            ax.add_patch(hdr)
            ax.text(x_box, y + card_h/2 - hdr_h/2, title, color='white', fontsize=9.8,
                    fontweight='bold', ha='center', va='center', zorder=5)

            # Sub items
            body_text = "\n".join(f"• {it}" for it in items)
            ax.text(x_box - card_w/2 + 0.22, y + card_h/2 - hdr_h - 0.18, body_text, color='#1E293B',
                    fontsize=8.2, ha='left', va='top', zorder=5, linespacing=1.4)

    layout_side(left_idx, 'left')
    layout_side(right_idx, 'right')
    save_fig(fig, filename, dpi=300)

# --- Sinh toàn bộ Mindmap cho 14 tiết Luyện tập chung / Bài tập cuối chương / Ôn tập ---
draw_mindmap("mm_tin6_ontap_hk1.png", "ÔN TẬP CUỐI HK I\nTIN HỌC 6", [
    ("Chủ đề 1: Máy tính & Cộng đồng", "#0284C7", [
        "Thông tin, dữ liệu, vật mang tin",
        "4 bước xử lí thông tin",
        "Bit, Byte (1 KB = 1024 B)"
    ]),
    ("Chủ đề 2: Mạng & Internet", "#0D9488", [
        "Thành phần & lợi ích mạng",
        "Mạng có dây & không dây",
        "Internet: toàn cầu, tương tác"
    ]),
    ("Chủ đề 3A: WWW & Tìm kiếm", "#D97706", [
        "Siêu văn bản, trình duyệt web",
        "Máy tìm kiếm (Google, Bing)",
        "Từ khoá & dấu ngoặc kép"
    ]),
    ("Chủ đề 3B: Thư điện tử", "#7C3AED", [
        "Cấu trúc: <tên>@<máy chủ>",
        "Ưu điểm & nhược điểm",
        "Phòng tránh thư rác, đăng xuất"
    ])
])

draw_mindmap("mm_toan6_ltc37.png", "LUYỆN TẬP CHUNG\nCỘNG, TRỪ SỐ NGUYÊN", [
    ("Cộng hai số nguyên", "#0284C7", [
        "Cùng dấu: cộng phần tự nhiên",
        "Khác dấu: hiệu 2 phần tự nhiên",
        "Hai số đối nhau có tổng bằng 0"
    ]),
    ("Trừ hai số nguyên", "#0D9488", [
        "a - b = a + (-b)",
        "Cộng với số đối của số trừ"
    ]),
    ("Quy tắc dấu ngoặc", "#D97706", [
        "Trước ngoặc '+': giữ nguyên dấu",
        "Trước ngoặc '-': đổi dấu mọi số hạng"
    ]),
    ("Tính chất & Tính nhanh", "#7C3AED", [
        "Giao hoán, kết hợp",
        "Nhóm số đối nhau / tròn chục"
    ])
])

draw_mindmap("mm_toan6_ltc42.png", "LUYỆN TẬP CHUNG\nNHÂN, CHIA SỐ NGUYÊN", [
    ("Phép nhân số nguyên", "#0284C7", [
        "Khác dấu: tích mang dấu âm (-)",
        "Cùng dấu: tích mang dấu dương (+)",
        "a . 0 = 0"
    ]),
    ("Tính chất phép nhân", "#0D9488", [
        "Giao hoán: a.b = b.a",
        "Kết hợp: (a.b).c = a.(b.c)",
        "Phân phối: a(b+c) = ab + ac"
    ]),
    ("Phép chia hết", "#D97706", [
        "a = b.q (b ≠ 0) => a chia hết cho b",
        "Cùng dấu -> (+); Khác dấu -> (-)"
    ]),
    ("Ước và Bội số nguyên", "#7C3AED", [
        "Gồm cả ước dương và ước âm",
        "b là ước của a => -b cũng là ước"
    ])
])

draw_mindmap("mm_toan6_btcc3.png", "CHƯƠNG III\nSỐ NGUYÊN", [
    ("Tập hợp Z & Thứ tự", "#0284C7", [
        "Z = {...; -2; -1; 0; 1; 2; ...}",
        "Số đối, biểu diễn trên trục số",
        "So sánh hai số nguyên"
    ]),
    ("Cộng, Trừ & Dấu ngoặc", "#0D9488", [
        "Cộng cùng dấu, khác dấu",
        "Trừ: a - b = a + (-b)",
        "Quy tắc bỏ dấu ngoặc"
    ]),
    ("Phép nhân số nguyên", "#D97706", [
        "Quy tắc dấu của tích",
        "Giao hoán, kết hợp, phân phối"
    ]),
    ("Chia hết, Ước & Bội", "#7C3AED", [
        "Phép chia hết trong Z",
        "Tìm ước, bội và ước chung"
    ])
])

draw_mindmap("mm_toan6_ontap_sohoc.png", "ÔN TẬP CUỐI HK I\nSỐ HỌC 6", [
    ("Chương I: Số tự nhiên", "#0284C7", [
        "Tập hợp N, ghi số La Mã",
        "Luỹ thừa: a^m . a^n, a^m : a^n",
        "Thứ tự thực hiện phép tính"
    ]),
    ("Chương II: Tính chia hết", "#0D9488", [
        "Dấu hiệu chia hết 2, 3, 5, 9",
        "Số nguyên tố, phân tích TSNT",
        "ƯCLN, BCNN & toán thực tế"
    ]),
    ("Chương III: Số nguyên", "#D97706", [
        "Cộng, trừ, nhân, chia hết trong Z",
        "Quy tắc dấu ngoặc, tính hợp lí",
        "Ước và bội của số nguyên"
    ]),
    ("4 Dạng toán trọng tâm", "#7C3AED", [
        "Tính hợp lí biểu thức",
        "Tìm số nguyên x",
        "Toán lời văn ƯCLN / BCNN"
    ])
])

draw_mindmap("mm_toan6_chuong5.png", "CHƯƠNG V\nTÍNH ĐỐI XỨNG HÌNH PHẲNG", [
    ("Hình có trục đối xứng", "#0284C7", [
        "Gấp đôi theo trục d -> chồng khít",
        "Hình vuông (4), HCN (2), Thoi (2)",
        "Tam giác đều (3), Hình tròn (vô số)"
    ]),
    ("Hình có tâm đối xứng", "#0D9488", [
        "Quay nửa vòng quanh O -> chồng khít",
        "Đoạn thẳng, HBH, HCN, Thoi, Vuông",
        "Tam giác đều KHÔNG có tâm đối xứng"
    ]),
    ("Kĩ năng thực hành", "#D97706", [
        "Gấp giấy cắt chữ, ngôi sao 4 cánh",
        "Vẽ hình đối xứng trên giấy ô vuông"
    ]),
    ("Ứng dụng thực tế", "#7C3AED", [
        "Kiến trúc (Khuê Văn Các, Eiffel)",
        "Trang trí thiệp, hoa văn, tự nhiên"
    ])
])

draw_mindmap("mm_toan6_ontap_hinhhoc.png", "ÔN TẬP CUỐI HK I\nHÌNH HỌC 6", [
    ("Đa giác đều cơ bản", "#0284C7", [
        "Tam giác đều (góc 60°)",
        "Hình vuông (4 cạnh, 4 góc vuông)",
        "Lục giác đều (6 cạnh, 6 góc 120°)"
    ]),
    ("Tứ giác & Diện tích", "#0D9488", [
        "HCN: S = a.b; Vuông: S = a²",
        "HBH: S = a.h; Thoi: S = (d1.d2)/2",
        "Hình thang: S = (a+b).h/2"
    ]),
    ("Trục đối xứng", "#D97706", [
        "HCN (2), Thoi (2), Vuông (4)",
        "Tam giác đều (3), Thang cân (1)",
        "Hình bình hành: 0 trục"
    ]),
    ("Tâm đối xứng", "#7C3AED", [
        "Giao điểm 2 đường chéo",
        "HBH, HCN, Thoi, Vuông, Tròn",
        "Tam giác đều: không có"
    ])
])

draw_mindmap("mm_toan9_chuong3.png", "CHƯƠNG III\nCĂN BẬC HAI & CĂN BẬC BA", [
    ("Căn bậc hai & ĐKXĐ", "#0284C7", [
        "√A xác định khi A ≥ 0",
        "Hằng đẳng thức √(A²) = |A|"
    ]),
    ("Khai căn nhân, chia", "#0D9488", [
        "√(A.B) = √A . √B (A, B ≥ 0)",
        "√(A/B) = √A / √B (A ≥ 0, B > 0)"
    ]),
    ("Biến đổi & Rút gọn", "#D97706", [
        "Đưa thừa số ra ngoài/vào trong căn",
        "Trục căn thức ở mẫu (liên hợp)",
        "Quy đồng & rút gọn biểu thức"
    ]),
    ("Căn bậc ba", "#7C3AED", [
        "Xác định với mọi số thực A",
        "(∛A)³ = ∛(A³) = A"
    ])
])

draw_mindmap("mm_toan9_ontap_daiso.png", "ÔN TẬP CUỐI HK I\nĐẠI SỐ 9", [
    ("Chương I: Hệ PT bậc nhất 2 ẩn", "#0284C7", [
        "Phương pháp thế & cộng đại số",
        "Giải bài toán bằng cách lập HPT",
        "Toán năng suất, chuyển động, % "
    ]),
    ("Chương II: PT & BPT bậc nhất", "#0D9488", [
        "PT tích, PT chứa ẩn ở mẫu (ĐKXĐ)",
        "Tính chất bất đẳng thức",
        "Giải BPT bậc nhất một ẩn"
    ]),
    ("Chương III: Căn thức", "#D97706", [
        "Điều kiện xác định √A (A ≥ 0)",
        "Rút gọn biểu thức chứa căn",
        "Căn bậc ba ∛A"
    ]),
    ("Lưu ý khi làm bài thi", "#7C3AED", [
        "Luôn đặt ĐKXĐ trước khi rút gọn",
        "Đổi chiều BPT khi nhân/chia số âm",
        "Kiểm tra nghiệm bằng MTCT"
    ])
])

draw_mindmap("mm_toan9_chuong5.png", "CHƯƠNG V\nĐƯỜNG TRÒN", [
    ("Cung, Dây & Quạt tròn", "#0284C7", [
        "Độ dài cung: l = (n/180)πR",
        "Diện tích quạt: Sq = (n/360)πR²",
        "Hình vành khuyên: π(R² - r²)"
    ]),
    ("Đường thẳng & Đường tròn", "#0D9488", [
        "Cắt nhau (d < R); Không giao (d > R)",
        "Tiếp xúc (d = R): OA ⊥ tiếp tuyến",
        "Hai tiếp tuyến cắt nhau: MA = MB"
    ]),
    ("Hai đường tròn (R ≥ R')", "#D97706", [
        "Cắt nhau: R - R' < OO' < R + R'",
        "Tiếp xúc ngoài/trong: OO' = R ± R'",
        "Không giao nhau: OO' > R+R' / < R-R'"
    ]),
    ("Chứng minh trọng tâm", "#7C3AED", [
        "4 điểm cùng thuộc đường tròn",
        "Chứng minh tiếp tuyến (vuông góc)",
        "Chứng minh song song, đồng quy"
    ])
])

draw_mindmap("mm_toan9_ontap_hinhhoc.png", "ÔN TẬP CUỐI HK I\nHÌNH HỌC 9", [
    ("Chương IV: Tỉ số lượng giác", "#0284C7", [
        "sin = đối/huyền; cos = kề/huyền",
        "tan = đối/kề; cot = kề/đối",
        "Hai góc phụ nhau: sin α = cos β"
    ]),
    ("Giải tam giác vuông", "#0D9488", [
        "b = a.sin B = a.cos C",
        "b = c.tan B = c.cot C",
        "Đo chiều cao, khoảng cách thực tế"
    ]),
    ("Chương V: Đường tròn", "#D97706", [
        "Độ dài cung, diện tích quạt tròn",
        "Tính chất tiếp tuyến & 2 tiếp tuyến",
        "Vị trí tương đối 2 đường tròn"
    ]),
    ("Kĩ năng làm bài thi", "#7C3AED", [
        "Vẽ hình chính xác bằng compa",
        "Làm tròn số đúng yêu cầu đề",
        "Trình bày chứng minh đủ căn cứ"
    ])
])

# ==============================================================================
# 2. HÌNH VẼ HÌNH HỌC 6 (VECTOR 300 DPI CHUẨN MỰC ĐEN NỀN TRẮNG)
# ==============================================================================
# 2.1. Trục đối xứng của các hình phẳng (Bài 21)
fig, axes = plt.subplots(1, 4, figsize=(10.5, 2.7))
fig.patch.set_facecolor('white')
titles = ["Hình vuông (4 trục)", "Hình chữ nhật (2 trục)", "Tam giác đều (3 trục)", "Hình thoi (2 trục)"]
for ax, t in zip(axes, titles):
    ax.set_aspect('equal'); ax.axis('off'); ax.set_xlim(-1.5, 1.5); ax.set_ylim(-1.5, 1.65)
    ax.set_title(t, fontsize=9.5, fontweight='bold', pad=4)

# Square
ax = axes[0]
ax.add_patch(Rectangle((-0.9, -0.9), 1.8, 1.8, fill=False, ec='#111827', lw=1.8))
for (x1,y1,x2,y2) in [(-1.3,0,1.3,0),(0,-1.3,0,1.3),(-1.2,-1.2,1.2,1.2),(-1.2,1.2,1.2,-1.2)]:
    ax.plot([x1,x2],[y1,y2], ls='--', color='#DC2626', lw=1.2)

# Rectangle
ax = axes[1]
ax.add_patch(Rectangle((-1.1, -0.7), 2.2, 1.4, fill=False, ec='#111827', lw=1.8))
ax.plot([-1.35,1.35],[0,0], ls='--', color='#DC2626', lw=1.2)
ax.plot([0,0],[-1.1,1.1], ls='--', color='#DC2626', lw=1.2)

# Equilateral triangle
ax = axes[2]
pts = [(0, 1.05), (-0.95, -0.6), (0.95, -0.6)]
ax.add_patch(Polygon(pts, closed=True, fill=False, ec='#111827', lw=1.8))
for i in range(3):
    x1, y1 = pts[i]
    mx = (pts[(i+1)%3][0] + pts[(i+2)%3][0]) / 2
    my = (pts[(i+1)%3][1] + pts[(i+2)%3][1]) / 2
    dx, dy = mx - x1, my - y1
    ax.plot([x1 - 0.2*dx, mx + 0.25*dx], [y1 - 0.2*dy, my + 0.25*dy], ls='--', color='#DC2626', lw=1.2)

# Rhombus
ax = axes[3]
rpts = [(0, 1.0), (1.15, 0), (0, -1.0), (-1.15, 0)]
ax.add_patch(Polygon(rpts, closed=True, fill=False, ec='#111827', lw=1.8))
ax.plot([-1.35, 1.35], [0, 0], ls='--', color='#DC2626', lw=1.2)
ax.plot([0, 0], [-1.3, 1.3], ls='--', color='#DC2626', lw=1.2)
save_fig(fig, "hinh_toan6_bai21_truc_doi_xung.png")

# 2.2. Tâm đối xứng (Bài 22)
fig, axes = plt.subplots(1, 3, figsize=(9.5, 2.8))
fig.patch.set_facecolor('white')
for ax, t in zip(axes, ["Đoạn thẳng AB", "Hình bình hành ABCD", "Hình tròn tâm O"]):
    ax.set_aspect('equal'); ax.axis('off'); ax.set_xlim(-1.6, 1.6); ax.set_ylim(-1.2, 1.35)
    ax.set_title(t, fontsize=10, fontweight='bold', pad=4)

# Segment
ax = axes[0]
ax.plot([-1.1, 1.1], [0, 0], color='#111827', lw=2.0)
ax.plot([-1.1, 0, 1.1], [0, 0, 0], 'o', color='#111827', ms=4.5)
ax.plot(0, 0, 'o', color='#DC2626', ms=6)
ax.text(-1.15, -0.3, "$A$", fontsize=11, ha='center')
ax.text(0, 0.22, "$O$", fontsize=11, color='#DC2626', ha='center', fontweight='bold')
ax.text(1.15, -0.3, "$B$", fontsize=11, ha='center')

# Parallelogram
ax = axes[1]
ppts = [(-1.1, -0.6), (0.7, -0.6), (1.1, 0.6), (-0.7, 0.6)]
ax.add_patch(Polygon(ppts, closed=True, fill=False, ec='#111827', lw=1.8))
ax.plot([-1.1, 1.1], [-0.6, 0.6], ls='--', color='#64748B', lw=1.2)
ax.plot([0.7, -0.7], [-0.6, 0.6], ls='--', color='#64748B', lw=1.2)
ax.plot(0, 0, 'o', color='#DC2626', ms=6)
ax.text(0.18, 0.08, "$O$", fontsize=11, color='#DC2626', fontweight='bold')
for (x,y), lbl, dx, dy in zip(ppts, ["$A$", "$B$", "$C$", "$D$"], [-0.15,0.15,0.15,-0.15], [-0.2,-0.2,0.12,0.12]):
    ax.text(x+dx, y+dy, lbl, fontsize=10.5, ha='center')

# Circle
ax = axes[2]
ax.add_patch(Circle((0, 0), 0.9, fill=False, ec='#111827', lw=1.8))
ax.plot(0, 0, 'o', color='#DC2626', ms=6)
ax.text(0.18, 0.12, "$O$", fontsize=11, color='#DC2626', fontweight='bold')
save_fig(fig, "hinh_toan6_bai22_tam_doi_xung.png")

# 2.3. Hình minh hoạ Mảnh vườn có lối đi (Đề kiểm tra cuối HK1 Hình học 6)
fig, ax = plt.subplots(figsize=(5.6, 3.4))
ax.set_aspect('equal'); ax.axis('off'); ax.set_xlim(-1.5, 22); ax.set_ylim(-2.5, 14)
ax.add_patch(Rectangle((0, 0), 20, 12, facecolor='#E2E8F0', edgecolor='#111827', lw=1.8))
ax.add_patch(Rectangle((1, 1), 18, 10, facecolor='#DCFCE7', edgecolor='#166534', lw=1.6))
ax.text(10, 6, "Phần đất trồng hoa\n(18 m × 10 m)", ha='center', va='center', fontsize=10.5, color='#14532D', fontweight='bold')
ax.text(10, -1.2, "Chiều dài 20 m", ha='center', fontsize=10)
ax.text(-0.8, 6, "12 m", va='center', ha='right', fontsize=10)
ax.annotate("Lối đi 1 m", xy=(0.5, 11.5), xytext=(3.5, 12.8),
            arrowprops=dict(arrowstyle="->", color='#DC2626', lw=1.3), fontsize=9.5, color='#DC2626')
save_fig(fig, "hinh_toan6_kt_manh_vuon.png")

# ==============================================================================
# 3. HÌNH VẼ HÌNH HỌC 9 (VECTOR 300 DPI CHUẨN MỰC ĐEN NỀN TRẮNG)
# ==============================================================================
# 3.1. Ba vị trí tương đối của hai đường tròn (Bài 17)
fig, axes = plt.subplots(1, 3, figsize=(10.5, 3.0))
fig.patch.set_facecolor('white')
titles9 = ["Cắt nhau\n($R - R' < OO' < R + R'$)", "Tiếp xúc ngoài\n($OO' = R + R'$)", "Ở ngoài nhau\n($OO' > R + R'$)"]
for ax, t in zip(axes, titles9):
    ax.set_aspect('equal'); ax.axis('off'); ax.set_xlim(-2.2, 3.2); ax.set_ylim(-1.7, 1.7)
    ax.set_title(t, fontsize=9.5, fontweight='bold', pad=4)

# Intersecting
ax = axes[0]
ax.add_patch(Circle((-0.5, 0), 1.2, fill=False, ec='#111827', lw=1.8))
ax.add_patch(Circle((1.0, 0), 0.9, fill=False, ec='#111827', lw=1.8))
ax.plot([-0.5, 1.0], [0, 0], ls='--', color='#2563EB', lw=1.2)
ax.plot([-0.5, 1.0], [0, 0], 'o', color='#111827', ms=4)
ax.text(-0.65, -0.3, "$O$", fontsize=11); ax.text(1.05, -0.3, "$O'$", fontsize=11)

# Externally tangent
ax = axes[1]
ax.add_patch(Circle((-0.7, 0), 1.1, fill=False, ec='#111827', lw=1.8))
ax.add_patch(Circle((1.2, 0), 0.8, fill=False, ec='#111827', lw=1.8))
ax.plot([-0.7, 1.2], [0, 0], ls='--', color='#2563EB', lw=1.2)
ax.plot([-0.7, 0.4, 1.2], [0, 0, 0], 'o', color='#111827', ms=4)
ax.plot(0.4, 0, 'o', color='#DC2626', ms=5.5)
ax.text(-0.8, -0.32, "$O$", fontsize=11); ax.text(0.4, 0.25, "$A$", fontsize=11, color='#DC2626', ha='center')
ax.text(1.25, -0.32, "$O'$", fontsize=11)

# Disjoint
ax = axes[2]
ax.add_patch(Circle((-0.9, 0), 0.95, fill=False, ec='#111827', lw=1.8))
ax.add_patch(Circle((1.5, 0), 0.75, fill=False, ec='#111827', lw=1.8))
ax.plot([-0.9, 1.5], [0, 0], ls='--', color='#2563EB', lw=1.2)
ax.plot([-0.9, 1.5], [0, 0], 'o', color='#111827', ms=4)
ax.text(-1.0, -0.32, "$O$", fontsize=11); ax.text(1.55, -0.32, "$O'$", fontsize=11)
save_fig(fig, "hinh_toan9_bai17_hai_duong_tron.png")

# 3.2. Hai tiếp tuyến cắt nhau MA, MB và 4 điểm M, A, O, B (Luyện tập chung C5 & Đề kiểm tra cuối HK1 Hình học 9)
fig, ax = plt.subplots(figsize=(6.2, 4.0))
ax.set_aspect('equal'); ax.axis('off'); ax.set_xlim(-2.2, 5.2); ax.set_ylim(-2.4, 2.4)
R = 1.6
O = (0.0, 0.0)
M = (3.2, 0.0) # OM = 2R
# Tangent points: cos(theta) = R/(2R) = 1/2 => theta = 60 deg
A = (R * math.cos(math.radians(60)), R * math.sin(math.radians(60)))
B = (R * math.cos(math.radians(-60)), R * math.sin(math.radians(-60)))
C = (R, 0.0)

ax.add_patch(Circle(O, R, fill=False, ec='#111827', lw=1.9))
# Circumcircle of MAOB (diameter OM, center C)
ax.add_patch(Circle(C, R, fill=False, ec='#2563EB', lw=1.1, ls=':'))
# Lines
ax.plot([M[0], A[0]], [M[1], A[1]], color='#111827', lw=1.8)
ax.plot([M[0], B[0]], [M[1], B[1]], color='#111827', lw=1.8)
ax.plot([O[0], M[0]], [O[1], M[1]], color='#111827', lw=1.4)
ax.plot([O[0], A[0]], [O[1], A[1]], color='#111827', lw=1.4)
ax.plot([O[0], B[0]], [O[1], B[1]], color='#111827', lw=1.4)
ax.plot([A[0], B[0]], [A[1], B[1]], color='#64748B', lw=1.2, ls='--')

# Right angle markers at A and B
def draw_right_angle(P, U, V, size=0.22):
    ux, uy = U[0]-P[0], U[1]-P[1]
    lu = math.hypot(ux, uy); ux, uy = ux/lu*size, uy/lu*size
    vx, vy = V[0]-P[0], V[1]-P[1]
    lv = math.hypot(vx, vy); vx, vy = vx/lv*size, vy/lv*size
    ax.plot([P[0]+ux, P[0]+ux+vx, P[0]+vx], [P[1]+uy, P[1]+uy+vy, P[1]+vy], color='#DC2626', lw=1.2)

draw_right_angle(A, O, M)
draw_right_angle(B, O, M)

for pt, lbl, dx, dy in [(O, "$O$", -0.28, -0.28), (M, "$M$", 0.22, -0.05),
                        (A, "$A$", -0.05, 0.25), (B, "$B$", -0.05, -0.35), (C, "$C$", 0.12, 0.18)]:
    ax.plot(pt[0], pt[1], 'o', color='#111827', ms=4.5)
    ax.text(pt[0]+dx, pt[1]+dy, lbl, fontsize=11.5, ha='center', va='center')

save_fig(fig, "hinh_toan9_hai_tiep_tuyen.png")

# 3.3. Tam giác vuông ABC nội tiếp đường tròn đường kính BC (Bài tập cuối chương V)
fig, ax = plt.subplots(figsize=(4.6, 3.8))
ax.set_aspect('equal'); ax.axis('off'); ax.set_xlim(-2.2, 2.2); ax.set_ylim(-2.1, 2.1)
R = 1.6
B, C = (-R, 0), (R, 0)
A = (R * math.cos(math.radians(125)), R * math.sin(math.radians(125)))
ax.add_patch(Circle((0, 0), R, fill=False, ec='#111827', lw=1.8))
ax.add_patch(Polygon([A, B, C], closed=True, fill=False, ec='#111827', lw=1.7))
ax.plot([0, A[0]], [0, A[1]], ls='--', color='#2563EB', lw=1.2)
draw_right_angle(A, B, C, size=0.22)
for pt, lbl, dx, dy in [((0,0), "$O$", 0.0, -0.28), (B, "$B$", -0.25, 0), (C, "$C$", 0.25, 0), (A, "$A$", -0.15, 0.25)]:
    ax.plot(pt[0], pt[1], 'o', color='#111827', ms=4.5)
    ax.text(pt[0]+dx, pt[1]+dy, lbl, fontsize=11.5, ha='center', va='center')
save_fig(fig, "hinh_toan9_btcc5_tam_giac_vuong.png")

# 3.4. Hình đo chiều cao toà nhà bằng giác kế (HĐTN STEM Toán 9)
fig, ax = plt.subplots(figsize=(6.4, 4.0))
ax.set_aspect('equal'); ax.axis('off'); ax.set_xlim(-0.8, 7.6); ax.set_ylim(-0.6, 4.6)
# Ground
ax.plot([-0.5, 7.3], [0, 0], color='#111827', lw=1.8)
# Building
ax.add_patch(Rectangle((5.0, 0), 1.8, 3.8, facecolor='#FEF3C7', edgecolor='#111827', lw=1.6))
ax.text(5.9, 1.9, "Toà nhà", ha='center', va='center', fontsize=10, fontweight='bold', color='#92400E')
# Right triangle ABC
H = (0.5, 0.0); K = (5.0, 0.0); C_pt = (0.5, 1.0); A_pt = (5.0, 1.0); B_pt = (5.0, 3.8)
ax.plot([H[0], C_pt[0]], [H[1], C_pt[1]], color='#111827', lw=1.8)
ax.plot([C_pt[0], A_pt[0]], [C_pt[1], A_pt[1]], ls='--', color='#2563EB', lw=1.4)
ax.plot([C_pt[0], B_pt[0]], [C_pt[1], B_pt[1]], color='#DC2626', lw=1.7)
ax.plot([A_pt[0], B_pt[0]], [A_pt[1], B_pt[1]], color='#111827', lw=1.8)
draw_right_angle(A_pt, C_pt, B_pt, size=0.25)
# Angle arc alpha
alpha_deg = math.degrees(math.atan2(B_pt[1]-C_pt[1], B_pt[0]-C_pt[0]))
ax.add_patch(Arc(C_pt, 1.3, 1.3, angle=0, theta1=0, theta2=alpha_deg, color='#DC2626', lw=1.4))
ax.text(1.38, 1.25, r"$\alpha$", fontsize=11.5, color='#DC2626')
ax.text(2.75, 0.65, "$a$", fontsize=11, ha='center')
ax.text(0.22, 0.5, "$b$", fontsize=11, ha='center')
for pt, lbl, dx, dy in [(H, "$H$", 0, -0.3), (K, "$K$", 0, -0.3), (C_pt, "$C$", -0.25, 0.15), (A_pt, "$A$", 0.25, -0.15), (B_pt, "$B$", -0.2, 0.25)]:
    ax.plot(pt[0], pt[1], 'o', color='#111827', ms=4)
    ax.text(pt[0]+dx, pt[1]+dy, lbl, fontsize=11, ha='center', va='center')
save_fig(fig, "hinh_toan9_hdtn_do_chieu_cao.png")

# ==============================================================================
# 4. HÌNH MINH HOẠ TIN HỌC 6 (CẤU TRÚC EMAIL & SO SÁNH TỪ KHOÁ)
# ==============================================================================
# 4.1. Cấu trúc địa chỉ email (Bài 8)
fig, ax = plt.subplots(figsize=(7.5, 2.3))
ax.axis('off'); ax.set_xlim(0, 10); ax.set_ylim(0, 3.2)
ax.text(5.0, 2.35, "haiha1704200@gmail.com", fontsize=17, fontweight='bold', ha='center', va='center', color='#1E3A8A')
# Arrows & boxes
ax.annotate("Tên đăng nhập", xy=(3.4, 2.05), xytext=(2.0, 0.75),
            arrowprops=dict(arrowstyle="->", color='#0284C7', lw=1.8),
            ha='center', va='center', fontsize=10.5, fontweight='bold', color='#0284C7',
            bbox=dict(boxstyle="round,pad=0.35", fc='#E0F2FE', ec='#0284C7', lw=1.4))
ax.annotate("Kí tự bắt buộc", xy=(5.05, 2.05), xytext=(5.05, 0.45),
            arrowprops=dict(arrowstyle="->", color='#DC2626', lw=1.8),
            ha='center', va='center', fontsize=10.5, fontweight='bold', color='#DC2626',
            bbox=dict(boxstyle="round,pad=0.35", fc='#FEE2E2', ec='#DC2626', lw=1.4))
ax.annotate("Địa chỉ máy chủ thư điện tử", xy=(6.6, 2.05), xytext=(7.9, 0.75),
            arrowprops=dict(arrowstyle="->", color='#0D9488', lw=1.8),
            ha='center', va='center', fontsize=10.5, fontweight='bold', color='#0D9488',
            bbox=dict(boxstyle="round,pad=0.35", fc='#CCFBF1', ec='#0D9488', lw=1.4))
save_fig(fig, "hinh_tin6_bai08_cau_truc_email.png")

# 4.2. So sánh tìm kiếm có và không có dấu ngoặc kép (Bài 7)
fig, ax = plt.subplots(figsize=(8.6, 2.6))
ax.axis('off'); ax.set_xlim(0, 10); ax.set_ylim(0, 3.2)
for x0, kw, res, col in [(0.3, "vai trò của tầng ozon", "Khoảng 52.900 kết quả (0,40 giây)", "#D97706"),
                         (5.2, '"vai trò của tầng ozon"', "Khoảng 1.510 kết quả (0,37 giây)", "#16A34A")]:
    ax.add_patch(FancyBboxPatch((x0, 0.35), 4.5, 2.5, boxstyle="round,pad=0.12", fc='#F8FAFC', ec='#94A3B8', lw=1.4))
    ax.add_patch(FancyBboxPatch((x0+0.25, 1.85), 4.0, 0.65, boxstyle="round,pad=0.1", fc='white', ec='#64748B', lw=1.2))
    ax.text(x0+2.25, 2.18, kw, ha='center', va='center', fontsize=10.5, fontweight='bold', color='#0F172A')
    ax.text(x0+2.25, 1.05, res, ha='center', va='center', fontsize=9.8, fontweight='bold', color=col,
            bbox=dict(boxstyle="round,pad=0.3", fc='white', ec=col, lw=1.5))
save_fig(fig, "hinh_tin6_bai07_tu_khoa.png")

print("=== ALL IMAGES GENERATED SUCCESSFULLY ===")
