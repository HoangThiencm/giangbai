# -*- coding: utf-8 -*-
"""
Tao hinh minh hoa vector 300 DPI + dung dong bo PPTX (14 slide co hieu ung Fade + Notes)
va KHBD (.docx) cho Dot 2: Bai 6, Bai 7, Bai 8 — Giao duc Tri tue nhan tao 9 (1 tiet/bai).
"""
import os
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ai09_common import (
    NAVY, BLUE, BLUE_BG, ORANGE_BRIGHT, ORANGE_BG, GREEN, GREEN_BG, RED, RED_BG, PURPLE, PURPLE_BG,
    new_prs, build_cover_slide, build_image_task_slide, build_image_two_cols_slide,
    build_three_cards_slide, build_ghibai_rows_slide, build_two_cols_conclusion_slide,
    build_ghibai_two_boxes_slide, build_prompt_hint_slide, build_mcq_slide,
    build_vandung_slide, build_summary_hw_slide, finalize_and_save_pptx,
    build_khbd_docx, audit_pair
)

OUT_DIR = r"TROLYTHIEN\1_SOAN_KHBD\Ket_qua\14.12"
ASSET_DIR = r"TROLYTHIEN\TEMP\14.12\batch_3_12\assets"
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(ASSET_DIR, exist_ok=True)

plt.rcParams["font.family"] = "DejaVu Sans"


def _draw_box(ax, x, y, w, h, title, sub="", fc="#EFF6FF", ec="#0284C7", tc="#1E3A8A", tsize=11, ssize=9):
    box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.06",
                         facecolor=fc, edgecolor=ec, linewidth=2)
    ax.add_patch(box)
    if sub:
        ax.text(x + w / 2, y + h * 0.64, title, ha="center", va="center", fontsize=tsize, fontweight="bold", color=tc)
        ax.text(x + w / 2, y + h * 0.28, sub, ha="center", va="center", fontsize=ssize, color="#334155")
    else:
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center", fontsize=tsize, fontweight="bold", color=tc)


def make_diagrams_6_7_8():
    # 1. Bai 6 - 5 nganh nghe + AI tro li
    fig, ax = plt.subplots(figsize=(10, 2.8), dpi=220)
    ax.set_xlim(0, 10); ax.set_ylim(0, 2.8); ax.axis("off")
    careers = [
        ("GIÁO VIÊN", "Cá nhân hóa\nhọc tập", "#EFF6FF", "#0284C7"),
        ("BÁC SĨ", "Phân tích ảnh\nchẩn đoán", "#F0FDF4", "#15803D"),
        ("KĨ SƯ NÔNG NGHIỆP", "Drone AI &\ncảm biến", "#FFF7ED", "#EA580C"),
        ("NHÀ THIẾT KẾ", "Gợi ý ý tưởng\n& dàn trang", "#F5F3FF", "#6D28D9"),
        ("LUẬT SƯ", "Tra cứu án lệ\n& văn bản", "#FEF2F2", "#B91C1C"),
    ]
    for i, (t, s, fc, ec) in enumerate(careers):
        _draw_box(ax, 0.15 + i * 1.96, 1.15, 1.82, 1.35, t, s, fc=fc, ec=ec, tc=ec, tsize=9.5, ssize=8.5)
        ax.annotate("", xy=(0.15 + i * 1.96 + 0.91, 1.12), xytext=(5.0, 0.68),
                    arrowprops=dict(arrowstyle="->", color="#64748B", lw=1.6))
    _draw_box(ax, 3.2, 0.12, 3.6, 0.56, "AI — TRỢ LÍ THÔNG MINH HỖ TRỢ ĐA NGÀNH", fc="#1E3A8A", ec="#1E3A8A", tc="#FFFFFF", tsize=10)
    fig.savefig(os.path.join(ASSET_DIR, "ill_b6_01_5careers.png"), bbox_inches="tight", facecolor="white")
    plt.close(fig)

    # 2. Bai 6 - 4 nhom ki nang cot loi
    fig, ax = plt.subplots(figsize=(10, 2.6), dpi=220)
    ax.set_xlim(0, 10); ax.set_ylim(0, 2.6); ax.axis("off")
    skills = [
        ("1. HIỂU BIẾT &\nLÀM CHỦ AI", "Đặt prompt đúng,\nhiểu giới hạn AI", "#EFF6FF", "#0284C7"),
        ("2. TƯ DUY\nPHẢN BIỆN", "Kiểm chứng nguồn,\nkhông tin mù quáng", "#FFF7ED", "#EA580C"),
        ("3. SÁNG TẠO &\nGIẢI QUYẾT VĐ", "Tạo dấu ấn riêng,\nlinh hoạt thích ứng", "#F5F3FF", "#6D28D9"),
        ("4. ĐẠO ĐỨC SỐ\n& CẢM XÚC (EQ)", "Trung thực, bản quyền,\nlòng trắc ẩn", "#F0FDF4", "#15803D"),
    ]
    for i, (t, s, fc, ec) in enumerate(skills):
        _draw_box(ax, 0.18 + i * 2.45, 0.35, 2.28, 1.95, t, s, fc=fc, ec=ec, tc=ec, tsize=10, ssize=9)
    fig.savefig(os.path.join(ASSET_DIR, "ill_b6_02_4skills.png"), bbox_inches="tight", facecolor="white")
    plt.close(fig)

    # 3. Bai 7 - 3 tang trach nhiem
    fig, ax = plt.subplots(figsize=(10, 2.6), dpi=220)
    ax.set_xlim(0, 10); ax.set_ylim(0, 2.6); ax.axis("off")
    steps7 = [
        ("1. NGƯỜI DÙNG", "Kiểm soát & Chịu trách\nnhiệm cuối cùng", "#EFF6FF", "#0284C7"),
        ("2. KHAI BÁO MINH BẠCH", "Ghi rõ công cụ AI đã hỗ trợ\ntrong sản phẩm học tập", "#F0FDF4", "#15803D"),
        ("3. CÁ NHÂN & CỘNG ĐỒNG", "Giám sát, phản hồi lỗi,\nxây quy tắc ứng xử an toàn", "#FFF7ED", "#EA580C"),
    ]
    for i, (t, s, fc, ec) in enumerate(steps7):
        x = 0.25 + i * 3.25
        _draw_box(ax, x, 0.40, 2.90, 1.80, t, s, fc=fc, ec=ec, tc=ec, tsize=10.5, ssize=9.2)
        if i < 2:
            ax.annotate("", xy=(x + 3.20, 1.30), xytext=(x + 2.95, 1.30),
                        arrowprops=dict(arrowstyle="->", color="#1E3A8A", lw=2.5))
    fig.savefig(os.path.join(ASSET_DIR, "ill_b7_01_responsibility.png"), bbox_inches="tight", facecolor="white")
    plt.close(fig)

    # 4. Bai 7 - Quy trinh 3 buoc nhan dien & ung pho gia mao
    fig, ax = plt.subplots(figsize=(10, 2.6), dpi=220)
    ax.set_xlim(0, 10); ax.set_ylim(0, 2.6); ax.axis("off")
    steps7b = [
        ("BƯỚC 1: NHẬN DIỆN", "Ảnh méo tay, sai bóng,\nkhẩu hình lệch, văn lặp ý", "#FEF2F2", "#B91C1C"),
        ("BƯỚC 2: KIỂM CHỨNG", "Không chia sẻ ngay!\nTra báo chuẩn & tìm ảnh ngược", "#EFF6FF", "#0284C7"),
        ("BƯỚC 3: ỨNG PHÓ", "Không bấm link lạ, nhấn\nReport, báo thầy cô/bố mẹ", "#F0FDF4", "#15803D"),
    ]
    for i, (t, s, fc, ec) in enumerate(steps7b):
        x = 0.25 + i * 3.25
        _draw_box(ax, x, 0.40, 2.90, 1.80, t, s, fc=fc, ec=ec, tc=ec, tsize=10.5, ssize=9.2)
        if i < 2:
            ax.annotate("", xy=(x + 3.20, 1.30), xytext=(x + 2.95, 1.30),
                        arrowprops=dict(arrowstyle="->", color="#1E3A8A", lw=2.5))
    fig.savefig(os.path.join(ASSET_DIR, "ill_b7_02_fake_check.png"), bbox_inches="tight", facecolor="white")
    plt.close(fig)

    # 5. Bai 8 - 3 nguyen tac thu thap du lieu cong bang
    fig, ax = plt.subplots(figsize=(10, 2.6), dpi=220)
    ax.set_xlim(0, 10); ax.set_ylim(0, 2.6); ax.axis("off")
    p8 = [
        ("1. ĐẠI DIỆN ĐA DẠNG", "Bao quát đủ mọi nhóm:\ngiới tính, tuổi, vùng miền...", "#EFF6FF", "#0284C7"),
        ("2. CÂN ĐỐI TỈ LỆ", "Bám sát cơ cấu thực tế,\nkhông để đa số lấn thiểu số", "#FFF7ED", "#EA580C"),
        ("3. KIỂM THỬ ĐỘC LẬP", "Đo sai số riêng từng nhóm\nđể kịp thời bổ sung dữ liệu", "#F0FDF4", "#15803D"),
    ]
    for i, (t, s, fc, ec) in enumerate(p8):
        x = 0.25 + i * 3.25
        _draw_box(ax, x, 0.40, 2.90, 1.80, t, s, fc=fc, ec=ec, tc=ec, tsize=10.5, ssize=9.2)
        if i < 2:
            ax.annotate("", xy=(x + 3.20, 1.30), xytext=(x + 2.95, 1.30),
                        arrowprops=dict(arrowstyle="->", color="#1E3A8A", lw=2.5))
    fig.savefig(os.path.join(ASSET_DIR, "ill_b8_01_3principles.png"), bbox_inches="tight", facecolor="white")
    plt.close(fig)

    # 6. Bai 8 - Bieu do cot doi chieu 1000 anh diem danh (SGK trang 28)
    fig, ax = plt.subplots(figsize=(10, 2.8), dpi=220)
    cats = ["Học sinh Nữ", "Học sinh Đeo kính", "Ảnh chụp Ngoài trời"]
    raw_vals = [20, 5, 10]
    real_vals = [50, 30, 70]
    x = np.arange(len(cats))
    w = 0.32
    b1 = ax.bar(x - w / 2, raw_vals, w, label="Bộ dữ liệu thô (Thiên lệch)", color="#EA580C")
    b2 = ax.bar(x + w / 2, real_vals, w, label="Tỉ lệ mục tiêu (Công bằng)", color="#0284C7")
    ax.set_ylabel("Tỉ lệ (%)", fontsize=10, fontweight="bold", color="#1E3A8A")
    ax.set_title("ĐỐI CHIẾU BỘ DỮ LIỆU 1.000 ẢNH ĐIỂM DANH KHUÔN MẶT (SGK TRANG 28)",
                 fontsize=11, fontweight="bold", color="#1E3A8A", pad=8)
    ax.set_xticks(x); ax.set_xticklabels(cats, fontsize=10.5, fontweight="bold", color="#0F172A")
    ax.set_ylim(0, 90); ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.spines["top"].set_visible(False); ax.spines["right"].set_visible(False)
    ax.legend(loc="upper left", frameon=True, fontsize=9.5)
    for bars in (b1, b2):
        for bar in bars:
            h = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2, h + 2, f"{h}%", ha="center", va="bottom",
                    fontsize=10, fontweight="bold", color="#0F172A")
    fig.savefig(os.path.join(ASSET_DIR, "ill_b8_02_dataset_1000.png"), bbox_inches="tight", facecolor="white")
    plt.close(fig)


# =============================================================================
# BÀI 6: NGHỀ NGHIỆP TƯƠNG LAI (SGK trang 20 - 22)
# =============================================================================
def build_bai_06():
    pptx_name = "AI09.06_Bai6_Nghe_nghiep_tuong_lai_1Tiet.pptx"
    docx_name = "AI09.06_Bai6_Nghe_nghiep_tuong_lai_KHBD_1Tiet.docx"
    pptx_path, docx_path = os.path.join(OUT_DIR, pptx_name), os.path.join(OUT_DIR, docx_name)
    img1 = os.path.join(ASSET_DIR, "ill_b6_01_5careers.png")
    img2 = os.path.join(ASSET_DIR, "ill_b6_02_4skills.png")

    prs = new_prs()
    src = "SGK Giáo dục Trí tuệ nhân tạo 9, trang 20 – 22"

    build_cover_slide(
        prs,
        title="BÀI 6. NGHỀ NGHIỆP TƯƠNG LAI",
        subtitle="Chuyển dịch 5 ngành nghề • 4 Nhóm kĩ năng cốt lõi • Giá trị nhân văn",
        objectives=[
            "Nêu được ví dụ về sự thay đổi khi có AI hỗ trợ ở 5 ngành nghề cụ thể.",
            "Trình bày được 4 nhóm kĩ năng cốt lõi để hợp tác hiệu quả với AI.",
            "Định hướng được kĩ năng cần rèn luyện ngay từ bây giờ cho nghề nghiệp mơ ước.",
        ],
        source_text=src,
        notes_text="SLIDE 1 — MỞ ĐẦU (1p): Giới thiệu Bài 6 và 3 mục tiêu cốt lõi. Tổng 42p dạy + 3p dự phòng.",
        accent=BLUE,
    )

    build_prompt_hint_slide(
        prs,
        badge="HOẠT ĐỘNG 1 • KHỞI ĐỘNG (3 PHÚT)",
        title="Nghề nghiệp mơ ước của em sẽ đổi thay ra sao vì AI?",
        slide_num=2,
        prompt_label="CÂU HỎI KHỞI ĐỘNG (1 PHÚT):",
        prompt_text="Trong tương lai em thích làm nghề gì (Bác sĩ, Giáo viên, Kĩ sư, Thiết kế, Luật sư...)? Theo em, AI sẽ thay thế hoàn toàn nghề đó hay trở thành trợ lí giúp nghề đó hiệu quả hơn?",
        hint_title="ĐỊNH HƯỚNG BÀI HỌC:",
        hint_items=[
            "AI tự động hóa các khâu lặp lại, xử lí dữ liệu lớn — giúp con người làm việc năng suất hơn.",
            "Giá trị nhân văn, cảm xúc và đạo đức nghề nghiệp vẫn là thế mạnh riêng của con người!",
        ],
        badge_bg=BLUE, source_text="Mở đầu Bài 6, SGK trang 20",
        notes_text="SLIDE 2 — KHỞI ĐỘNG (3p): Gọi 2 HS chia sẻ nghề mơ ước → Click 1 hiện định hướng → Vào Hoạt động 2.",
    )

    build_image_task_slide(
        prs,
        badge="HOẠT ĐỘNG 2 • KHÁM PHÁ 1 (11 PHÚT)",
        title="Sự thay đổi của 5 ngành nghề khi có AI hỗ trợ",
        slide_num=3,
        img_path=img1,
        img_caption="5 ngành nghề tiêu biểu: Giáo viên • Bác sĩ • Kĩ sư nông nghiệp • Nhà thiết kế • Luật sư",
        task_title="THẢO LUẬN CẶP ĐÔI (4 PHÚT — PHIẾU HỌC TẬP SỐ 1, SGK TRANG 21):",
        task_lines=[
            "1. Đọc mục Khám phá (trang 21 SGK) và điền ngắn gọn: AI hỗ trợ phần việc gì và Con người cần làm chủ kĩ năng gì ở từng ngành nghề?",
            "2. Rút ra điểm chung: Phần việc nào AI làm tốt hơn và giá trị cốt lõi nào chỉ con người mới có?",
        ],
        badge_bg=NAVY, task_bg=BLUE_BG, task_acc=BLUE,
        source_text="Mục Khám phá, SGK trang 21",
        notes_text="SLIDE 3 — KHÁM PHÁ 1 (5p: 1p giao + 4p cặp đôi làm Phiếu học tập số 1). Click 1, 2 hiện chú thích & nhiệm vụ.",
    )

    build_two_cols_conclusion_slide(
        prs,
        badge="HOẠT ĐỘNG 2 • BÁO CÁO & ĐỐI CHIẾU (3 PHÚT)",
        title="Phân công hợp tác giữa AI và Con người trong 5 ngành nghề",
        slide_num=4,
        left_title="PHẦN VIỆC AI HỖ TRỢ TỐT",
        left_items=[
            "Giáo viên: Chấm bài trắc nghiệm, gợi ý học liệu cá nhân hóa.",
            "Bác sĩ: Quét phim X-quang/CT, tổng hợp hồ sơ bệnh án.",
            "Kĩ sư nông nghiệp & Luật sư: Phân tích cảm biến, tra cứu văn bản.",
            "Nhà thiết kế: Phác thảo nhanh nhiều phương án bố cục.",
        ],
        right_title="KĨ NĂNG CON NGƯỜI CẦN LÀM CHỦ",
        right_items=[
            "Giáo viên: Truyền cảm hứng, thấu hiểu tâm lí học sinh.",
            "Bác sĩ: Tư duy lâm sàng, y đức và giao tiếp trấn an bệnh nhân.",
            "Kĩ sư & Luật sư: Quyết định thực địa, tranh tụng và đạo đức nghề.",
            "Nhà thiết kế: Gu thẩm mỹ, bản sắc văn hóa và thông điệp gốc.",
        ],
        concl_lead="ĐIỂM CHUNG CỐT LÕI: ",
        concl_body="AI giảm tải hành chính và xử lí dữ liệu; con người làm chủ cảm xúc, đạo đức nghề nghiệp và quyền quyết định cuối cùng.",
        source_text="SGK trang 21",
        notes_text="SLIDE 4 — BÁO CÁO (3p): Gọi 2 cặp trình bày → Click 1, 2, 3 đối chiếu và chốt.",
    )

    build_ghibai_rows_slide(
        prs,
        badge="✎ GHI BÀI • PHẦN 1 (3 PHÚT)",
        title="1. Xu hướng chuyển dịch nghề nghiệp cùng AI",
        slide_num=5,
        rows=[
            ("• Vai trò của AI: ", "Đóng vai trò trợ lí thông minh giúp giảm tải việc hành chính, xử lí dữ liệu lớn và tự động hóa quy trình lặp lại.", BLUE_BG, BLUE),
            ("• Vai trò của con người: ", "Tập trung làm chủ kĩ năng cấp cao: tư duy lâm sàng, thẩm mỹ sáng tạo, lòng trắc ẩn và đạo đức nghề nghiệp.", GREEN_BG, GREEN),
            ("• Nguyên tắc hợp tác: ", "Con người luôn là chủ thể kiểm soát và đưa ra quyết định cuối cùng trong mọi ngành nghề.", ORANGE_BG, ORANGE_BRIGHT),
        ],
        source_text="SGK trang 21",
        notes_text="SLIDE 5 — ✎ GHI BÀI PHẦN 1 (3p): Click 1, 2, 3 hiện từng ý để HS ghi vở.",
    )

    build_image_task_slide(
        prs,
        badge="HOẠT ĐỘNG 3 • KHÁM PHÁ 2 (10 PHÚT)",
        title="Bốn nhóm kĩ năng cốt lõi để hợp tác hiệu quả với AI",
        slide_num=6,
        img_path=img2,
        img_caption="4 trụ cột kĩ năng nền tảng cho công dân tương lai trong kỉ nguyên AI",
        task_title="THẢO LUẬN NHÓM 4 HS (3 PHÚT — ĐỌC MỤC GHI NHỚ, SGK TRANG 22):",
        task_lines=[
            "1. Nêu tên và ý nghĩa cốt lõi của 4 nhóm kĩ năng hợp tác hiệu quả với AI.",
            "2. Chọn 1 nhóm kĩ năng và lấy 1 ví dụ thực tế áp dụng ngay trong việc học tập hằng ngày của em.",
        ],
        badge_bg=NAVY, task_bg=PURPLE_BG, task_acc=PURPLE,
        source_text="Mục Ghi nhớ, SGK trang 22",
        notes_text="SLIDE 6 — KHÁM PHÁ 2 (4p: 1p giao + 3p nhóm). Click 1, 2 hiện chú thích & nhiệm vụ.",
    )

    build_two_cols_conclusion_slide(
        prs,
        badge="HOẠT ĐỘNG 3 • BÁO CÁO & MỞ RỘNG (3 PHÚT)",
        title="Ứng dụng 4 nhóm kĩ năng trong học tập hằng ngày",
        slide_num=7,
        left_title="VÍ DỤ ÁP DỤNG ĐÚNG TRONG HỌC TẬP",
        left_items=[
            "Làm chủ AI: Đặt câu lệnh rõ ràng nhờ AI giải thích bài khó.",
            "Tư duy phản biện: Kiểm chứng lại số liệu AI cung cấp bằng SGK.",
            "Sáng tạo: Tự viết mở bài, chọn ví dụ riêng khi làm bài thuyết trình.",
            "Đạo đức số: Ghi chú rõ công cụ AI hỗ trợ, không gian lận.",
        ],
        right_title="TÌNH HUỐNG PHẢN BIỆN",
        right_items=[
            "Học sinh chép toàn bộ bài văn AI viết để nộp lấy điểm.",
            "Vi phạm: Đạo đức số (thiếu trung thực) và Tư duy sáng tạo.",
            "Hậu quả: Mai một tư duy độc lập, không tiến bộ được kĩ năng viết.",
        ],
        concl_lead="BÀI HỌC RÚT RA: ",
        concl_body="Làm chủ AI để mở rộng trí tuệ bản thân, tuyệt đối không để AI biến mình thành người sao chép thụ động.",
        source_text="SGK trang 22",
        notes_text="SLIDE 7 — BÁO CÁO (3p): Gọi 2 nhóm trình bày ví dụ → thảo luận tình huống chép bài văn AI → Click 1, 2, 3.",
    )

    build_ghibai_two_boxes_slide(
        prs,
        badge="✎ GHI BÀI • PHẦN 2 (3 PHÚT)",
        title="2. Bốn nhóm kĩ năng cốt lõi để hợp tác với AI",
        slide_num=8,
        box1_title="NHÓM KĨ NĂNG CÔNG NGHỆ & TƯ DUY",
        box1_items=[
            ("1. Hiểu biết và làm chủ AI: ", "Biết đặt câu lệnh chính xác, nắm rõ thế mạnh và hạn chế của AI."),
            ("2. Tư duy phản biện: ", "Đánh giá, kiểm chứng thông tin từ AI, không tin tưởng mù quáng."),
        ],
        box2_title="NHÓM KĨ NĂNG SÁNG TẠO & NHÂN VĂN",
        box2_items=[
            ("3. Sáng tạo & Giải quyết vấn đề: ", "Dùng AI gợi ý để tạo sản phẩm mang dấu ấn cá nhân."),
            ("4. Đạo đức số & Trí tuệ cảm xúc: ", "Trung thực, tôn trọng bản quyền, phát huy lòng trắc ẩn."),
        ],
        source_text="Mục Ghi nhớ, SGK trang 22",
        notes_text="SLIDE 8 — ✎ GHI BÀI PHẦN 2 (3p): Click 1, 2 hiện 4 nhóm kĩ năng cho HS ghi vở.",
    )

    build_prompt_hint_slide(
        prs,
        badge="HOẠT ĐỘNG 4 • LUYỆN TẬP (10 PHÚT)",
        title="Giá trị của Trí tuệ cảm xúc và Thấu cảm thời đại AI",
        slide_num=9,
        prompt_label="NHIỆM VỤ CÁ NHÂN (3 PHÚT — LUYỆN TẬP TRANG 22 SGK):",
        prompt_text="Nhận định: “Trí tuệ cảm xúc và khả năng thấu cảm giữa con người với con người là năng lực cốt lõi giúp người lao động không bị AI thay thế.”\nHãy viết 3 – 4 câu giải thích quan điểm của em và nêu 1 kĩ năng cần rèn cho nghề em thích.",
        hint_title="GỢI Ý LẬP LUẬN:",
        hint_items=[
            "Phân biệt giữa “cảm xúc mô phỏng bằng thuật toán” của AI và “sự thấu cảm chân thành từ trải nghiệm sống” của con người.",
            "Liên hệ các nghề cần kết nối sâu sắc như Bác sĩ tâm lí, Giáo viên, Huấn luyện viên...",
        ],
        badge_bg=ORANGE_BRIGHT, source_text="Phần Luyện tập, SGK trang 22",
        notes_text="SLIDE 9 — LUYỆN TẬP (4p: 1p giao + 3p cá nhân). Click 1 hiện gợi ý lập luận.",
    )

    build_three_cards_slide(
        prs,
        badge="HOẠT ĐỘNG 4 • CHỐT LUYỆN TẬP (3 PHÚT)",
        title="Vì sao sự thấu cảm là “lá chắn” của người lao động?",
        slide_num=10,
        cards=[
            ("KHẲNG ĐỊNH", "Nhận định hoàn toàn đúng: cảm xúc và thấu cảm là lợi thế cạnh tranh lớn nhất của con người.", BLUE_BG, BLUE),
            ("GIỚI HẠN CỦA AI", "AI chỉ mô phỏng lời an ủi theo dữ liệu xác suất, không có trái tim hay trải nghiệm đau buồn thật.", ORANGE_BG, ORANGE_BRIGHT),
            ("GIÁ TRỊ CON NGƯỜI", "Lòng trắc ẩn, sự lắng nghe và kết nối chân thành tạo nên niềm tin mà máy móc không thay được.", GREEN_BG, GREEN),
        ],
        source_text="SGK trang 22",
        notes_text="SLIDE 10 — CHỐT LUYỆN TẬP (3p): Gọi 2 HS chia sẻ nghề mơ ước & lập luận → Click 1, 2, 3 chốt.",
    )

    build_mcq_slide(
        prs,
        badge="HOẠT ĐỘNG 4 • KIỂM TRA NHANH (CÂU 1/2)",
        title="Câu 1: Vai trò của AI trong các ngành nghề tương lai",
        slide_num=11,
        question="Nhận định nào sau đây phản ánh ĐÚNG NHẤT vai trò của AI đối với các ngành nghề như Bác sĩ, Giáo viên?",
        options=[
            ("A.", "AI sẽ xóa sổ hoàn toàn nghề Bác sĩ và Giáo viên trong vài năm tới."),
            ("B.", "AI là trợ lí xử lí dữ liệu, giúp con người tập trung vào chuyên môn sâu và thấu cảm."),
            ("C.", "AI không có bất kì ảnh hưởng nào đến các ngành nghề truyền thống."),
            ("D.", "Người lao động không cần học thêm kĩ năng mới khi có AI hỗ trợ."),
        ],
        ans_letter="B",
        ans_explain="AI gánh bớt khâu lặp lại/dữ liệu để con người phát huy y đức, truyền cảm hứng và quyết định chuyên môn.",
        source_text="Câu hỏi củng cố Bài 6",
        notes_text="SLIDE 11 — CÂU 1 (1,5p): HS chọn nhanh → Click 1 hiện Đáp án B.",
    )

    build_mcq_slide(
        prs,
        badge="HOẠT ĐỘNG 4 • KIỂM TRA NHANH (CÂU 2/2)",
        title="Câu 2: Ứng dụng nhóm kĩ năng Đạo đức số",
        slide_num=12,
        question="Hành vi nào sau đây thể hiện tốt nhóm kĩ năng “Đạo đức số và trí tuệ cảm xúc” khi dùng AI?",
        options=[
            ("A.", "Chép toàn bộ bài làm của AI rồi ghi tên mình là tác giả duy nhất."),
            ("B.", "Dán toàn bộ thông tin riêng tư của bạn bè lên công cụ AI lạ."),
            ("C.", "Dùng AI gợi ý ý tưởng, tự viết bài bằng suy nghĩ riêng và khai báo minh bạch."),
            ("D.", "Chia sẻ tin giả do AI tạo ra để trêu chọc người khác trên mạng."),
        ],
        ans_letter="C",
        ans_explain="Trung thực, tôn trọng bản quyền và làm chủ tư duy cá nhân là cốt lõi của Đạo đức số.",
        source_text="Câu hỏi củng cố Bài 6",
        notes_text="SLIDE 12 — CÂU 2 (1,5p): HS chọn nhanh → Click 1 hiện Đáp án C.",
    )

    build_vandung_slide(
        prs,
        badge="HOẠT ĐỘNG 5 • VẬN DỤNG (7 PHÚT)",
        title="Xây dựng “Bảng cam kết sử dụng AI văn minh trong học tập”",
        slide_num=13,
        task_label="NHIỆM VỤ CÁ NHÂN (Phác thảo 2 phút tại lớp, hoàn thiện dán góc học tập ở nhà):",
        task_text="Lập Bảng cam kết cá nhân gồm: (1) Công cụ AI em dùng; (2) 1 việc NÊN làm; (3) 1 việc KHÔNG nên làm; (4) 1 kĩ năng tập trung rèn tuần này.",
        left_title="GỢI Ý NỘI DUNG CAM KẾT",
        left_items=[
            "NÊN làm: Dùng AI gợi ý dàn ý, luyện ngoại ngữ và kiểm chứng bằng SGK.",
            "KHÔNG nên làm: Chép nguyên văn bài giải, dán dữ liệu cá nhân lên AI.",
            "Kĩ năng tuần này: Rèn Tư duy phản biện ở môn Văn / Lịch sử.",
        ],
        right_title="TIÊU CHÍ BẢNG CAM KẾT TỐT",
        right_items=[
            "Ngắn gọn, cụ thể, thực hiện được ngay trong tuần.",
            "Thể hiện rõ tinh thần trung thực và tự chủ.",
            "Gắn liền với mục tiêu nghề nghiệp hoặc môn học em cần cải thiện.",
        ],
        source_text="Hoạt động Vận dụng, KHBD Bài 6",
        notes_text="SLIDE 13 — VẬN DỤNG (5p: 1p giao + 2p phác thảo + 2p gọi 2 HS đọc cam kết). Click 1, 2 hiện gợi ý & tiêu chí.",
    )

    build_summary_hw_slide(
        prs,
        message_text="“AI không thay thế con người,\nnhưng những người biết hợp tác hiệu quả với AI sẽ dẫn đầu trong tương lai!”",
        hw_items=[
            ("1. Hoàn thiện Bảng cam kết: ", "Trang trí gọn đẹp “Bảng cam kết sử dụng AI văn minh” và dán tại góc học tập."),
            ("2. Ôn tập kiến thức: ", "Ghi nhớ 4 nhóm kĩ năng cốt lõi để hợp tác hiệu quả với AI."),
            ("3. Chuẩn bị bài mới: ", "Đọc trước Bài 7: Trách nhiệm khi sử dụng AI (SGK trang 24 – 25)."),
        ],
        source_text=src,
        notes_text="SLIDE 14 — TỔNG KẾT & DẶN DÒ (2p + 3p dự phòng toàn tiết). Click 1 hiện BTVN.",
    )

    finalize_and_save_pptx(prs, pptx_path)

    build_khbd_docx({
        "lesson_title": "Bài 6. Nghề nghiệp tương lai",
        "pptx_filename": pptx_name,
        "sgk_pages": "trang 20 – 22",
        "knowledge": [
            "Sự thay đổi của 5 ngành nghề (Giáo viên, Bác sĩ, Kĩ sư nông nghiệp, Nhà thiết kế, Luật sư) khi có AI hỗ trợ.",
            "4 nhóm kĩ năng cốt lõi để hợp tác hiệu quả với AI (Làm chủ AI, Tư duy phản biện, Sáng tạo & GQVĐ, Đạo đức số & Trí tuệ cảm xúc).",
        ],
        "competencies": [
            "Nêu ví dụ sự thay đổi ngành nghề và kĩ năng con người cần làm chủ khi làm việc cùng AI.",
            "Xây dựng được Bảng cam kết rèn luyện kĩ năng hợp tác văn minh với AI.",
        ],
        "qualities": [
            ("Chăm chỉ, Chủ động & Nhân văn: ", "Tích cực chuẩn bị hành trang nghề nghiệp, tôn trọng đạo đức và giá trị con người khi dùng AI."),
        ],
        "activities": [
            {
                "heading": "1. Hoạt động 1: Khởi động (4 phút — Slide 1, 2)",
                "goal": "Kết nối ước mơ nghề nghiệp của HS với xu hướng AI hỗ trợ công việc.",
                "content": "Chia sẻ nghề nghiệp mơ ước và dự đoán vai trò của AI (Slide 2).",
                "product": "Chia sẻ miệng của HS.",
                "left_steps": [
                    ("Bước 1. Chuyển giao nhiệm vụ (1 phút — Slide 1, 2): ", "GV nêu mục tiêu (Slide 1) và hỏi nhanh (Slide 2): Nghề em thích sẽ bị AI thay thế hay được AI hỗ trợ?"),
                    ("Bước 2. Thực hiện nhiệm vụ (1 phút): ", "HS suy nghĩ cá nhân."),
                    ("Bước 3. Báo cáo (1 phút): ", "Gọi 2 HS chia sẻ nghề mơ ước."),
                    ("Bước 4. Kết luận, dẫn bài (1 phút): ", "GV chốt AI là trợ lí đắc lực và dẫn vào khảo sát 5 ngành nghề cụ thể."),
                ],
                "right_items": [("Định hướng (Slide 2):", "", True), ("- ", "AI hỗ trợ tự động hóa, con người giữ giá trị nhân văn và quyết định chuyên môn.")],
            },
            {
                "heading": "2. Hoạt động 2: Khám phá 1 — Sự thay đổi của 5 ngành nghề (11 phút — Slide 3 đến Slide 5)",
                "goal": "Chỉ ra phần việc AI hỗ trợ và kĩ năng con người cần làm chủ ở 5 ngành nghề.",
                "content": "Thảo luận cặp đôi hoàn thành Phiếu học tập số 1 (SGK trang 21 / Slide 3), đối chiếu (Slide 4) và ghi bài (Slide 5).",
                "product": "Phiếu học tập số 1 và phần ghi vở Mục 1.",
                "left_steps": [
                    ("Bước 1. Chuyển giao nhiệm vụ (1 phút — Slide 3): ", "GV phát Phiếu học tập số 1, yêu cầu cặp đôi đọc trang 21 SGK trong 4 phút để phân tích 5 ngành nghề."),
                    ("Bước 2. Thực hiện nhiệm vụ (4 phút): ", "HS thảo luận cặp đôi, phân biệt phần việc AI làm và phần giá trị độc bản của con người."),
                    ("Bước 3. Báo cáo, thảo luận (3 phút — Slide 4): ", "Gọi 2 cặp trình bày → GV bấm đối chiếu trên Slide 4 và chốt điểm chung."),
                    ("Bước 4. Ghi bài (3 phút — Slide 5): ", "GV bấm hiện ✎ GHI BÀI Phần 1 trên Slide 5 cho HS ghi vở."),
                ],
                "right_items": [
                    ("✎ GHI BÀI — 1. Chuyển dịch nghề nghiệp (Slide 5):", "", True),
                    ("- ", "AI giảm tải hành chính, xử lí dữ liệu lớn, tự động hóa quy trình."),
                    ("- ", "Con người làm chủ tư duy lâm sàng, thẩm mỹ, lòng trắc ẩn, đạo đức và quyền quyết định cuối."),
                ],
            },
            {
                "heading": "3. Hoạt động 3: Khám phá 2 — 4 nhóm kĩ năng cốt lõi (10 phút — Slide 6 đến Slide 8)",
                "goal": "Nêu và lấy ví dụ thực tế cho 4 nhóm kĩ năng cốt lõi hợp tác cùng AI.",
                "content": "Thảo luận nhóm 4 HS mục Ghi nhớ trang 22 (Slide 6), phản biện (Slide 7) và ghi bài (Slide 8).",
                "product": "Ví dụ thực tế của nhóm và phần ghi vở Mục 2.",
                "left_steps": [
                    ("Bước 1. Chuyển giao nhiệm vụ (1 phút — Slide 6): ", "Nhóm 4 HS đọc mục Ghi nhớ trang 22 SGK trong 3 phút, nêu 4 nhóm kĩ năng và 1 ví dụ áp dụng trong học tập."),
                    ("Bước 2. Thực hiện nhiệm vụ (3 phút): ", "Các nhóm thảo luận; GV gợi ý ví dụ kiểm chứng đáp án từ ChatGPT/Gemini."),
                    ("Bước 3. Báo cáo, thảo luận (3 phút — Slide 7): ", "Đại diện 2 nhóm báo cáo; GV đặt tình huống chép bài văn AI để phản biện trên Slide 7."),
                    ("Bước 4. Ghi bài (3 phút — Slide 8): ", "GV bấm hiện ✎ GHI BÀI Phần 2 trên Slide 8 cho HS ghi vở."),
                ],
                "right_items": [
                    ("✎ GHI BÀI — 2. Bốn nhóm kĩ năng cốt lõi (Slide 8):", "", True),
                    ("- ", "1. Hiểu biết và làm chủ AI."),
                    ("- ", "2. Tư duy phản biện."),
                    ("- ", "3. Tư duy sáng tạo & Giải quyết vấn đề."),
                    ("- ", "4. Đạo đức số & Trí tuệ cảm xúc."),
                ],
            },
            {
                "heading": "4. Hoạt động 4: Luyện tập — Trí tuệ cảm xúc & Kiểm tra nhanh (10 phút — Slide 9 đến Slide 12)",
                "goal": "Giải thích tầm quan trọng của sự thấu cảm và củng cố kiến thức qua 2 câu trắc nghiệm.",
                "content": "Làm cá nhân bài Luyện tập trang 22 (Slide 9 – 10) và 2 câu trắc nghiệm (Slide 11 – 12).",
                "product": "Đoạn giải thích 3 – 4 câu và đáp án 2 câu trắc nghiệm.",
                "left_steps": [
                    ("Bước 1. Giao nhiệm vụ (1 phút — Slide 9): ", "HS viết 3 – 4 câu giải thích vai trò của trí tuệ cảm xúc và thấu cảm, kèm 1 kĩ năng cần rèn cho nghề yêu thích."),
                    ("Bước 2. Thực hiện nhiệm vụ (3 phút): ", "HS làm việc cá nhân vào vở."),
                    ("Bước 3. Báo cáo & Chốt (3 phút — Slide 10): ", "Gọi 2 HS chia sẻ → GV bấm hiện 3 thẻ chốt trên Slide 10."),
                    ("Bước 4. Kiểm tra nhanh (3 phút — Slide 11, 12): ", "HS giơ tay chọn đáp án Câu 1, Câu 2 → GV bấm hiện đáp án đúng."),
                ],
                "right_items": [
                    ("Chốt Luyện tập (Slide 10 – 12):", "", True),
                    ("- ", "AI chỉ mô phỏng cảm xúc; lòng trắc ẩn và kết nối chân thành là “lá chắn” của con người."),
                    ("- ", "Trắc nghiệm: Câu 1: B   |   Câu 2: C"),
                ],
            },
            {
                "heading": "5. Hoạt động 5: Vận dụng — Bảng cam kết & Dặn dò (7 phút — Slide 13, 14)",
                "goal": "Lập được “Bảng cam kết sử dụng AI văn minh trong học tập” cho bản thân.",
                "content": "Phác thảo nhanh tại lớp (Slide 13) và hoàn thiện dán góc học tập ở nhà (Slide 14).",
                "product": "Bảng cam kết cá nhân.",
                "left_steps": [
                    ("Bước 1. Giao nhiệm vụ (1 phút — Slide 13): ", "HS phác thảo Bảng cam kết 4 mục (Công cụ – 1 việc nên – 1 việc không nên – 1 kĩ năng rèn tuần này)."),
                    ("Bước 2. Thực hiện nhiệm vụ (2 phút): ", "HS viết nhanh vào vở."),
                    ("Bước 3. Chia sẻ (2 phút — Slide 13): ", "Gọi 2 HS đọc cam kết trước lớp."),
                    ("Bước 4. Tổng kết & Dặn dò (2 phút — Slide 14): ", "GV chốt thông điệp và giao hoàn thiện Bảng cam kết, đọc trước Bài 7."),
                ],
                "right_items": [
                    ("Thông điệp bài học (Slide 14):", "", True),
                    ("- ", "“AI không thay thế con người, nhưng những người biết hợp tác hiệu quả với AI sẽ dẫn đầu trong tương lai!”"),
                ],
            },
        ],
        "time_note": "Tổng thời gian giảng dạy 42 phút (4 + 11 + 10 + 10 + 7), dự phòng 3 phút — bảo đảm gọn gàng trong 1 tiết 45 phút.",
        "worksheet_title": "PHỤ LỤC: PHIẾU HỌC TẬP SỐ 1 (DÙNG CHO HOẠT ĐỘNG 2 — 4 PHÚT)",
        "worksheet_rows": [
            ("Ngành nghề (SGK trang 21)", "AI hỗ trợ việc gì?  |  Con người cần làm chủ kĩ năng gì?"),
            ("1. Giáo viên\n2. Bác sĩ", "1. ..................................................................\n2. .................................................................."),
            ("3. Kĩ sư nông nghiệp\n4. Nhà thiết kế đồ họa\n5. Luật sư", "3. ..................................................................\n4. ..................................................................\n5. .................................................................."),
        ],
    }, docx_path)
    return docx_path, pptx_path


# =============================================================================
# BÀI 7: TRÁCH NHIỆM KHI SỬ DỤNG AI (SGK trang 24 - 25)
# =============================================================================
def build_bai_07():
    pptx_name = "AI09.07_Bai7_Trach_nhiem_khi_su_dung_AI_1Tiet.pptx"
    docx_name = "AI09.07_Bai7_Trach_nhiem_khi_su_dung_AI_KHBD_1Tiet.docx"
    pptx_path, docx_path = os.path.join(OUT_DIR, pptx_name), os.path.join(OUT_DIR, docx_name)
    img1 = os.path.join(ASSET_DIR, "ill_b7_01_responsibility.png")
    img2 = os.path.join(ASSET_DIR, "ill_b7_02_fake_check.png")

    prs = new_prs()
    src = "SGK Giáo dục Trí tuệ nhân tạo 9, trang 24 – 25"

    build_cover_slide(
        prs,
        title="BÀI 7. TRÁCH NHIỆM KHI SỬ DỤNG AI",
        subtitle="Chịu trách nhiệm cuối cùng • Khai báo minh bạch • Nhận diện & ứng phó giả mạo",
        objectives=[
            "Trình bày trách nhiệm kiểm soát, khai báo minh bạch và vai trò giám sát của cá nhân, cộng đồng.",
            "Phân tích dấu hiệu nhận biết hình ảnh, video, văn bản giả mạo do AI tạo ra.",
            "Biết cách kiểm chứng thông tin (tìm ảnh ngược, nguồn chuẩn) và ứng phó khi gặp lừa đảo AI.",
        ],
        source_text=src,
        notes_text="SLIDE 1 — MỞ ĐẦU (1p): Giới thiệu Bài 7 và 3 mục tiêu cốt lõi. Tổng 42p dạy + 3p dự phòng.",
        accent=RED,
    )

    build_prompt_hint_slide(
        prs,
        badge="HOẠT ĐỘNG 1 • KHỞI ĐỘNG (3 PHÚT)",
        title="AI viết sai dữ liệu trong bài nộp: Ai phải chịu trách nhiệm?",
        slide_num=2,
        prompt_label="TÌNH HUỐNG MỞ ĐẦU (1 PHÚT):",
        prompt_text="Một bạn dùng AI viết đoạn văn cho bài Ngữ văn và AI đưa sai dữ liệu lịch sử. Khi thầy cô chấm bài phát hiện lỗi sai, trách nhiệm thuộc về AI hay thuộc về học sinh?",
        hint_title="ĐỊNH HƯỚNG BÀI HỌC:",
        hint_items=[
            "AI chỉ là công cụ — người sử dụng và nộp sản phẩm luôn là người chịu trách nhiệm cuối cùng!",
            "Bài học hôm nay giúp em nắm rõ trách nhiệm khai báo minh bạch và kĩ năng nhận diện, ứng phó tin giả AI.",
        ],
        badge_bg=BLUE, source_text="Mở đầu Bài 7, SGK trang 24",
        notes_text="SLIDE 2 — KHỞI ĐỘNG (3p): Gọi 2 HS trả lời nhanh → Click 1 hiện định hướng → Vào Hoạt động 2.",
    )

    build_image_task_slide(
        prs,
        badge="HOẠT ĐỘNG 2 • KHÁM PHÁ 1 (10 PHÚT)",
        title="Trách nhiệm người dùng & Vai trò cá nhân, cộng đồng",
        slide_num=3,
        img_path=img1,
        img_caption="Kiểm soát & Chịu trách nhiệm  ➜  Khai báo minh bạch  ➜  Giám sát & Phản hồi cộng đồng",
        task_title="NHIỆM VỤ CÁ NHÂN (3 PHÚT — ĐỌC MỤC 1 & 2, SGK TRANG 24):",
        task_lines=[
            "1. Nêu 2 nguyên tắc người dùng phải tuân thủ khi dùng AI hỗ trợ học tập và giải thích vì sao khai báo dùng AI là trung thực.",
            "2. Cá nhân và cộng đồng có vai trò gì khi phát hiện AI đưa thông tin sai lệch hoặc rủi ro?",
        ],
        badge_bg=NAVY, task_bg=BLUE_BG, task_acc=BLUE,
        source_text="Mục 1 & 2, SGK trang 24",
        notes_text="SLIDE 3 — KHÁM PHÁ 1 (4p: 1p giao + 3p cá nhân đọc trang 24 SGK). Click 1, 2 hiện sơ đồ & câu hỏi.",
    )

    build_two_cols_conclusion_slide(
        prs,
        badge="HOẠT ĐỘNG 2 • PHÂN TÍCH TRÁCH NHIỆM (3 PHÚT)",
        title="Trách nhiệm của bản thân và sức mạnh giám sát cộng đồng",
        slide_num=4,
        left_title="2 NGUYÊN TẮC CỦA NGƯỜI DÙNG",
        left_items=[
            "Kiểm soát & chịu trách nhiệm cuối cùng: Đối chiếu lại với SGK, nguồn chính thống; sai sót do mình chịu trách nhiệm.",
            "Khai báo minh bạch: Ghi chú rõ công cụ AI đã hỗ trợ — đây là hành động trung thực, không phải gian lận.",
        ],
        right_title="VAI TRÒ CÁ NHÂN & CỘNG ĐỒNG",
        right_items=[
            "Cá nhân là “người giám sát kĩ thuật số”: Chủ động phản hồi lỗi sai để nhà phát triển sửa chữa.",
            "Cộng đồng: Chung tay xây dựng quy tắc ứng xử chuẩn mực, bảo vệ nhóm dễ bị tổn thương.",
        ],
        concl_lead="CHỐT VẤN ĐỀ: ",
        concl_body="Dùng AI có trách nhiệm bắt đầu từ sự trung thực của mỗi cá nhân và tinh thần chủ động lên tiếng vì cộng đồng.",
        source_text="SGK trang 24",
        notes_text="SLIDE 4 — BÁO CÁO (3p): Gọi 2 HS trả lời → Click 1, 2, 3 đối chiếu và chốt.",
    )

    build_ghibai_rows_slide(
        prs,
        badge="✎ GHI BÀI • PHẦN 1 (3 PHÚT)",
        title="1. Trách nhiệm người dùng và vai trò giám sát",
        slide_num=5,
        rows=[
            ("• Kiểm soát & chịu trách nhiệm cuối cùng: ", "Luôn kiểm tra, đối chiếu thông tin từ AI với nguồn chuẩn; người dùng chịu trách nhiệm về mọi sai sót.", BLUE_BG, BLUE),
            ("• Khai báo minh bạch: ", "Ghi chú rõ ràng công cụ và phần việc AI đã hỗ trợ trong sản phẩm học tập.", GREEN_BG, GREEN),
            ("• Cá nhân & Cộng đồng: ", "Chủ động phản hồi lỗi cho nhà phát triển; cùng xây dựng môi trường sử dụng AI an toàn, công bằng.", ORANGE_BG, ORANGE_BRIGHT),
        ],
        source_text="SGK trang 24",
        notes_text="SLIDE 5 — ✎ GHI BÀI PHẦN 1 (3p): Click 1, 2, 3 hiện 3 ý cốt lõi để HS ghi vở.",
    )

    build_image_task_slide(
        prs,
        badge="HOẠT ĐỘNG 3 • KHÁM PHÁ 2 (11 PHÚT)",
        title="Nhận diện, kiểm chứng và ứng phó nội dung giả mạo AI",
        slide_num=6,
        img_path=img2,
        img_caption="Quy trình 3 bước vàng: 1. Soi dấu hiệu  ➜  2. Kiểm chứng nguồn  ➜  3. Ứng phó & Báo cáo",
        task_title="THẢO LUẬN NHÓM 4 HS (3 PHÚT — PHIẾU HỌC TẬP SỐ 1, SGK TRANG 24 – 25):",
        task_lines=[
            "1. Chỉ ra dấu hiệu bất thường của Ảnh/Video giả AI và Văn bản do AI viết.",
            "2. Nêu các bước kiểm chứng khi gặp tin sốc và cách ứng phó nếu phát hiện lừa đảo liên quan người thân.",
        ],
        badge_bg=NAVY, task_bg=RED_BG, task_acc=RED,
        source_text="Mục 3, SGK trang 24 – 25",
        notes_text="SLIDE 6 — KHÁM PHÁ 2 (5p: 2p giao + 3p nhóm làm Phiếu học tập số 1). Click 1, 2 hiện sơ đồ & nhiệm vụ.",
    )

    build_three_cards_slide(
        prs,
        badge="HOẠT ĐỘNG 3 • BÁO CÁO & THẢO LUẬN (3 PHÚT)",
        title="Bí quyết soi tin giả AI và bảo vệ bản thân, gia đình",
        slide_num=7,
        cards=[
            ("1. DẤU HIỆU GIẢ MẠO", "Ảnh/video: bàn tay thừa ngón, ánh sáng/bóng đổ vô lí, khẩu hình lệch.\nVăn bản: lặp ý, thiếu cảm xúc.", RED_BG, RED),
            ("2. KIỂM CHỨNG THÔNG TIN", "Tuyệt đối không chia sẻ ngay! Tra báo chính thống và dùng tìm kiếm hình ảnh ngược (Google Lens).", BLUE_BG, BLUE),
            ("3. CÁCH ỨNG PHÓ", "Không làm theo, không bấm link lạ, không gửi mã OTP; bấm “Báo cáo” (Report) và báo bố mẹ, thầy cô.", GREEN_BG, GREEN),
        ],
        bottom_lead="LƯU Ý QUAN TRỌNG: ",
        bottom_body="Chia sẻ ngay một tin “nóng” chưa kiểm chứng chính là tiếp tay phát tán tin giả và gây hại cho cộng đồng!",
        source_text="SGK trang 24 – 25",
        notes_text="SLIDE 7 — BÁO CÁO (3p): Đại diện nhóm báo cáo → thảo luận “tìm kiếm hình ảnh ngược” → Click 1, 2, 3, 4.",
    )

    build_ghibai_two_boxes_slide(
        prs,
        badge="✎ GHI BÀI • PHẦN 2 (3 PHÚT)",
        title="2. Nhận diện, kiểm chứng và ứng phó giả mạo AI",
        slide_num=8,
        box1_title="DẤU HIỆU & KIỂM CHỨNG NỘI DUNG GIẢ MẠO",
        box1_items=[
            ("• Dấu hiệu: ", "Ảnh/video méo tay, ánh sáng bất thường, khẩu hình lệch; văn bản lặp ý, thiếu logic."),
            ("• Kiểm chứng: ", "Không chia sẻ vội; đối chiếu báo chính thống và dùng tìm kiếm hình ảnh ngược."),
        ],
        box2_title="NGUYÊN TẮC ỨNG PHÓ LỪA ĐẢO AI",
        box2_items=[
            ("• Tự bảo vệ: ", "Không làm theo yêu cầu chuyển tiền, không bấm link lạ, không lộ thông tin cá nhân."),
            ("• Hành động: ", "Sử dụng tính năng “Báo cáo” (Report) và thông báo ngay cho bố mẹ, thầy cô."),
        ],
        source_text="SGK trang 24 – 25",
        notes_text="SLIDE 8 — ✎ GHI BÀI PHẦN 2 (3p): Click 1, 2 hiện 2 khung cho HS ghi vở.",
    )

    build_prompt_hint_slide(
        prs,
        badge="HOẠT ĐỘNG 4 • LUYỆN TẬP (10 PHÚT)",
        title="Xử lí 2 tình huống thực tế (Luyện tập trang 25 SGK)",
        slide_num=9,
        prompt_label="NHIỆM VỤ CÁ NHÂN (3 PHÚT — VIẾT NGẮN VÀO VỞ):",
        prompt_text="Bài 1: Bạn Lan dùng AI lên ý tưởng và tìm ảnh cho bài thuyết trình Lịch sử. Hãy viết giúp Lan 1 câu khai báo minh bạch.\nBài 2: Thấy 1 bức ảnh rất sinh động nhưng ánh sáng, bóng đổ thiếu tự nhiên, em kiểm chứng bằng cách nào?",
        hint_title="GỢI Ý THỰC HIỆN:",
        hint_items=[
            "Bài 1: Ghi rõ tên công cụ AI, phần việc AI hỗ trợ và xác nhận nội dung đã được kiểm chứng theo SGK.",
            "Bài 2: Đi đủ 3 bước: Soi chi tiết nhỏ → Tìm kiếm ảnh ngược (Google Lens) → Tra báo chính thống.",
        ],
        badge_bg=ORANGE_BRIGHT, source_text="Phần Luyện tập, SGK trang 25",
        notes_text="SLIDE 9 — LUYỆN TẬP (4p: 1p giao + 3p cá nhân). Click 1 hiện gợi ý.",
    )

    build_two_cols_conclusion_slide(
        prs,
        badge="HOẠT ĐỘNG 4 • CHỐT ĐÁP ÁN LUYỆN TẬP (3 PHÚT)",
        title="Đáp án chuẩn cho Bài 1 và Bài 2 (SGK trang 25)",
        slide_num=10,
        left_title="BÀI 1 — MẪU KHAI BÁO CỦA BẠN LAN",
        left_items=[
            "Đặt ở cuối slide hoặc trang bìa tài liệu:",
            "“Ý tưởng dàn ý và hình ảnh minh họa có sự hỗ trợ của công cụ AI (ChatGPT/Canva AI); kiến thức lịch sử đã được kiểm chứng theo SGK Lịch sử 9.”",
        ],
        right_title="BÀI 2 — 3 BƯỚC KIỂM CHỨNG ẢNH",
        right_items=[
            "Bước 1: Soi kĩ chi tiết nhỏ (ngón tay, đổ bóng, hậu cảnh).",
            "Bước 2: Dùng Google Images / Lens tìm kiếm hình ảnh ngược.",
            "Bước 3: Tra cứu báo chí chính thống xác thực sự kiện.",
        ],
        concl_lead="KẾT LUẬN: ",
        concl_body="Minh bạch khi sáng tạo và cẩn trọng khi kiểm chứng là 2 thói quen vàng của công dân số có trách nhiệm.",
        badge_bg=ORANGE_BRIGHT, l_bg=BLUE_BG, l_acc=BLUE, r_bg=GREEN_BG, r_acc=GREEN,
        source_text="SGK trang 25",
        notes_text="SLIDE 10 — CHỐT LUYỆN TẬP (3p): Gọi 2 HS trả lời Bài 1, Bài 2 → Click 1, 2, 3 chốt.",
    )

    build_mcq_slide(
        prs,
        badge="HOẠT ĐỘNG 4 • KIỂM TRA NHANH (CÂU 1/2)",
        title="Câu 1: Khai báo minh bạch khi dùng AI trong học tập",
        slide_num=11,
        question="Vì sao học sinh cần ghi chú rõ việc sử dụng công cụ AI hỗ trợ trong bài thuyết trình?",
        options=[
            ("A.", "Để khoe với bạn bè rằng mình biết dùng nhiều phần mềm đắt tiền."),
            ("B.", "Để thể hiện sự trung thực học thuật và minh bạch nguồn hỗ trợ."),
            ("C.", "Để nếu bài có sai sót thì đổ toàn bộ lỗi cho phần mềm AI."),
            ("D.", "Để giáo viên không cần chấm nội dung kiến thức của bài."),
        ],
        ans_letter="B",
        ans_explain="Khai báo minh bạch thể hiện sự trung thực, tôn trọng quy chuẩn học thuật và trách nhiệm cá nhân.",
        source_text="Câu hỏi củng cố Bài 7",
        notes_text="SLIDE 11 — CÂU 1 (1,5p): HS chọn nhanh → Click 1 hiện Đáp án B.",
    )

    build_mcq_slide(
        prs,
        badge="HOẠT ĐỘNG 4 • KIỂM TRA NHANH (CÂU 2/2)",
        title="Câu 2: Ứng phó khi thấy tin sốc nghi giả mạo AI",
        slide_num=12,
        question="Khi thấy một video cảnh báo gây hoang mang có dấu hiệu cắt ghép bằng AI trên mạng xã hội, em nên làm gì đầu tiên?",
        options=[
            ("A.", "Chia sẻ ngay lập tức vào tất cả nhóm lớp để mọi người cùng biết."),
            ("B.", "Bấm vào đường link lạ dưới bình luận để xem thêm chi tiết."),
            ("C.", "Dừng lại, không chia sẻ vội; kiểm chứng trên nguồn báo chí chính thống."),
            ("D.", "Tải về đăng lại lên trang cá nhân để tăng lượt xem."),
        ],
        ans_letter="C",
        ans_explain="Tuyệt đối không chia sẻ khi chưa kiểm chứng để tránh tiếp tay lan truyền tin giả và lừa đảo.",
        source_text="Câu hỏi củng cố Bài 7",
        notes_text="SLIDE 12 — CÂU 2 (1,5p): HS chọn nhanh → Click 1 hiện Đáp án C.",
    )

    build_vandung_slide(
        prs,
        badge="HOẠT ĐỘNG 5 • VẬN DỤNG (7 PHÚT)",
        title="Xây dựng “Quy tắc 3 Không” bảo vệ gia đình trước AI giả mạo",
        slide_num=13,
        task_label="NHIỆM VỤ VẬN DỤNG (Phác thảo 2 phút tại lớp, hoàn thiện bản A4/vở ở nhà):",
        task_text="1. Tìm 1 ví dụ tin nhắn/ảnh/video nghi do AI giả mạo trên mạng.\n2. Đề xuất bản “Quy tắc 3 Không” cho gia đình khi nhận cuộc gọi hoặc tin nhắn nghi lừa đảo AI.",
        left_title="GỢI Ý “QUY TẮC 3 KHÔNG”",
        left_items=[
            "KHÔNG tin ngay cuộc gọi video/giọng nói đòi chuyển tiền gấp.",
            "KHÔNG bấm vào đường link lạ, không cung cấp mã OTP.",
            "KHÔNG chia sẻ vội tin giật gân khi chưa kiểm chứng nguồn chuẩn.",
        ],
        right_title="HÀNH ĐỘNG KÈM THEO",
        right_items=[
            "Gọi lại trực tiếp bằng số điện thoại thường dùng để xác minh.",
            "Thống nhất 1 câu hỏi bí mật riêng trong gia đình.",
            "Báo ngay cho người lớn hoặc cơ quan chức năng khi bị đe dọa.",
        ],
        source_text="Hoạt động Vận dụng, KHBD Bài 7",
        notes_text="SLIDE 13 — VẬN DỤNG (5p: 1p giao + 2p phác thảo + 2p gọi 2 HS chia sẻ). Click 1, 2 hiện gợi ý.",
    )

    build_summary_hw_slide(
        prs,
        message_text="“AI là công cụ hỗ trợ đắc lực nhưng con người là trung tâm kiểm soát.\nHãy là người dùng AI thông thái, trung thực và có trách nhiệm với cộng đồng!”",
        hw_items=[
            ("1. Hoàn thiện bản “Quy tắc 3 Không”: ", "Trình bày trên 1 trang giấy A4 hoặc trang vở kèm 1 ví dụ tin giả AI đã quan sát được."),
            ("2. Chia sẻ với gia đình: ", "Trao đổi với bố mẹ cách nhận diện và kiểm chứng cuộc gọi/tin nhắn giả mạo AI."),
            ("3. Chuẩn bị bài mới: ", "Đọc trước Bài 8: Kiến tạo AI công bằng (SGK trang 27 – 28)."),
        ],
        source_text=src,
        notes_text="SLIDE 14 — TỔNG KẾT & DẶN DÒ (2p + 3p dự phòng toàn tiết). Click 1 hiện BTVN.",
    )

    finalize_and_save_pptx(prs, pptx_path)

    build_khbd_docx({
        "lesson_title": "Bài 7. Trách nhiệm khi sử dụng AI",
        "pptx_filename": pptx_name,
        "sgk_pages": "trang 24 – 25",
        "knowledge": [
            "Trách nhiệm kiểm soát, chịu trách nhiệm cuối cùng và khai báo minh bạch khi dùng AI; vai trò giám sát của cá nhân, cộng đồng.",
            "Dấu hiệu nhận biết nội dung giả mạo AI, phương pháp kiểm chứng (nguồn uy tín, tìm ảnh ngược) và cách ứng phó lừa đảo.",
        ],
        "competencies": [
            "Khai báo được việc sử dụng AI minh bạch trong sản phẩm học tập của bản thân.",
            "Phân tích dấu hiệu giả mạo, kiểm chứng thông tin và đề xuất cách ứng phó an toàn.",
        ],
        "qualities": [
            ("Trung thực và Trách nhiệm: ", "Không gian lận khi dùng AI; chủ động kiểm chứng và bảo vệ gia đình, cộng đồng trước rủi ro số."),
        ],
        "activities": [
            {
                "heading": "1. Hoạt động 1: Khởi động (4 phút — Slide 1, 2)",
                "goal": "Đặt vấn đề về trách nhiệm cuối cùng khi dùng AI hỗ trợ học tập.",
                "content": "Trả lời nhanh tình huống AI đưa sai dữ liệu lịch sử trong bài Ngữ văn (Slide 2).",
                "product": "Ý kiến miệng của HS khẳng định trách nhiệm thuộc về người sử dụng.",
                "left_steps": [
                    ("Bước 1. Chuyển giao nhiệm vụ (1 phút — Slide 1, 2): ", "GV giới thiệu mục tiêu (Slide 1) và nêu tình huống (Slide 2): AI viết sai dữ liệu lịch sử trong bài nộp thì ai chịu trách nhiệm?"),
                    ("Bước 2. Thực hiện nhiệm vụ (1 phút): ", "HS suy nghĩ cá nhân."),
                    ("Bước 3. Báo cáo (1 phút): ", "Gọi 2 HS trả lời nhanh."),
                    ("Bước 4. Dẫn vào bài (1 phút): ", "GV chốt người dùng chịu trách nhiệm cuối cùng và dẫn vào Hoạt động 2."),
                ],
                "right_items": [("Chốt mở đầu (Slide 2):", "", True), ("- ", "AI là công cụ, người dùng nộp sản phẩm phải chịu trách nhiệm cuối cùng.")],
            },
            {
                "heading": "2. Hoạt động 2: Khám phá 1 — Trách nhiệm người dùng & Vai trò giám sát (10 phút — Slide 3 đến Slide 5)",
                "goal": "Nêu được 2 nguyên tắc của người dùng AI và vai trò giám sát của cá nhân, cộng đồng.",
                "content": "Đọc Mục 1 & 2 SGK trang 24 (Slide 3), phân tích (Slide 4) và ghi bài (Slide 5).",
                "product": "Câu trả lời cá nhân và phần ghi vở Mục 1.",
                "left_steps": [
                    ("Bước 1. Chuyển giao nhiệm vụ (1 phút — Slide 3): ", "HS đọc cá nhân mục 1, 2 trang 24 SGK trong 3 phút, nêu 2 nguyên tắc người dùng và vai trò cá nhân, cộng đồng."),
                    ("Bước 2. Thực hiện nhiệm vụ (3 phút): ", "HS đọc SGK và ghi ý chính."),
                    ("Bước 3. Báo cáo, thảo luận (3 phút — Slide 4): ", "Gọi 2 HS trình bày; thảo luận vì sao khai báo dùng AI là trung thực chứ không phải gian lận."),
                    ("Bước 4. Ghi bài (3 phút — Slide 5): ", "GV bấm hiện ✎ GHI BÀI Phần 1 trên Slide 5 cho HS ghi vở."),
                ],
                "right_items": [
                    ("✎ GHI BÀI — 1. Trách nhiệm & Giám sát (Slide 5):", "", True),
                    ("- ", "Kiểm soát & chịu trách nhiệm cuối cùng đối với sản phẩm."),
                    ("- ", "Khai báo minh bạch công cụ AI đã hỗ trợ."),
                    ("- ", "Cá nhân phản hồi lỗi; cộng đồng xây quy tắc sử dụng an toàn."),
                ],
            },
            {
                "heading": "3. Hoạt động 3: Khám phá 2 — Nhận diện, kiểm chứng & ứng phó giả mạo AI (11 phút — Slide 6 đến Slide 8)",
                "goal": "Phân tích dấu hiệu giả mạo AI, quy trình kiểm chứng và cách ứng phó lừa đảo.",
                "content": "Thảo luận nhóm 4 HS hoàn thành Phiếu học tập số 1 (SGK trang 24 – 25 / Slide 6), báo cáo (Slide 7) và ghi bài (Slide 8).",
                "product": "Phiếu học tập số 1 và phần ghi vở Mục 2.",
                "left_steps": [
                    ("Bước 1. Chuyển giao nhiệm vụ (2 phút — Slide 6): ", "Nhóm 4 HS đọc mục 3 trang 24 – 25 SGK hoàn thành Phiếu học tập số 1 trong 3 phút."),
                    ("Bước 2. Thực hiện nhiệm vụ (3 phút): ", "Các nhóm điền dấu hiệu giả mạo, cách kiểm chứng và ứng phó."),
                    ("Bước 3. Báo cáo, thảo luận (3 phút — Slide 7): ", "Đại diện 2 nhóm trình bày; thảo luận tác hại của chia sẻ tin nóng vội và khái niệm “tìm kiếm hình ảnh ngược”."),
                    ("Bước 4. Ghi bài (3 phút — Slide 8): ", "GV bấm hiện ✎ GHI BÀI Phần 2 trên Slide 8 cho HS ghi vở."),
                ],
                "right_items": [
                    ("✎ GHI BÀI — 2. Ứng phó nội dung giả mạo (Slide 8):", "", True),
                    ("- Dấu hiệu: ", "Ảnh méo tay, sai bóng, lệch khẩu hình; văn lặp ý."),
                    ("- Kiểm chứng: ", "Không chia sẻ ngay; tra nguồn chính thống, tìm ảnh ngược."),
                    ("- Ứng phó: ", "Không bấm link lạ, nhấn Report, báo bố mẹ/thầy cô."),
                ],
            },
            {
                "heading": "4. Hoạt động 4: Luyện tập — Tình huống trang 25 & Kiểm tra nhanh (10 phút — Slide 9 đến Slide 12)",
                "goal": "Viết được câu khai báo AI minh bạch, nêu quy trình kiểm chứng ảnh và trả lời 2 câu trắc nghiệm.",
                "content": "Giải Bài 1, Bài 2 trang 25 SGK (Slide 9 – 10) và 2 câu trắc nghiệm nhanh (Slide 11 – 12).",
                "product": "Câu khai báo cho bạn Lan, quy trình 3 bước kiểm chứng ảnh và đáp án trắc nghiệm.",
                "left_steps": [
                    ("Bước 1. Giao nhiệm vụ (1 phút — Slide 9): ", "HS làm cá nhân 3 phút 2 bài tập trang 25 SGK."),
                    ("Bước 2. Thực hiện nhiệm vụ (3 phút): ", "HS viết vào vở; GV hỗ trợ cách diễn đạt câu khai báo."),
                    ("Bước 3. Báo cáo & Chốt (3 phút — Slide 10): ", "Gọi 2 HS trình bày → GV bấm hiện đáp án chuẩn trên Slide 10."),
                    ("Bước 4. Kiểm tra nhanh (3 phút — Slide 11, 12): ", "HS chọn đáp án Câu 1, Câu 2 → GV bấm hiện đáp án."),
                ],
                "right_items": [
                    ("Chốt Luyện tập (Slide 10 – 12):", "", True),
                    ("- ", "Bài 1: Ghi rõ công cụ AI hỗ trợ + xác nhận đã kiểm chứng SGK."),
                    ("- ", "Bài 2: Soi chi tiết → Tìm ảnh ngược (Google Lens) → Tra báo chuẩn."),
                    ("- ", "Trắc nghiệm: Câu 1: B   |   Câu 2: C"),
                ],
            },
            {
                "heading": "5. Hoạt động 5: Vận dụng — Quy tắc 3 Không & Dặn dò (7 phút — Slide 13, 14)",
                "goal": "Xây dựng bản “Quy tắc 3 Không” bảo vệ gia đình trước lừa đảo AI.",
                "content": "Phác thảo nhanh tại lớp (Slide 13) và hoàn thiện, chia sẻ với gia đình ở nhà (Slide 14).",
                "product": "Bản Quy tắc 3 Không cá nhân.",
                "left_steps": [
                    ("Bước 1. Giao nhiệm vụ (1 phút — Slide 13): ", "HS phác thảo 3 nguyên tắc “KHÔNG” cho gia đình khi gặp cuộc gọi/tin nhắn nghi giả mạo AI."),
                    ("Bước 2. Thực hiện nhiệm vụ (2 phút): ", "HS viết nhanh vào vở."),
                    ("Bước 3. Chia sẻ (2 phút — Slide 13): ", "Gọi 2 HS trình bày; GV bấm hiện khung gợi ý."),
                    ("Bước 4. Tổng kết & Dặn dò (2 phút — Slide 14): ", "GV chốt thông điệp và giao hoàn thiện bản A4, đọc trước Bài 8."),
                ],
                "right_items": [
                    ("Thông điệp bài học (Slide 14):", "", True),
                    ("- ", "“Hãy là người dùng AI thông thái, trung thực và có trách nhiệm với cộng đồng!”"),
                ],
            },
        ],
        "time_note": "Tổng thời gian giảng dạy 42 phút (4 + 10 + 11 + 10 + 7), dự phòng 3 phút — bảo đảm gọn gàng trong 1 tiết 45 phút.",
        "worksheet_title": "PHỤ LỤC: PHIẾU HỌC TẬP SỐ 1 (DÙNG CHO HOẠT ĐỘNG 3 — 3 PHÚT)",
        "worksheet_rows": [
            ("Nhóm: ............................   Lớp: 9....", "Nội dung: Nhận diện & Ứng phó giả mạo AI"),
            ("1. Dấu hiệu bất thường của Ảnh/Video AI và Văn bản AI:", "- Ảnh/Video: ........................................................\n- Văn bản: ..........................................................."),
            ("2. Các bước kiểm chứng khi gặp tin sốc / ảnh nghi giả:", "....................................................................."),
            ("3. Cách ứng phó khi phát hiện lừa đảo AI:", "....................................................................."),
        ],
    }, docx_path)
    return docx_path, pptx_path


# =============================================================================
# BÀI 8: KIẾN TẠO AI CÔNG BẰNG (SGK trang 27 - 28)
# =============================================================================
def build_bai_08():
    pptx_name = "AI09.08_Bai8_Kien_tao_AI_cong_bang_1Tiet.pptx"
    docx_name = "AI09.08_Bai8_Kien_tao_AI_cong_bang_KHBD_1Tiet.docx"
    pptx_path, docx_path = os.path.join(OUT_DIR, pptx_name), os.path.join(OUT_DIR, docx_name)
    img1 = os.path.join(ASSET_DIR, "ill_b8_01_3principles.png")
    img2 = os.path.join(ASSET_DIR, "ill_b8_02_dataset_1000.png")

    prs = new_prs()
    src = "SGK Giáo dục Trí tuệ nhân tạo 9, trang 27 – 28"

    build_cover_slide(
        prs,
        title="BÀI 8. KIẾN TẠO AI CÔNG BẰNG",
        subtitle="3 Lí do huấn luyện công bằng • 3 Nguyên tắc thu thập dữ liệu • Bài toán 1.000 ảnh",
        objectives=[
            "Giải thích được tầm quan trọng của việc huấn luyện AI không phân biệt đối xử, tôn trọng đa dạng.",
            "Nêu và phân biệt được 3 nguyên tắc thu thập dữ liệu bảo đảm công bằng cho AI.",
            "Phân tích, điều chỉnh được bộ dữ liệu 1.000 ảnh điểm danh và đề xuất tiêu chí cho Trợ lí ảo AI.",
        ],
        source_text=src,
        notes_text="SLIDE 1 — MỞ ĐẦU (1p): Giới thiệu Bài 8 và 3 mục tiêu cốt lõi. Tổng 42p dạy + 3p dự phòng.",
        accent=GREEN,
    )

    build_prompt_hint_slide(
        prs,
        badge="HOẠT ĐỘNG 1 • KHỞI ĐỘNG (3 PHÚT)",
        title="Điều gì xảy ra nếu AI y tế chỉ học từ dữ liệu người lớn?",
        slide_num=2,
        prompt_label="CÂU HỎI KHỞI ĐỘNG (1 PHÚT — ĐỌC MỤC 1, SGK TRANG 27):",
        prompt_text="Nếu một hệ thống AI chẩn đoán y tế chỉ được huấn luyện bằng dữ liệu của người trưởng thành nhưng lại đem đi chẩn đoán cho trẻ em, hậu quả gì sẽ xảy ra?",
        hint_title="ĐỊNH HƯỚNG BÀI HỌC:",
        hint_items=[
            "Hệ thống sẽ chẩn đoán sai lệch, bỏ sót bệnh vì đặc điểm cơ thể trẻ em rất khác người trưởng thành.",
            "Muốn AI tin cậy cho mọi người, phải kiến tạo AI công bằng ngay từ khâu thu thập dữ liệu!",
        ],
        badge_bg=BLUE, source_text="Mục 1, SGK trang 27",
        notes_text="SLIDE 2 — KHỞI ĐỘNG (3p): Gọi 2 HS trả lời nhanh → Click 1 hiện định hướng → Vào Hoạt động 2.",
    )

    build_three_cards_slide(
        prs,
        badge="HOẠT ĐỘNG 2 • KHÁM PHÁ 1 (9 PHÚT)",
        title="Ba lí do bắt buộc phải huấn luyện AI công bằng",
        slide_num=3,
        cards=[
            ("1. BẢO ĐẢM CÔNG BẰNG", "Ngăn chặn máy móc lặp lại và phóng đại các định kiến xã hội đối với nhóm yếu thế.", BLUE_BG, BLUE),
            ("2. PHẢN ÁNH THỰC TẾ", "Giúp AI nhận diện và phục vụ tốt mọi đối tượng (đa dạng giới tính, độ tuổi, vùng miền...).", ORANGE_BG, ORANGE_BRIGHT),
            ("3. XÂY DỰNG NIỀM TIN", "Giúp xã hội an tâm ứng dụng AI vào các lĩnh vực trọng yếu như y tế, giáo dục, an ninh.", GREEN_BG, GREEN),
        ],
        bottom_lead="CÂU HỎI PHẢN BIỆN: ",
        bottom_body="Nếu AI chính xác 98% ở nhóm đa số nhưng sai liên tục ở nhóm thiểu số, ta có coi đó là hệ thống tin cậy không? → KHÔNG!",
        source_text="Mục 1, SGK trang 27",
        notes_text="SLIDE 3 — KHÁM PHÁ 1 (4p: 1p đọc SGK + 3p báo cáo). Click 1, 2, 3 hiện 3 lí do → Click 4 chốt câu hỏi phản biện.",
    )

    build_image_task_slide(
        prs,
        badge="HOẠT ĐỘNG 2 • KHÁM PHÁ 2 (5 PHÚT)",
        title="Ba nguyên tắc thu thập dữ liệu để AI công bằng",
        slide_num=4,
        img_path=img1,
        img_caption="1. Tính đại diện đa dạng   ➜   2. Cân đối tỉ lệ   ➜   3. Kiểm thử & Đánh giá độc lập",
        task_title="GHÉP NỐI NHANH CẶP ĐÔI (2 PHÚT — ĐỌC MỤC 2, SGK TRANG 27):",
        task_lines=[
            "Ghép Nguyên tắc (1. Đại diện đa dạng; 2. Cân đối tỉ lệ; 3. Kiểm thử độc lập) với mô tả đúng:",
            "(a) Kiểm tra sai số riêng từng nhóm   |   (b) Bao quát mọi nhóm đối tượng   |   (c) Số mẫu bám sát cơ cấu thực tế.",
        ],
        badge_bg=NAVY, task_bg=BLUE_BG, task_acc=BLUE,
        source_text="Mục 2, SGK trang 27",
        notes_text="SLIDE 4 — GHÉP NỐI NHANH (5p: 2p làm + 3p chốt đáp án 1-b, 2-c, 3-a). Hỏi thêm: vì sao phải kiểm thử riêng từng nhóm (tránh tỉ lệ chung che giấu lỗi ở nhóm nhỏ).",
    )

    build_ghibai_two_boxes_slide(
        prs,
        badge="✎ GHI BÀI • PHẦN 1 & 2 (3 PHÚT)",
        title="1. Tầm quan trọng & 3 Nguyên tắc thu thập dữ liệu công bằng",
        slide_num=5,
        box1_title="TẦM QUAN TRỌNG CỦA AI CÔNG BẰNG",
        box1_items=[
            ("• 3 giá trị cốt lõi: ", "(1) Bảo đảm công bằng cho mọi người; (2) Phản ánh đúng thế giới thực tế; (3) Xây dựng niềm tin vào công nghệ."),
        ],
        box2_title="3 NGUYÊN TẮC THU THẬP DỮ LIỆU CÔNG BẰNG (ĐÁP ÁN: 1-b, 2-c, 3-a)",
        box2_items=[
            ("1. Đại diện đa dạng: ", "Bao quát đủ mọi nhóm đối tượng (tuổi, giới tính, vùng miền...)."),
            ("2. Cân đối tỉ lệ: ", "Phản ánh hợp lí cơ cấu quần thể thực tế, tránh nhóm đa số lấn át."),
            ("3. Kiểm thử độc lập: ", "Đo sai số riêng biệt trên từng nhóm để kịp thời bổ sung dữ liệu."),
        ],
        source_text="SGK trang 27",
        notes_text="SLIDE 5 — ✎ GHI BÀI (3p): Click 1, 2 hiện 2 khung cốt lõi để HS ghi vở.",
    )

    build_image_task_slide(
        prs,
        badge="HOẠT ĐỘNG 3 • PHÂN TÍCH TÌNH HUỐNG (12 PHÚT)",
        title="Bài toán 1.000 ảnh AI điểm danh khuôn mặt (SGK trang 28)",
        slide_num=6,
        img_path=img2,
        img_caption="Trường có 1.000 HS: 50% Nữ, 30% Đeo kính, điểm danh Ngoài trời — nhưng dữ liệu thô bị lệch nặng!",
        task_title="THẢO LUẬN NHÓM 4 HS (4 PHÚT — PHIẾU HỌC TẬP SỐ 1, SGK TRANG 28):",
        task_lines=[
            "1. Chỉ ra các điểm thiên lệch của bộ 1.000 ảnh thô và dự đoán sự cố khi đưa vào điểm danh thật.",
            "2. Đề xuất phương án phân bổ lại 1.000 ảnh mới (Nam/Nữ, Đeo kính/Không kính, Trong phòng/Ngoài trời) cho công bằng.",
        ],
        badge_bg=NAVY, task_bg=ORANGE_BG, task_acc=ORANGE_BRIGHT,
        source_text="Tình huống điểm danh, SGK trang 27 – 28",
        notes_text="SLIDE 6 — TÌNH HUỐNG 1.000 ẢNH (6p: 2p đọc biểu đồ + 4p nhóm làm Phiếu học tập số 1). Click 1, 2 hiện chú thích & nhiệm vụ.",
    )

    build_two_cols_conclusion_slide(
        prs,
        badge="HOẠT ĐỘNG 3 • BÁO CÁO PHƯƠNG ÁN (4 PHÚT)",
        title="Chốt phương án phân bổ lại 1.000 ảnh điểm danh công bằng",
        slide_num=7,
        left_title="SỰ CỐ TỪ DỮ LIỆU THÔ THIÊN LỆCH",
        left_items=[
            "Dữ liệu thô lệch nặng về Nam (80%), không kính (95%), trong phòng (90%).",
            "Hậu quả: Điểm danh sai hoặc không nhận diện được HS nữ, HS đeo kính.",
            "Thất bại khi nắng gắt, trời râm ngoài cổng trường.",
        ],
        right_title="PHƯƠNG ÁN PHÂN BỔ 1.000 ẢNH MỚI",
        right_items=[
            "Giới tính: Nam 500 ảnh (50%) – Nữ 500 ảnh (50%).",
            "Phụ kiện: Đeo kính 300 ảnh (30%) – Không kính 700 ảnh (70%).",
            "Môi trường: Tăng ảnh chụp ngoài trời đa dạng ánh sáng lên 50% – 70%.",
        ],
        concl_lead="KẾT LUẬN TÌNH HUỐNG: ",
        concl_body="Thu thập dữ liệu công bằng không chỉ đủ số lượng mà phải cân đối tỉ lệ bám sát thực tế và bao quát môi trường vận hành!",
        source_text="SGK trang 28",
        notes_text="SLIDE 7 — BÁO CÁO (4p): Gọi 2 nhóm trình bày phương án tính 1.000 ảnh → Click 1, 2, 3 chốt.",
    )

    build_ghibai_rows_slide(
        prs,
        badge="✎ GHI BÀI • PHẦN 3 (2 PHÚT)",
        title="2. Quy tắc điều chỉnh dữ liệu huấn luyện thực tế",
        slide_num=8,
        rows=[
            ("• Kiểm tra cơ cấu thực tế: ", "Xác định đúng tỉ lệ các nhóm đối tượng (giới tính, phụ kiện, đặc điểm cá nhân) trước khi thu thập.", BLUE_BG, BLUE),
            ("• Cân bằng mẫu huấn luyện: ", "Phân bổ số lượng mẫu tương ứng cơ cấu thực tế (ví dụ 500 Nam – 500 Nữ; 300 Đeo kính – 700 Không kính).", GREEN_BG, GREEN),
            ("• Bao quát môi trường hoạt động: ", "Thu thập dữ liệu trong đúng điều kiện ánh sáng, không gian nơi AI sẽ vận hành thực tế.", ORANGE_BG, ORANGE_BRIGHT),
        ],
        source_text="SGK trang 28",
        notes_text="SLIDE 8 — ✎ GHI BÀI PHẦN 3 (2p): Click 1, 2, 3 chốt quy tắc điều chỉnh dữ liệu.",
    )

    build_prompt_hint_slide(
        prs,
        badge="HOẠT ĐỘNG 4 • LUYỆN TẬP (8 PHÚT)",
        title="Đề xuất tiêu chí dữ liệu cho Trợ lí ảo giọng nói toàn quốc",
        slide_num=9,
        prompt_label="NHIỆM VỤ CÁ NHÂN (3 PHÚT — VIẾT VÀO VỞ):",
        prompt_text="Một công ty muốn xây dựng Trợ lí ảo AI giọng nói cho mọi người dân Việt Nam. Hãy đề xuất các tiêu chí thu thập dữ liệu âm thanh (vùng miền, độ tuổi, giới tính, môi trường...) để AI công bằng, không bỏ sót nhóm nào.",
        hint_title="4 NHÓM TIÊU CHÍ CẦN QUAN TÂM:",
        hint_items=[
            "Vùng miền & phương ngữ (Bắc – Trung – Nam)   •   Độ tuổi (Trẻ em, người lớn, người cao tuổi).",
            "Giới tính & tông giọng đặc trưng   •   Môi trường âm thanh (yên tĩnh, ngoài đường, trời mưa, nhiều tạp âm).",
        ],
        badge_bg=ORANGE_BRIGHT, source_text="Hoạt động Luyện tập – Vận dụng, KHBD Bài 8",
        notes_text="SLIDE 9 — GIAO BÀI TẬP TRỢ LÍ ẢO (4p: 1p giao + 3p cá nhân). Click 1 hiện 4 nhóm tiêu chí gợi mở.",
    )

    build_three_cards_slide(
        prs,
        badge="HOẠT ĐỘNG 4 • CHỐT ĐỀ XUẤT (2 PHÚT)",
        title="Bộ tiêu chí thu thập dữ liệu âm thanh công bằng",
        slide_num=10,
        cards=[
            ("VÙNG MIỀN & TUỔI", "Đủ giọng 3 miền Bắc – Trung – Nam, phương ngữ địa phương; đủ mọi lứa tuổi từ trẻ em đến người cao tuổi.", BLUE_BG, BLUE),
            ("GIỚI TÍNH & ĐẶC ĐIỂM", "Cân bằng giọng nam, nữ, giọng nhanh/chậm, giọng nói nhỏ hoặc ngọng nhẹ.", ORANGE_BG, ORANGE_BRIGHT),
            ("MÔI TRƯỜNG ÂM THANH", "Thu cả trong phòng kín lẫn ngoài phố, nơi đông người, có tiếng xe cộ hoặc qua nhiều loại micro.", GREEN_BG, GREEN),
        ],
        source_text="KHBD Bài 8",
        notes_text="SLIDE 10 — CHỐT ĐỀ XUẤT (2p): Gọi 2 HS trình bày tiêu chí → Click 1, 2, 3 chốt.",
    )

    build_mcq_slide(
        prs,
        badge="HOẠT ĐỘNG 4 • KIỂM TRA NHANH (CÂU 1/2)",
        title="Câu 1: Ý nghĩa của Nguyên tắc Kiểm thử độc lập",
        slide_num=11,
        question="Vì sao cần kiểm thử và đánh giá sai số RIÊNG BIỆT trên từng nhóm đối tượng thay vì chỉ xem độ chính xác trung bình chung?",
        options=[
            ("A.", "Để tốn thêm nhiều thời gian và chi phí thử nghiệm hơn."),
            ("B.", "Vì độ chính xác chung cao có thể che giấu sai số rất lớn ở nhóm thiểu số."),
            ("C.", "Vì nhóm thiểu số không bao giờ sử dụng các sản phẩm công nghệ AI."),
            ("D.", "Để loại bỏ bớt các nhóm đối tượng khó nhận diện khỏi hệ thống."),
        ],
        ans_letter="B",
        ans_explain="Kiểm thử độc lập từng nhóm giúp phát hiện kịp thời sự thiên lệch bị ẩn giấu sau con số trung bình.",
        source_text="Câu hỏi củng cố Bài 8",
        notes_text="SLIDE 11 — CÂU 1 (1p): HS chọn nhanh → Click 1 hiện Đáp án B.",
    )

    build_mcq_slide(
        prs,
        badge="HOẠT ĐỘNG 4 • KIỂM TRA NHANH (CÂU 2/2)",
        title="Câu 2: Điều chỉnh bộ dữ liệu điểm danh khuôn mặt",
        slide_num=12,
        question="Nếu trường có 30% học sinh đeo kính nhưng bộ dữ liệu chỉ có 5% ảnh học sinh đeo kính, cách khắc phục ĐÚNG là gì?",
        options=[
            ("A.", "Yêu cầu tất cả học sinh tháo kính mỗi khi đi qua cổng trường."),
            ("B.", "Bổ sung ảnh học sinh đeo kính lên tỉ lệ tương ứng 30% trong tập dữ liệu."),
            ("C.", "Xóa hết 5% ảnh học sinh đeo kính cho đồng bộ."),
            ("D.", "Giữ nguyên bộ dữ liệu vì 95% ảnh không kính là đủ lớn."),
        ],
        ans_letter="B",
        ans_explain="Áp dụng nguyên tắc Cân đối tỉ lệ: bổ sung mẫu đeo kính đúng 30% bám sát cơ cấu thực tế của trường.",
        source_text="Câu hỏi củng cố Bài 8",
        notes_text="SLIDE 12 — CÂU 2 (1p): HS chọn nhanh → Click 1 hiện Đáp án B.",
    )

    build_vandung_slide(
        prs,
        badge="HOẠT ĐỘNG 5 • VẬN DỤNG MỞ RỘNG (5 PHÚT)",
        title="Mở rộng: Xử lí các nhóm đặc thù trong hệ thống điểm danh",
        slide_num=13,
        task_label="CÂU HỎI MỞ RỘNG TẠI LỚP (3 PHÚT):",
        task_text="Nếu trường học có thêm học sinh có vết bớt trên mặt, đeo khăn trùm đầu hoặc đổi kiểu tóc thường xuyên, đội ngũ phát triển AI cần điều chỉnh dữ liệu như thế nào để bảo đảm công bằng?",
        left_title="HƯỚNG ĐIỀU CHỈNH DỮ LIỆU",
        left_items=[
            "Bổ sung ảnh đại diện của các nhóm đặc thù (có sự đồng ý của HS/phụ huynh).",
            "Cập nhật định kì bộ ảnh khi HS thay đổi kiểu tóc, ngoại hình.",
            "Kiểm thử riêng độ chính xác trên các nhóm này trước khi vận hành.",
        ],
        right_title="GIẢI PHÁP DỰ PHÒNG CÔNG BẰNG",
        right_items=[
            "Luôn có phương án điểm danh dự phòng (thẻ HS / GV xác nhận).",
            "Không để lỗi công nghệ gây bất tiện hay phân biệt đối xử với HS.",
            "Bảo mật tuyệt đối kho ảnh khuôn mặt của học sinh.",
        ],
        source_text="Câu hỏi phát triển, KHBD Bài 8",
        notes_text="SLIDE 13 — MỞ RỘNG (3p): Gọi 1–2 HS nêu giải pháp → Click 1, 2 hiện chốt.",
    )

    build_summary_hw_slide(
        prs,
        message_text="“Để kiến tạo một nền AI nhân văn và công bằng,\nnguyên tắc tôn trọng sự đa dạng phải được đặt lên hàng đầu ngay từ dữ liệu đầu tiên!”",
        hw_items=[
            ("1. Hoàn thiện bài đề xuất: ", "Hoàn chỉnh bảng tiêu chí thu thập dữ liệu âm thanh cho Trợ lí ảo AI vào vở."),
            ("2. Tìm hiểu mở rộng: ", "Tìm thêm 1 ví dụ thực tế về AI thiên lệch dữ liệu qua sách báo hoặc Internet."),
            ("3. Chuẩn bị bài mới: ", "Đọc trước Bài 9: Thực hành vận dụng AI giải quyết vấn đề, tạo sản phẩm đơn giản."),
        ],
        source_text=src,
        notes_text="SLIDE 14 — TỔNG KẾT & DẶN DÒ (2p + 3p dự phòng toàn tiết). Click 1 hiện BTVN.",
    )

    finalize_and_save_pptx(prs, pptx_path)

    build_khbd_docx({
        "lesson_title": "Bài 8. Kiến tạo AI công bằng",
        "pptx_filename": pptx_name,
        "sgk_pages": "trang 27 – 28",
        "knowledge": [
            "Tầm quan trọng của huấn luyện AI công bằng (bảo đảm công bằng, phản ánh thực tế, xây dựng niềm tin).",
            "3 nguyên tắc thu thập dữ liệu công bằng (đại diện đa dạng, cân đối tỉ lệ, kiểm thử độc lập) và cách điều chỉnh bộ dữ liệu 1.000 ảnh.",
        ],
        "competencies": [
            "Giải thích được lí do cần huấn luyện AI tôn trọng sự đa dạng.",
            "Phân tích thiên lệch và đề xuất phương án phân bổ dữ liệu công bằng trong tình huống thực tế.",
        ],
        "qualities": [
            ("Khách quan, Công bằng & Cẩn trọng: ", "Nhận thức rõ trách nhiệm đạo đức khi thu thập và xử lí dữ liệu AI."),
        ],
        "activities": [
            {
                "heading": "1. Hoạt động 1: Khởi động (4 phút — Slide 1, 2)",
                "goal": "Gợi mở hậu quả của dữ liệu thiếu đa dạng qua ví dụ AI y tế.",
                "content": "Trả lời câu hỏi về AI chẩn đoán y tế chỉ học dữ liệu người lớn đem khám cho trẻ em (Slide 2).",
                "product": "Ý kiến miệng của HS.",
                "left_steps": [
                    ("Bước 1. Chuyển giao nhiệm vụ (1 phút — Slide 1, 2): ", "GV nêu mục tiêu (Slide 1) và câu hỏi mở (Slide 2)."),
                    ("Bước 2. Thực hiện nhiệm vụ (1 phút): ", "HS suy nghĩ cá nhân."),
                    ("Bước 3. Báo cáo (1 phút): ", "Gọi 2 HS nêu hậu quả (chẩn đoán sai, nguy hiểm cho trẻ em)."),
                    ("Bước 4. Dẫn bài (1 phút): ", "GV dẫn vào tầm quan trọng của việc kiến tạo AI công bằng."),
                ],
                "right_items": [("Chốt mở đầu (Slide 2):", "", True), ("- ", "Dữ liệu thiếu đa dạng khiến AI sai lệch nghiêm trọng với các nhóm bị bỏ sót.")],
            },
            {
                "heading": "2. Hoạt động 2: Khám phá — Tầm quan trọng & 3 Nguyên tắc dữ liệu công bằng (12 phút — Slide 3 đến Slide 5)",
                "goal": "Nêu được 3 lí do cần AI công bằng và 3 nguyên tắc thu thập dữ liệu.",
                "content": "Đọc Mục 1 & 2 trang 27 SGK (Slide 3), ghép nối 3 nguyên tắc (Slide 4) và ghi bài (Slide 5).",
                "product": "Kết quả ghép nối (1-b, 2-c, 3-a) và phần ghi vở Mục 1.",
                "left_steps": [
                    ("Bước 1. Khám phá 3 lí do (4 phút — Slide 3): ", "HS đọc nhanh mục 1 trang 27 SGK, báo cáo 3 lí do và tranh luận câu hỏi phản biện về nhóm thiểu số."),
                    ("Bước 2. Ghép nối 3 nguyên tắc (5 phút — Slide 4): ", "Cặp đôi đọc mục 2 trang 27, ghép nối nhanh 1-b, 2-c, 3-a; GV giải thích vì sao phải kiểm thử độc lập từng nhóm."),
                    ("Bước 3. Ghi bài (3 phút — Slide 5): ", "GV bấm hiện ✎ GHI BÀI trên Slide 5 cho HS chép vở."),
                ],
                "right_items": [
                    ("✎ GHI BÀI — 1. Tầm quan trọng & 3 Nguyên tắc (Slide 5):", "", True),
                    ("- 3 lí do: ", "Bảo đảm công bằng; Phản ánh thực tế; Xây dựng niềm tin."),
                    ("- 3 nguyên tắc: ", "(1) Đại diện đa dạng; (2) Cân đối tỉ lệ; (3) Kiểm thử độc lập."),
                ],
            },
            {
                "heading": "3. Hoạt động 3: Thực hành phân tích — Bài toán 1.000 ảnh điểm danh (12 phút — Slide 6 đến Slide 8)",
                "goal": "Phân tích thiên lệch và phân bổ lại bộ 1.000 ảnh điểm danh khuôn mặt cho công bằng.",
                "content": "Thảo luận nhóm 4 HS hoàn thành Phiếu học tập số 1 (SGK trang 28 / Slide 6), báo cáo (Slide 7) và ghi bài (Slide 8).",
                "product": "Phương án phân bổ 1.000 ảnh mới trong Phiếu học tập số 1.",
                "left_steps": [
                    ("Bước 1. Chuyển giao nhiệm vụ (2 phút — Slide 6): ", "GV chiếu biểu đồ đối chiếu bộ 1.000 ảnh thô vs thực tế (Slide 6), giao nhóm 4 HS hoàn thành Phiếu học tập số 1."),
                    ("Bước 2. Thực hiện nhiệm vụ (4 phút): ", "Các nhóm tính toán lại số ảnh Nam/Nữ, Đeo kính/Không kính, Trong phòng/Ngoài trời."),
                    ("Bước 3. Báo cáo, chốt (4 phút — Slide 7): ", "Gọi 2 nhóm trình bày → GV bấm hiện đáp án chuẩn trên Slide 7."),
                    ("Bước 4. Ghi bài (2 phút — Slide 8): ", "GV bấm hiện ✎ GHI BÀI Phần 3 trên Slide 8."),
                ],
                "right_items": [
                    ("Phương án phân bổ 1.000 ảnh (Slide 7 – 8):", "", True),
                    ("- ", "Giới tính: 500 Nam (50%) – 500 Nữ (50%)."),
                    ("- ", "Phụ kiện: 300 Đeo kính (30%) – 700 Không kính (70%)."),
                    ("- ", "Môi trường: 50% – 70% ảnh chụp ngoài trời đa dạng ánh sáng."),
                ],
            },
            {
                "heading": "4. Hoạt động 4: Luyện tập — Trợ lí ảo toàn quốc & Kiểm tra nhanh (9 phút — Slide 9 đến Slide 12)",
                "goal": "Đề xuất tiêu chí thu thập dữ liệu giọng nói công bằng và củng cố qua 2 câu trắc nghiệm.",
                "content": "Làm cá nhân đề xuất tiêu chí Trợ lí ảo (Slide 9 – 10) và 2 câu trắc nghiệm (Slide 11 – 12).",
                "product": "Bộ tiêu chí giọng nói và đáp án trắc nghiệm.",
                "left_steps": [
                    ("Bước 1. Giao nhiệm vụ (1 phút — Slide 9): ", "HS làm cá nhân 3 phút đề xuất tiêu chí dữ liệu âm thanh cho Trợ lí ảo AI toàn quốc."),
                    ("Bước 2. Thực hiện nhiệm vụ (3 phút): ", "HS liệt kê tiêu chí vào vở."),
                    ("Bước 3. Báo cáo & Chốt (2 phút — Slide 10): ", "Gọi 2 HS trình bày → GV bấm hiện 3 thẻ chốt trên Slide 10."),
                    ("Bước 4. Kiểm tra nhanh (3 phút — Slide 11, 12): ", "HS chọn đáp án Câu 1, Câu 2 → GV bấm hiện đáp án."),
                ],
                "right_items": [
                    ("Chốt Luyện tập (Slide 10 – 12):", "", True),
                    ("- ", "Đủ giọng 3 miền, mọi lứa tuổi, giới tính, đặc điểm giọng và đa dạng môi trường âm thanh."),
                    ("- ", "Trắc nghiệm: Câu 1: B   |   Câu 2: B"),
                ],
            },
            {
                "heading": "5. Hoạt động 5: Vận dụng mở rộng & Dặn dò (5 phút — Slide 13, 14)",
                "goal": "Mở rộng tư duy xử lí các nhóm đặc thù trong thực tiễn và giao nhiệm vụ về nhà.",
                "content": "Thảo luận nhanh tình huống mở rộng (Slide 13) và chốt thông điệp, BTVN (Slide 14).",
                "product": "Ý kiến xử lí nhóm đặc thù và nhiệm vụ về nhà.",
                "left_steps": [
                    ("Bước 1. Thảo luận mở rộng (3 phút — Slide 13): ", "GV nêu tình huống HS có vết bớt/đổi kiểu tóc → gọi 1 – 2 HS đề xuất hướng điều chỉnh và giải pháp dự phòng."),
                    ("Bước 2. Tổng kết & Dặn dò (2 phút — Slide 14): ", "GV chốt thông điệp bài học và dặn hoàn thiện bài đề xuất, đọc trước Bài 9."),
                ],
                "right_items": [
                    ("Thông điệp bài học (Slide 14):", "", True),
                    ("- ", "“Tôn trọng sự đa dạng phải được đặt lên hàng đầu ngay từ dữ liệu đầu tiên!”"),
                ],
            },
        ],
        "time_note": "Tổng thời gian giảng dạy 42 phút (4 + 12 + 12 + 9 + 5), dự phòng 3 phút — bảo đảm gọn gàng trong 1 tiết 45 phút.",
        "worksheet_title": "PHỤ LỤC: PHIẾU HỌC TẬP SỐ 1 (DÙNG CHO HOẠT ĐỘNG 3 — 4 PHÚT)",
        "worksheet_rows": [
            ("Nhóm: ............................   Lớp: 9....", "Bài toán: Phân bổ lại 1.000 ảnh điểm danh AI"),
            ("1. Điểm thiên lệch của bộ dữ liệu thô & sự cố dự đoán:", ".....................................................................\n....................................................................."),
            ("2. Phương án phân bổ lại 1.000 ảnh mới:\n- Nam / Nữ:\n- Đeo kính / Không kính:\n- Trong phòng / Ngoài trời:", "Nam: ........ ảnh  |  Nữ: ........ ảnh\nĐeo kính: ........ ảnh  |  Không kính: ........ ảnh\nNgoài trời: ........ % (đa dạng ánh sáng)"),
        ],
    }, docx_path)
    return docx_path, pptx_path


if __name__ == "__main__":
    make_diagrams_6_7_8()
    for label, fn in [("Bai 6", build_bai_06), ("Bai 7", build_bai_07), ("Bai 8", build_bai_08)]:
        d, p = fn()
        print(f"{label} -> {audit_pair(d, p)}")
