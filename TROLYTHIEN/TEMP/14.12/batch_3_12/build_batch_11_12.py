# -*- coding: utf-8 -*-
"""
Tao hinh minh hoa vector 300 DPI + dung dong bo PPTX (14 slide co hieu ung Fade + Notes)
va KHBD (.docx) cho Dot 4: Bai 11, Bai 12 — Giao duc Tri tue nhan tao 9 (1 tiet/bai).
"""
import os
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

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


def _draw_box(ax, x, y, w, h, title, sub="", fc="#EFF6FF", ec="#0284C7", tc="#1E3A8A", tsize=10, ssize=8.8):
    box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.06",
                         facecolor=fc, edgecolor=ec, linewidth=2)
    ax.add_patch(box)
    if sub:
        ax.text(x + w / 2, y + h * 0.64, title, ha="center", va="center", fontsize=tsize, fontweight="bold", color=tc)
        ax.text(x + w / 2, y + h * 0.28, sub, ha="center", va="center", fontsize=ssize, color="#334155")
    else:
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center", fontsize=tsize, fontweight="bold", color=tc)


def make_diagrams_11_12():
    # 1. Bai 11 - 3 giai doan con nguoi dan dat AI
    fig, ax = plt.subplots(figsize=(10.5, 2.5), dpi=220)
    ax.set_xlim(0, 10.5); ax.set_ylim(0, 2.5); ax.axis("off")
    s11 = [
        ("1. THIẾT KẾ & KHỞI TẠO", "Xác định mục tiêu, làm sạch,\ngán nhãn dữ liệu & viết thuật toán", "#EFF6FF", "#0284C7"),
        ("2. VẬN HÀNH & KIỂM SOÁT", "Đặt câu lệnh (prompt), định hướng\nvà thẩm định kết quả cuối cùng", "#FFF7ED", "#EA580C"),
        ("3. PHÁT TRIỂN & HOÀN THIỆN", "Thiết lập đạo đức, phát hiện lỗi\nvà phản hồi để AI tiến bộ liên tục", "#F0FDF4", "#15803D"),
    ]
    for i, (t, s, fc, ec) in enumerate(s11):
        x = 0.20 + i * 3.42
        _draw_box(ax, x, 0.36, 3.15, 1.78, t, s, fc=fc, ec=ec, tc=ec, tsize=9.8, ssize=8.6)
        if i < 2:
            ax.annotate("", xy=(x + 3.40, 1.25), xytext=(x + 3.18, 1.25),
                        arrowprops=dict(arrowstyle="->", color="#1E3A8A", lw=2.3))
    fig.savefig(os.path.join(ASSET_DIR, "ill_b11_01_3stages.png"), bbox_inches="tight", facecolor="white")
    plt.close(fig)

    # 2. Bai 11 - Thung rac thong minh AI (tinh huong SGK 37-38)
    fig, ax = plt.subplots(figsize=(10.5, 2.5), dpi=220)
    ax.set_xlim(0, 10.5); ax.set_ylim(0, 2.5); ax.axis("off")
    b11 = [
        ("KHỞI TẠO BAN ĐẦU", "Gắn camera & cài AI\nnhận diện phân loại rác", "#EFF6FF", "#0284C7"),
        ("LỖI TUẦN THỬ NGHIỆM 1", "Hộp xốp dính nước sốt\nbị nhận nhầm chất liệu", "#FEF2F2", "#B91C1C"),
        ("TINH CHỈNH & KIỂM SOÁT", "Nạp thêm dữ liệu, đặt ngưỡng\ncảnh báo HS tự kiểm tra", "#F0FDF4", "#15803D"),
    ]
    for i, (t, s, fc, ec) in enumerate(b11):
        x = 0.25 + i * 3.40
        _draw_box(ax, x, 0.36, 3.10, 1.78, t, s, fc=fc, ec=ec, tc=ec, tsize=9.8, ssize=8.8)
        if i < 2:
            ax.annotate("", xy=(x + 3.36, 1.25), xytext=(x + 3.14, 1.25),
                        arrowprops=dict(arrowstyle="->", color="#1E3A8A", lw=2.3))
    fig.savefig(os.path.join(ASSET_DIR, "ill_b11_02_smart_bin.png"), bbox_inches="tight", facecolor="white")
    plt.close(fig)

    # 3. Bai 12 - Bieu do kiem thu 10 mau rac (9 dung, 1 sai mau so 5 = 90%)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 2.65), dpi=220, gridspec_kw={"width_ratios": [1.35, 1]})
    ax1.axis("off")
    cols = ["Mẫu", "Nhãn thực tế", "AI nhận diện", "Kết quả"]
    rows = [
        ["1 – 4", "Nhựa / Giấy / Lon", "Trùng khớp", "Đúng (4)"],
        ["5", "Chai nhựa (bị bẹp)", "Rác khác (!)", "SAI (1)"],
        ["6 – 10", "Nhựa / Giấy / Lon", "Trùng khớp", "Đúng (5)"],
    ]
    tbl = ax1.table(cellText=rows, colLabels=cols, cellLoc="center", loc="center")
    tbl.auto_set_font_size(False); tbl.set_fontsize(9.5); tbl.scale(1.0, 1.7)
    for (r, c), cell in tbl.get_celld().items():
        cell.set_edgecolor("#94A3B8")
        if r == 0:
            cell.set_facecolor("#1E3A8A"); cell.set_text_props(color="white", fontweight="bold")
        elif r == 2:
            cell.set_facecolor("#FEF2F2"); cell.set_text_props(color="#B91C1C", fontweight="bold")
        else:
            cell.set_facecolor("#F0FDF4")
    ax1.set_title("TÓM TẮT 10 MẪU KIỂM THỬ (SGK TRANG 40–41)", fontsize=10, fontweight="bold", color="#1E3A8A", pad=6)

    ax2.bar(["Đúng (9)", "Sai (1)"], [90, 10], color=["#15803D", "#DC2626"], width=0.5)
    ax2.set_ylim(0, 110); ax2.set_ylabel("Tỉ lệ (%)", fontsize=9.5, fontweight="bold", color="#1E3A8A")
    ax2.set_title("ĐỘ CHÍNH XÁC = 9 / 10 = 90%", fontsize=10.5, fontweight="bold", color="#15803D", pad=6)
    ax2.grid(axis="y", linestyle="--", alpha=0.4)
    ax2.spines["top"].set_visible(False); ax2.spines["right"].set_visible(False)
    ax2.text(0, 93, "90%", ha="center", fontweight="bold", fontsize=11, color="#15803D")
    ax2.text(1, 13, "10%", ha="center", fontweight="bold", fontsize=11, color="#DC2626")
    fig.tight_layout()
    fig.savefig(os.path.join(ASSET_DIR, "ill_b12_01_eval_10.png"), bbox_inches="tight", facecolor="white")
    plt.close(fig)

    # 4. Bai 12 - Danh gia & Cai tien Chatbot (Du an Tro li KHTN 9)
    fig, ax = plt.subplots(figsize=(10.5, 2.5), dpi=220)
    ax.set_xlim(0, 10.5); ax.set_ylim(0, 2.5); ax.axis("off")
    c12 = [
        ("3 DẠNG CÂU HỎI THỬ", "Kiến thức • Diễn đạt lại\n• Câu hỏi bẫy (soi ảo giác)", "#EFF6FF", "#0284C7"),
        ("2 TIÊU CHÍ ĐÁNH GIÁ", "Tính chính xác (đúng KH)\n& Tính phù hợp (lịch sự)", "#FFF7ED", "#EA580C"),
        ("3 GIẢI PHÁP CẢI TIẾN", "Prompt hướng dẫn • Nguồn\nSGK chuẩn • Kiểm duyệt", "#F0FDF4", "#15803D"),
    ]
    for i, (t, s, fc, ec) in enumerate(c12):
        x = 0.25 + i * 3.40
        _draw_box(ax, x, 0.36, 3.10, 1.78, t, s, fc=fc, ec=ec, tc=ec, tsize=10, ssize=8.8)
        if i < 2:
            ax.annotate("", xy=(x + 3.36, 1.25), xytext=(x + 3.14, 1.25),
                        arrowprops=dict(arrowstyle="->", color="#1E3A8A", lw=2.3))
    fig.savefig(os.path.join(ASSET_DIR, "ill_b12_02_chatbot_eval.png"), bbox_inches="tight", facecolor="white")
    plt.close(fig)


# =============================================================================
# BÀI 11: CON NGƯỜI DẪN DẮT AI (SGK trang 36 - 38)
# =============================================================================
def build_bai_11():
    pptx_name = "AI09.11_Bai11_Con_nguoi_dan_dat_AI_1Tiet.pptx"
    docx_name = "AI09.11_Bai11_Con_nguoi_dan_dat_AI_KHBD_1Tiet.docx"
    pptx_path, docx_path = os.path.join(OUT_DIR, pptx_name), os.path.join(OUT_DIR, docx_name)
    img1 = os.path.join(ASSET_DIR, "ill_b11_01_3stages.png")
    img2 = os.path.join(ASSET_DIR, "ill_b11_02_smart_bin.png")

    prs = new_prs()
    src = "SGK Giáo dục Trí tuệ nhân tạo 9, trang 36 – 38"

    build_cover_slide(
        prs,
        title="BÀI 11. CON NGƯỜI DẪN DẮT AI",
        subtitle="3 Giai đoạn dẫn dắt • Tình huống Thùng rác AI • Vai trò quyết định của con người",
        objectives=[
            "Trình bày vai trò đồng sáng tạo và dẫn dắt của con người trong 3 giai đoạn của AI.",
            "Phân tích được sự can thiệp của con người qua tình huống “Thùng rác thông minh AI”.",
            "Giải thích vì sao con người luôn giữ vai trò kiểm soát cuối cùng và vận dụng khi dùng AI học tập.",
        ],
        source_text=src,
        notes_text="SLIDE 1 — MỞ ĐẦU (1p): Giới thiệu Bài 11 và 3 mục tiêu cốt lõi. Tổng 42p dạy + 3p dự phòng.",
        accent=NAVY,
    )

    build_prompt_hint_slide(
        prs,
        badge="HOẠT ĐỘNG 1 • KHỞI ĐỘNG (3 PHÚT)",
        title="Con người có bị AI thay thế hoàn toàn hay là người cầm lái?",
        slide_num=2,
        prompt_label="CÂU HỎI KHỞI ĐỘNG (1 PHÚT — QUAN SÁT TRANG 36 SGK):",
        prompt_text="Nếu không có con người cung cấp mục tiêu, dữ liệu đầu vào và câu lệnh, AI có thể tự sinh ra giải pháp đúng đắn không? Con người đóng vai trò gì khi làm việc cùng AI?",
        hint_title="ĐỊNH HƯỚNG BÀI HỌC:",
        hint_items=[
            "AI không tự nhiên xuất hiện hay tự định hướng phát triển — con người là người khởi tạo và dẫn dắt!",
            "Bài học hôm nay giúp em phân tích rõ 3 giai đoạn con người làm chủ mọi hệ thống AI.",
        ],
        badge_bg=BLUE, source_text="Mở đầu Bài 11, SGK trang 36",
        notes_text="SLIDE 2 — KHỞI ĐỘNG (3p): Gọi 2 HS phát biểu nhanh → Click 1 hiện định hướng → Vào Hoạt động 2.",
    )

    build_image_task_slide(
        prs,
        badge="HOẠT ĐỘNG 2 • KHÁM PHÁ 1 (9 PHÚT)",
        title="Ba giai đoạn con người dẫn dắt hệ thống AI",
        slide_num=3,
        img_path=img1,
        img_caption="Thiết kế & Khởi tạo   ➜   Vận hành & Kiểm soát   ➜   Phát triển & Hoàn thiện",
        task_title="TÌM HIỂU LÍ THUYẾT CỐT LÕI (3 PHÚT — SGK TRANG 37):",
        task_lines=[
            "• Giai đoạn 1 (Thiết kế & khởi tạo): Xác định mục tiêu, thu thập – làm sạch – gán nhãn dữ liệu, viết thuật toán.",
            "• Giai đoạn 2 (Vận hành & kiểm soát): Đặt câu lệnh, thẩm định kết quả cuối.   • Giai đoạn 3 (Hoàn thiện): Đặt đạo đức, sửa lỗi, phản hồi liên tục.",
        ],
        badge_bg=NAVY, task_bg=BLUE_BG, task_acc=BLUE,
        source_text="SGK trang 37",
        notes_text="SLIDE 3 — GIỚI THIỆU 3 GIAI ĐOẠN (4p). Click 1 hiện sơ đồ 3 giai đoạn; Click 2 hiện tóm tắt cốt lõi.",
    )

    build_image_task_slide(
        prs,
        badge="HOẠT ĐỘNG 2 • PHÂN TÍCH TÌNH HUỐNG (10 PHÚT)",
        title="Tình huống: “Thùng rác thông minh tích hợp Thị giác máy tính AI”",
        slide_num=4,
        img_path=img2,
        img_caption="Tuần thử nghiệm 1: AI nhầm hộp xốp dính nước sốt → Con người bổ sung dữ liệu & quy tắc ngưỡng!",
        task_title="THẢO LUẬN NHÓM 4 HS (4 PHÚT — PHIẾU HỌC TẬP SỐ 1, SGK TRANG 37 – 38):",
        task_lines=[
            "1. Chỉ ra hành động của con người ở Giai đoạn Thiết kế & khởi tạo và Giai đoạn Vận hành & kiểm soát.",
            "2. Hành động nạp thêm dữ liệu & đặt ngưỡng an toàn ở tuần thử nghiệm 1 thuộc giai đoạn nào? Nếu không can thiệp sẽ ra sao?",
        ],
        badge_bg=NAVY, task_bg=ORANGE_BG, task_acc=ORANGE_BRIGHT,
        source_text="Tình huống Thùng rác thông minh, SGK trang 37 – 38",
        notes_text="SLIDE 4 — THẢO LUẬN NHÓM (6p: 2p giao + 4p nhóm làm Phiếu học tập số 1). Lưu ý HS hay nhầm việc nạp thêm dữ liệu ở tuần 1 là thiết kế ban đầu thay vì Phát triển & hoàn thiện.",
    )

    build_three_cards_slide(
        prs,
        badge="HOẠT ĐỘNG 2 • CHỐT TÌNH HUỐNG (3 PHÚT)",
        title="Vai trò dẫn dắt của con người trong dự án “Thùng rác thông minh”",
        slide_num=5,
        cards=[
            ("1. THIẾT KẾ & KHỞI TẠO", "Gắn camera, cài đặt mô hình AI nhận diện vật thể để phân loại rác ban đầu.", BLUE_BG, BLUE),
            ("2. PHÁT TRIỂN & HOÀN THIỆN", "Phát hiện lỗi nhầm hộp xốp dính nước sốt ở tuần 1 → Nạp thêm dữ liệu và đặt quy tắc ngưỡng chắc chắn.", GREEN_BG, GREEN),
            ("3. VẬN HÀNH & KIỂM SOÁT", "Khi AI không chắc chắn, chuyển thùng xám và bật cảnh báo để học sinh tự kiểm tra lại.", ORANGE_BG, ORANGE_BRIGHT),
        ],
        bottom_lead="Ý NGHĨA CỐT LÕI: ",
        bottom_body="AI không thể tự thông minh lên nếu thiếu sự giám sát, phát hiện lỗi và tinh chỉnh liên tục của con người!",
        source_text="SGK trang 37 – 38",
        notes_text="SLIDE 5 — CHỐT TÌNH HUỐNG (3p): Gọi 1–2 nhóm trình bày → Click 1, 2, 3, 4 chốt.",
    )

    build_ghibai_rows_slide(
        prs,
        badge="✎ GHI BÀI • NỘI DUNG TRỌNG TÂM (3 PHÚT)",
        title="Ba vai trò dẫn dắt của con người đối với hệ thống AI",
        slide_num=6,
        rows=[
            ("1. Thiết kế và khởi tạo AI: ", "Xác định mục tiêu, thu thập – làm sạch – gán nhãn dữ liệu và xây dựng thuật toán.", BLUE_BG, BLUE),
            ("2. Vận hành và kiểm soát AI: ", "Đưa ra câu lệnh (prompt), điều hướng ngữ cảnh và là người thẩm định kết quả cuối cùng.", ORANGE_BG, ORANGE_BRIGHT),
            ("3. Phát triển và hoàn thiện AI: ", "Thiết lập nguyên tắc đạo đức, phát hiện sai sót và phản hồi để AI học tập, tiến bộ liên tục.", GREEN_BG, GREEN),
        ],
        source_text="SGK trang 37 – 38",
        notes_text="SLIDE 6 — ✎ GHI BÀI (3p): Click 1, 2, 3 hiện 3 vai trò chính để HS ghi vở.",
    )

    build_prompt_hint_slide(
        prs,
        badge="HOẠT ĐỘNG 3 • LUYỆN TẬP (10 PHÚT)",
        title="Phân tích vai trò kiểm soát của con người (SGK trang 38)",
        slide_num=7,
        prompt_label="THẢO LUẬN CẶP ĐÔI (3 PHÚT — LUYỆN TẬP TRANG 38 SGK):",
        prompt_text="Câu 1: Khi thử nghiệm ô tô tự lái trên đường phố, vì sao bắt buộc vẫn phải có tài xế là con người ngồi sau vô lăng?\nCâu 2: Nhận xét ý kiến: “Tương lai AI rất thông minh nên không cần bác sĩ, kĩ sư hay thầy cô giáo nữa.”",
        hint_title="GỢI Ý TƯ DUY:",
        hint_items=[
            "Câu 1: Nghĩ về các tình huống bất ngờ ngoài dữ liệu huấn luyện (mưa bão, vật cản lạ) và trách nhiệm pháp lí.",
            "Câu 2: Nghĩ về sự thấu cảm, y đức, truyền cảm hứng, sáng tạo và khả năng chịu trách nhiệm trước pháp luật.",
        ],
        badge_bg=ORANGE_BRIGHT, source_text="Phần Luyện tập, SGK trang 38",
        notes_text="SLIDE 7 — GIAO BÀI LUYỆN TẬP (4p: 1p giao + 3p cặp đôi). Click 1 hiện gợi ý.",
    )

    build_two_cols_conclusion_slide(
        prs,
        badge="HOẠT ĐỘNG 3 • CHỐT ĐÁP ÁN LUYỆN TẬP (3 PHÚT)",
        title="Đáp án chuẩn: Vì sao con người luôn là người cầm lái?",
        slide_num=8,
        left_title="CÂU 1 — Ô TÔ TỰ LÁI CẦN TÀI XẾ NGƯỜI",
        left_items=[
            "AI có thể gặp tình huống bất ngờ ngoài dữ liệu (thời tiết xấu, sự cố giao thông).",
            "Tài xế con người kiểm soát, xử lí kịp thời để bảo đảm an toàn tính mạng.",
            "AI không thể tự chịu trách nhiệm trước pháp luật nếu xảy ra tai nạn.",
        ],
        right_title="CÂU 2 — PHẢN BIỆN Ý KIẾN THAY THẾ NGHỀ",
        right_items=[
            "Ý kiến đó là SAI — AI chỉ là công cụ hỗ trợ đắc lực.",
            "Bác sĩ, thầy cô, kĩ sư có sự thấu cảm, đạo đức nghề nghiệp và sáng tạo.",
            "Con người là chủ thể chịu trách nhiệm cuối cùng trước xã hội.",
        ],
        concl_lead="CHỐT LẠI: ",
        concl_body="Công nghệ càng thông minh, vai trò giám sát an toàn và chịu trách nhiệm đạo đức của con người càng quan trọng!",
        badge_bg=ORANGE_BRIGHT, l_bg=BLUE_BG, l_acc=BLUE, r_bg=GREEN_BG, r_acc=GREEN,
        source_text="SGK trang 38",
        notes_text="SLIDE 8 — CHỐT LUYỆN TẬP (3p): Gọi 2 cặp báo cáo → Click 1, 2, 3 chốt.",
    )

    build_mcq_slide(
        prs,
        badge="HOẠT ĐỘNG 3 • KIỂM TRA NHANH (CÂU 1/2)",
        title="Câu 1: Phân biệt 3 giai đoạn con người dẫn dắt AI",
        slide_num=9,
        question="Việc đội kĩ thuật nạp thêm ảnh hộp xốp dính nước sốt sau tuần thử nghiệm 1 để sửa lỗi thùng rác AI thuộc giai đoạn nào?",
        options=[
            ("A.", "Giai đoạn Thiết kế và khởi tạo ban đầu."),
            ("B.", "Giai đoạn Phát triển và hoàn thiện AI."),
            ("C.", "Giai đoạn Tắt nguồn và ngưng sử dụng AI."),
            ("D.", "Không thuộc vai trò nào của con người."),
        ],
        ans_letter="B",
        ans_explain="Phát hiện sai sót trong thử nghiệm rồi bổ sung dữ liệu, đặt ngưỡng an toàn thuộc giai đoạn Phát triển & hoàn thiện.",
        source_text="Câu hỏi củng cố Bài 11",
        notes_text="SLIDE 9 — CÂU 1 (1,5p): HS chọn nhanh → Click 1 hiện Đáp án B.",
    )

    build_mcq_slide(
        prs,
        badge="HOẠT ĐỘNG 3 • KIỂM TRA NHANH (CÂU 2/2)",
        title="Câu 2: Nhận diện hành vi “dẫn dắt AI” vs. “bị AI dẫn dắt”",
        slide_num=10,
        question="Hành động nào sau đây thể hiện học sinh đang BỊ AI dẫn dắt thụ động thay vì làm chủ công cụ?",
        options=[
            ("A.", "Đặt câu lệnh rõ ngữ cảnh rồi đối chiếu câu trả lời với SGK."),
            ("B.", "Phản hồi yêu cầu AI giải thích lại phần chưa rõ ràng."),
            ("C.", "Chép nguyên văn toàn bộ câu trả lời của AI vào bài nộp mà không đọc kiểm tra."),
            ("D.", "Dùng AI gợi ý từ vựng rồi tự viết lại đoạn văn theo ý mình."),
        ],
        ans_letter="C",
        ans_explain="Chép nguyên văn không kiểm tra là lệ thuộc thụ động, đánh mất vai trò thẩm định và dẫn dắt của con người.",
        source_text="Câu hỏi củng cố Bài 11",
        notes_text="SLIDE 10 — CÂU 2 (1,5p): HS chọn nhanh → Click 1 hiện Đáp án C.",
    )

    build_vandung_slide(
        prs,
        badge="HOẠT ĐỘNG 4 • VẬN DỤNG (6 PHÚT)",
        title="Thực hành làm “người dẫn dắt” một công cụ AI trong học tập",
        slide_num=11,
        task_label="NHIỆM VỤ CÁ NHÂN (Phác thảo 2 phút tại lớp, hoàn thiện vào vở ở nhà):",
        task_text="Chọn 1 công cụ AI em biết (ChatGPT, Gemini, dịch thuật, vẽ tranh...) và mô tả cách em dẫn dắt nó theo 3 bước: (1) Đặt Prompt; (2) Thẩm định kết quả; (3) Phản hồi cải thiện.",
        left_title="VÍ DỤ DẪN DẮT CHATBOT HỌC TẬP",
        left_items=[
            "Bước 1 (Prompt): Nêu rõ môn học, lớp 9, yêu cầu giải thích dễ hiểu.",
            "Bước 2 (Thẩm định): Đối chiếu công thức, mốc sự kiện với SGK.",
            "Bước 3 (Phản hồi): Nếu AI trả lời thiếu hoặc sai, chỉ rõ chỗ sai để AI sửa.",
        ],
        right_title="TIÊU CHÍ “NGƯỜI CẦM LÁI”",
        right_items=[
            "Chủ động ra đề bài và đặt giới hạn rõ ràng cho AI.",
            "Luôn kiểm chứng thông tin trước khi sử dụng.",
            "Không sao chép nguyên văn mà biến thành hiểu biết của bản thân.",
        ],
        source_text="Hoạt động Vận dụng, KHBD Bài 11",
        notes_text="SLIDE 11 — VẬN DỤNG (4p: 1p giao + 2p phác thảo + 1p gọi 1–2 HS chia sẻ). Click 1, 2 hiện ví dụ & tiêu chí.",
    )

    build_ghibai_two_boxes_slide(
        prs,
        badge="CỦNG CỐ NHANH • GHI NHỚ BÀI 11",
        title="Tóm tắt nhanh 3 bước dẫn dắt AI hằng ngày của học sinh",
        slide_num=12,
        box1_title="QUY TẮC 3 BƯỚC KHI DÙNG MỌI CÔNG CỤ AI",
        box1_items=[
            ("1. Ra lệnh rõ (Prompt): ", "Cung cấp đúng mục tiêu, đối tượng, ngữ cảnh học tập."),
            ("2. Thẩm định kĩ: ", "Kiểm chứng lại tính chính xác và độ phù hợp theo SGK."),
            ("3. Phản hồi & Tinh chỉnh: ", "Yêu cầu AI sửa lỗi hoặc bổ sung góc nhìn còn thiếu."),
        ],
        box2_title="PHẨM CHẤT CỦA NGƯỜI CHỦ CÔNG NGHỆ",
        box2_items=[
            ("• Cẩn trọng, trách nhiệm & chủ động: ", "Không ỷ lại vào máy móc; luôn giữ tư duy độc lập."),
        ],
        source_text="SGK trang 37 – 38",
        notes_text="SLIDE 12 — CỦNG CỐ NHANH (1p): Click 1, 2 khắc sâu 3 bước thực hành dẫn dắt AI.",
    )

    build_three_cards_slide(
        prs,
        badge="MỞ RỘNG • GÓC NHÌN ĐẠO ĐỨC",
        title="Ba điều AI KHÔNG BAO GIỜ thay thế được con người",
        slide_num=13,
        cards=[
            ("1. TRÁCH NHIỆM PHÁP LÍ", "Máy móc không thể đứng trước pháp luật chịu trách nhiệm — con người luôn là chủ thể pháp lí.", BLUE_BG, BLUE),
            ("2. LÒNG TRẮC ẨN & Y ĐỨC", "Sự sẻ chia chân thành giữa bác sĩ – bệnh nhân, thầy cô – học trò đến từ trái tim con người.", GREEN_BG, GREEN),
            ("3. SÁNG TẠO & ĐỊNH HƯỚNG", "Con người đặt ra mục tiêu, giá trị đạo đức và ý nghĩa nhân văn cho mọi phát minh công nghệ.", ORANGE_BG, ORANGE_BRIGHT),
        ],
        source_text="SGK trang 38",
        notes_text="SLIDE 13 — MỞ RỘNG (1p): Click 1, 2, 3 nhấn mạnh giá trị con người trước khi tổng kết.",
    )

    build_summary_hw_slide(
        prs,
        message_text="“AI là người bạn đồng hành mạnh mẽ, nhưng con người luôn là người cầm lái!\nLàm chủ AI bằng trí tuệ, sự cẩn trọng và trách nhiệm.”",
        hw_items=[
            ("1. Hoàn thiện bài Vận dụng: ", "Viết đầy đủ 3 bước dẫn dắt một công cụ AI học tập vào vở bài tập."),
            ("2. Ôn tập kiến thức: ", "Ghi nhớ 3 vai trò dẫn dắt của con người (Khởi tạo – Vận hành – Hoàn thiện)."),
            ("3. Chuẩn bị bài mới: ", "Đọc trước Bài 12: Đánh giá và cải tiến sản phẩm AI (SGK trang 40 – 43)."),
        ],
        source_text=src,
        notes_text="SLIDE 14 — TỔNG KẾT & DẶN DÒ (2p + 3p dự phòng toàn tiết). Click 1 hiện BTVN.",
    )

    finalize_and_save_pptx(prs, pptx_path)

    build_khbd_docx({
        "lesson_title": "Bài 11. Con người dẫn dắt AI",
        "pptx_filename": pptx_name,
        "sgk_pages": "trang 36 – 38",
        "knowledge": [
            "Vai trò đồng sáng tạo và dẫn dắt của con người trong 3 giai đoạn: Thiết kế & khởi tạo; Vận hành & kiểm soát; Phát triển & hoàn thiện AI.",
            "Phân tích vai trò con người qua tình huống “Thùng rác thông minh AI” và ô tô tự lái.",
        ],
        "competencies": [
            "Trình bày được vai trò con người là người dẫn dắt hệ thống AI và đề xuất quy trình 3 bước sử dụng AI có trách nhiệm trong học tập.",
        ],
        "qualities": [
            ("Trách nhiệm & Cẩn trọng: ", "Chủ động thẩm định, kiểm soát kết quả AI; không ỷ lại hay phụ thuộc thụ động vào công cụ AI."),
        ],
        "activities": [
            {
                "heading": "1. Hoạt động 1: Khởi động (4 phút — Slide 1, 2)",
                "goal": "Nhận biết vai trò chủ đạo của con người trong tương tác với AI.",
                "content": "Quan sát tranh trang 36 SGK và trả lời câu hỏi gợi mở (Slide 2).",
                "product": "Ý kiến miệng của HS.",
                "left_steps": [
                    ("Bước 1. Chuyển giao nhiệm vụ (1 phút — Slide 1, 2): ", "GV nêu mục tiêu (Slide 1) và câu hỏi (Slide 2): Không có con người cấp mục tiêu và dữ liệu, AI có tự giải quyết vấn đề được không?"),
                    ("Bước 2. Thực hiện nhiệm vụ (1 phút): ", "HS suy nghĩ cá nhân."),
                    ("Bước 3. Báo cáo (1 phút): ", "Gọi 2 HS phát biểu nhanh."),
                    ("Bước 4. Dẫn bài (1 phút): ", "GV chốt con người là người cầm lái và dẫn vào 3 giai đoạn dẫn dắt AI."),
                ],
                "right_items": [("Chốt mở đầu (Slide 2):", "", True), ("- ", "AI là công cụ mạnh mẽ, con người là người khởi tạo và định hướng.")],
            },
            {
                "heading": "2. Hoạt động 2: Khám phá — 3 giai đoạn dẫn dắt AI & Tình huống “Thùng rác thông minh” (18 phút — Slide 3 đến Slide 6)",
                "goal": "Phân tích rõ 3 vai trò dẫn dắt của con người thông qua dự án Thùng rác thông minh.",
                "content": "Tìm hiểu 3 giai đoạn (Slide 3), thảo luận nhóm Phiếu học tập số 1 (Slide 4), chốt tình huống (Slide 5) và ghi bài (Slide 6).",
                "product": "Phiếu học tập số 1 và phần ghi vở 3 vai trò của con người.",
                "left_steps": [
                    ("Bước 1. Cung cấp khung 3 giai đoạn (4 phút — Slide 3): ", "GV giới thiệu nhanh 3 giai đoạn (Thiết kế & khởi tạo; Vận hành & kiểm soát; Phát triển & hoàn thiện) theo trang 37 SGK."),
                    ("Bước 2. Thảo luận nhóm tình huống (6 phút — Slide 4): ", "Nhóm 4 HS đọc tình huống Thùng rác thông minh (trang 37 – 38 SGK) hoàn thành Phiếu học tập số 1."),
                    ("Bước 3. Báo cáo & Chốt (5 phút — Slide 5): ", "Đại diện nhóm trình bày; GV làm rõ việc nạp thêm dữ liệu ở tuần thử nghiệm 1 thuộc giai đoạn Phát triển & hoàn thiện."),
                    ("Bước 4. Ghi bài (3 phút — Slide 6): ", "GV bấm hiện ✎ GHI BÀI trên Slide 6 cho HS chép vở."),
                ],
                "right_items": [
                    ("✎ GHI BÀI — 3 vai trò dẫn dắt AI (Slide 6):", "", True),
                    ("- 1. Thiết kế & khởi tạo: ", "Xác định mục tiêu, làm sạch – gán nhãn dữ liệu, viết thuật toán."),
                    ("- 2. Vận hành & kiểm soát: ", "Đặt câu lệnh, thẩm định kết quả cuối."),
                    ("- 3. Phát triển & hoàn thiện: ", "Đặt đạo đức, sửa lỗi, phản hồi liên tục."),
                ],
            },
            {
                "heading": "3. Hoạt động 3: Luyện tập — Ô tô tự lái & Kiểm tra nhanh (12 phút — Slide 7 đến Slide 10)",
                "goal": "Giải thích vai trò kiểm soát cuối cùng của con người và phản biện quan điểm AI thay thế hoàn toàn nghề nghiệp.",
                "content": "Thảo luận cặp đôi 2 câu Luyện tập trang 38 (Slide 7 – 8) và 2 câu trắc nghiệm nhanh (Slide 9 – 10).",
                "product": "Lời giải 2 câu luyện tập và đáp án trắc nghiệm.",
                "left_steps": [
                    ("Bước 1. Giao nhiệm vụ (1 phút — Slide 7): ", "Cặp đôi thảo luận 3 phút 2 câu hỏi trang 38 (ô tô tự lái cần tài xế; phản biện thay thế bác sĩ/thầy cô/kĩ sư)."),
                    ("Bước 2. Thực hiện nhiệm vụ (3 phút): ", "HS trao đổi cặp đôi; GV gợi ý khía cạnh cảm xúc, đạo đức và trách nhiệm pháp lí."),
                    ("Bước 3. Báo cáo & Chốt (5 phút — Slide 8): ", "Gọi 2 cặp trình bày → GV bấm chốt đáp án trên Slide 8."),
                    ("Bước 4. Kiểm tra nhanh (3 phút — Slide 9, 10): ", "HS chọn đáp án Câu 1, Câu 2 → GV bấm hiện đáp án."),
                ],
                "right_items": [
                    ("Chốt Luyện tập (Slide 8 – 10):", "", True),
                    ("- ", "Tài xế người xử lí tình huống bất ngờ và chịu trách nhiệm pháp lí."),
                    ("- ", "Trắc nghiệm: Câu 1: B   |   Câu 2: C"),
                ],
            },
            {
                "heading": "4. Hoạt động 4: Vận dụng, Củng cố & Dặn dò (8 phút — Slide 11 đến Slide 14)",
                "goal": "Đề xuất 3 bước dẫn dắt một công cụ AI học tập cụ thể và khắc sâu thông điệp bài học.",
                "content": "Phác thảo quy trình 3 bước dẫn dắt AI (Slide 11), củng cố nhanh (Slide 12 – 13) và giao BTVN (Slide 14).",
                "product": "Khung 3 bước dẫn dắt AI trong vở.",
                "left_steps": [
                    ("Bước 1. Vận dụng (4 phút — Slide 11): ", "HS chọn 1 công cụ AI học tập, phác thảo 3 bước (Prompt – Thẩm định – Phản hồi) trong 2 phút; gọi 1 – 2 HS chia sẻ."),
                    ("Bước 2. Củng cố & Mở rộng (2 phút — Slide 12, 13): ", "GV tóm tắt 3 bước thực hành và 3 điều AI không thể thay thế con người."),
                    ("Bước 3. Tổng kết & Dặn dò (2 phút — Slide 14): ", "GV chốt thông điệp và giao hoàn thiện bài viết, đọc trước Bài 12."),
                ],
                "right_items": [("Thông điệp (Slide 14):", "", True), ("- ", "“AI là người bạn đồng hành mạnh mẽ, nhưng con người luôn là người cầm lái!”")],
            },
        ],
        "time_note": "Tổng thời gian giảng dạy 42 phút (4 + 18 + 12 + 8), dự phòng 3 phút — vừa khít 1 tiết 45 phút.",
        "worksheet_title": "PHỤ LỤC: PHIẾU HỌC TẬP SỐ 1 (DÙNG CHO HOẠT ĐỘNG 2 — 4 PHÚT)",
        "worksheet_rows": [
            ("Nhóm: ............................   Lớp: 9....", "Dự án: Thùng rác thông minh tích hợp AI"),
            ("1. Hành động của con người ở Giai đoạn Thiết kế & khởi tạo:", "....................................................................."),
            ("2. Lỗi ở tuần thử nghiệm 1 & Cách khắc phục thuộc giai đoạn nào?", "....................................................................."),
            ("3. Vai trò Vận hành & kiểm soát của con người trong tình huống:", "....................................................................."),
        ],
    }, docx_path)
    return docx_path, pptx_path


# =============================================================================
# BÀI 12: ĐÁNH GIÁ VÀ CẢI TIẾN SẢN PHẨM AI (SGK trang 40 - 43)
# =============================================================================
def build_bai_12():
    pptx_name = "AI09.12_Bai12_Danh_gia_va_cai_tien_san_pham_AI_1Tiet.pptx"
    docx_name = "AI09.12_Bai12_Danh_gia_va_cai_tien_san_pham_AI_KHBD_1Tiet.docx"
    pptx_path, docx_path = os.path.join(OUT_DIR, pptx_name), os.path.join(OUT_DIR, docx_name)
    img1 = os.path.join(ASSET_DIR, "ill_b12_01_eval_10.png")
    img2 = os.path.join(ASSET_DIR, "ill_b12_02_chatbot_eval.png")

    prs = new_prs()
    src = "SGK Giáo dục Trí tuệ nhân tạo 9, trang 40 – 43"

    build_cover_slide(
        prs,
        title="BÀI 12. ĐÁNH GIÁ VÀ CẢI TIẾN SẢN PHẨM AI",
        subtitle="Kiểm thử AI nhận dạng (Tính % chính xác) • Đánh giá Chatbot • Cải tiến dữ liệu",
        objectives=[
            "Nêu cách kiểm thử và tính được độ chính xác (%) của mô hình AI nhận dạng trên tập dữ liệu mới.",
            "Phân tích cách đánh giá Chatbot bằng 3 dạng câu hỏi (kể cả câu hỏi bẫy) theo 2 tiêu chí.",
            "Đề xuất giải pháp bổ sung dữ liệu và cải tiến sản phẩm AI trong bài toán biển báo, lá cây trồng.",
        ],
        source_text=src,
        notes_text="SLIDE 1 — MỞ ĐẦU (1p): Giới thiệu Bài 12 và 3 mục tiêu cốt lõi. Tổng 42p dạy + 3p dự phòng.",
        accent=GREEN,
    )

    build_prompt_hint_slide(
        prs,
        badge="HOẠT ĐỘNG 1 • KHỞI ĐỘNG (3 PHÚT)",
        title="Vì sao phải kiểm thử AI bằng dữ liệu HOÀN TOÀN MỚI?",
        slide_num=2,
        prompt_label="CÂU HỎI KHỞI ĐỘNG (1 PHÚT):",
        prompt_text="Giống như thi học kì phải làm đề mới chứ không chép lại đúng 10 bài đã học thuộc lòng: vì sao khi kiểm tra chất lượng mô hình AI nhận dạng, ta phải dùng tập ảnh mới chưa từng huấn luyện?",
        hint_title="ĐỊNH HƯỚNG BÀI HỌC:",
        hint_items=[
            "Dùng dữ liệu mới giúp đánh giá khách quan xem AI có thực sự hiểu đặc trưng hay chỉ “học vẹt” ảnh cũ!",
            "Bài học hôm nay giúp em biết cách đo độ chính xác của AI nhận dạng và kiểm tra Chatbot bằng câu hỏi bẫy.",
        ],
        badge_bg=BLUE, source_text="Mở đầu Bài 12, SGK trang 40",
        notes_text="SLIDE 2 — KHỞI ĐỘNG (3p): Gọi 2 HS trả lời nhanh → Click 1 hiện định hướng → Vào Hoạt động 2.",
    )

    build_image_task_slide(
        prs,
        badge="HOẠT ĐỘNG 2 • KHÁM PHÁ 1 (11 PHÚT)",
        title="Đánh giá & Cải tiến mô hình AI nhận dạng (Ví dụ 1, SGK 40–41)",
        slide_num=3,
        img_path=img1,
        img_caption="Công thức: Độ chính xác (%) = (Số mẫu đúng / Tổng số mẫu kiểm thử) × 100%",
        task_title="THẢO LUẬN CẶP ĐÔI (4 PHÚT — ĐỌC VÍ DỤ 1, SGK TRANG 40 – 41):",
        task_lines=[
            "1. Xác định tổng số mẫu kiểm thử (N = 10), số mẫu đúng, số mẫu sai và tính độ chính xác của mô hình.",
            "2. Vì sao mẫu số 5 bị nhận diện sai? Cần bổ sung dữ liệu gì để cải tiến mô hình?",
        ],
        badge_bg=NAVY, task_bg=BLUE_BG, task_acc=BLUE,
        source_text="Ví dụ 1, SGK trang 40 – 41",
        notes_text="SLIDE 3 — KHÁM PHÁ 1 (6p: 2p giao + 4p cặp đôi). Click 1 hiện công thức; Click 2 hiện câu hỏi.",
    )

    build_two_cols_conclusion_slide(
        prs,
        badge="HOẠT ĐỘNG 2 • PHÂN TÍCH LỖI & CẢI TIẾN (3 PHÚT)",
        title="Chốt Ví dụ 1: Tại sao mẫu số 5 sai và cách cải tiến đúng",
        slide_num=4,
        left_title="KẾT QUẢ KIỂM THỬ & NGUYÊN NHÂN",
        left_items=[
            "Tổng N = 10 mẫu; Đúng = 9 mẫu; Sai = 1 mẫu (mẫu số 5).",
            "Độ chính xác = (9 / 10) × 100% = 90%.",
            "Nguyên nhân mẫu 5 sai: Chai nhựa bị giẫm bẹp mất dáng trụ tròn; dữ liệu học ban đầu chỉ có chai nguyên vẹn.",
        ],
        right_title="CẢI TIẾN & LƯU Ý KHÁCH QUAN",
        right_items=[
            "Giải pháp: Thu thập bổ sung ảnh chai bẹp, vỏ chai méo mó ở nhiều góc cạnh rồi huấn luyện lại.",
            "Tránh “tăng điểm ảo”: Cố nhồi thêm 10 ảnh chai nguyên vẹn để đẩy % lên sẽ KHÔNG phản ánh đúng rác thải ngoài đời!",
        ],
        concl_lead="NGUYÊN TẮC CẢI TIẾN AI NHẬN DẠNG: ",
        concl_body="Phân tích đúng trường hợp sai → Bổ sung đúng loại dữ liệu còn thiếu → Huấn luyện và kiểm thử lại!",
        source_text="SGK trang 40 – 41",
        notes_text="SLIDE 4 — BÁO CÁO (3p): Gọi 1–2 cặp báo cáo → Click 1, 2, 3 chốt.",
    )

    build_ghibai_rows_slide(
        prs,
        badge="✎ GHI BÀI • PHẦN 1 (2 PHÚT)",
        title="1. Đánh giá và cải tiến mô hình AI nhận dạng",
        slide_num=5,
        rows=[
            ("• Cách kiểm thử: ", "Thử nghiệm mô hình trên tập dữ liệu hoàn toàn mới (chưa dùng khi huấn luyện), đếm số lần đoán đúng/sai.", BLUE_BG, BLUE),
            ("• Công thức độ chính xác: ", "Độ chính xác (%) = (Số mẫu đoán đúng / Tổng số mẫu kiểm thử) × 100%.", GREEN_BG, GREEN),
            ("• Cách cải tiến: ", "Phân tích nguyên nhân các mẫu dự đoán sai, bổ sung dữ liệu còn thiếu tương ứng và huấn luyện lại.", ORANGE_BG, ORANGE_BRIGHT),
        ],
        source_text="SGK trang 40 – 41",
        notes_text="SLIDE 5 — ✎ GHI BÀI PHẦN 1 (2p): Click 1, 2, 3 hiện 3 ý để HS ghi vở.",
    )

    build_image_task_slide(
        prs,
        badge="HOẠT ĐỘNG 3 • KHÁM PHÁ 2 (11 PHÚT)",
        title="Đánh giá & Cải tiến Chatbot (Dự án Trợ lí KHTN 9, SGK 41–42)",
        slide_num=6,
        img_path=img2,
        img_caption="Đánh giá Chatbot = 3 dạng câu hỏi (có câu hỏi bẫy) + 2 tiêu chí (Chính xác & Phù hợp)",
        task_title="THẢO LUẬN NHÓM 4 HS (4 PHÚT — PHIẾU HỌC TẬP SỐ 1, SGK TRANG 41 – 42):",
        task_lines=[
            "1. Nhóm bạn An dùng 3 dạng câu hỏi nào để kiểm tra Chatbot? Vì sao phải dùng “câu hỏi bẫy”?",
            "2. Phân tích 2 tiêu chí (Tính chính xác, Tính phù hợp) và 3 giải pháp nhóm bạn An dùng để cải tiến Chatbot.",
        ],
        badge_bg=NAVY, task_bg=PURPLE_BG, task_acc=PURPLE,
        source_text="Mục 2, SGK trang 41 – 42",
        notes_text="SLIDE 6 — KHÁM PHÁ 2 (6p: 2p giao + 4p nhóm làm Phiếu học tập số 1). Click 1, 2 hiện sơ đồ & nhiệm vụ.",
    )

    build_two_cols_conclusion_slide(
        prs,
        badge="HOẠT ĐỘNG 3 • BÁO CÁO & PHÂN TÍCH (3 PHÚT)",
        title="Kết quả kiểm tra Chatbot Trợ lí KHTN 9 & 3 giải pháp cải tiến",
        slide_num=7,
        left_title="3 DẠNG CÂU HỎI & 2 TIÊU CHÍ",
        left_items=[
            "Câu 1 (Kiến thức): Chính xác & phù hợp.",
            "Câu 2 (Diễn đạt lại): Chưa chính xác (nhầm phổ biến vs tốt nhất).",
            "Câu 3 (Câu hỏi bẫy): Bị “ảo giác AI”, tự bịa lí do cho giả thiết vô lí!",
            "2 tiêu chí: Tính chính xác (đúng khoa học) & Tính phù hợp (lịch sự, đúng trọng tâm).",
        ],
        right_title="3 GIẢI PHÁP CẢI TIẾN CHATBOT",
        right_items=[
            "1. Bổ sung câu lệnh hướng dẫn (prompt) yêu cầu đính chính nếu câu hỏi sai giả thiết.",
            "2. Giới hạn nguồn dữ liệu chuẩn (bám sát SGK KHTN 9).",
            "3. Thêm bước kiểm duyệt đầu ra trước khi trả lời người dùng.",
        ],
        concl_lead="TÁC DỤNG CỦA “CÂU HỎI BẪY”: ",
        concl_body="Kiểm tra xem Chatbot có biết từ chối/đính chính thông tin vô lí hay lại bị đánh lừa và tự “bịa” ra đáp án sai (ảo giác AI)!",
        source_text="SGK trang 41 – 42",
        notes_text="SLIDE 7 — BÁO CÁO (3p): Đại diện nhóm báo cáo → Click 1, 2, 3 chốt.",
    )

    build_ghibai_two_boxes_slide(
        prs,
        badge="✎ GHI BÀI • PHẦN 2 (2 PHÚT)",
        title="2. Đánh giá và cải tiến Chatbot văn bản",
        slide_num=8,
        box1_title="CÁCH ĐÁNH GIÁ CHATBOT",
        box1_items=[
            ("• Phương pháp: ", "Đặt nhiều dạng câu hỏi khác nhau (kiến thức, diễn đạt lại, câu hỏi bẫy phát hiện ảo giác AI)."),
            ("• 2 tiêu chí: ", "Tính chính xác (đúng khoa học, không bịa) và Tính phù hợp (trọng tâm, lịch sự, chuẩn mực)."),
        ],
        box2_title="3 GIẢI PHÁP CẢI TIẾN CHATBOT",
        box2_items=[
            ("• Biện pháp: ", "(1) Bổ sung prompt hướng dẫn đính chính; (2) Giới hạn nguồn dữ liệu chuẩn; (3) Thêm bước kiểm duyệt đầu ra."),
        ],
        source_text="SGK trang 41 – 42",
        notes_text="SLIDE 8 — ✎ GHI BÀI PHẦN 2 (2p): Click 1, 2 hiện 2 khung cho HS ghi vở.",
    )

    build_prompt_hint_slide(
        prs,
        badge="HOẠT ĐỘNG 4 • LUYỆN TẬP (10 PHÚT)",
        title="Bài tập 1: Đánh giá AI nhận diện biển báo giao thông (SGK trang 43)",
        slide_num=9,
        prompt_label="NHIỆM VỤ CÁ NHÂN (3 PHÚT — VIẾT VÀO VỞ):",
        prompt_text="Kiểm thử 25 ảnh biển báo mới: 21 lần đúng; 3 lần nhầm “cấm dừng và đỗ xe” thành “cấm đỗ xe”; 1 lần không nhận diện được do ngược sáng.\na) Tính độ chính xác (%).   b) Nêu rủi ro thực tế.   c) Cần bổ sung dữ liệu gì để cải tiến?",
        hint_title="GỢI Ý TÍNH TOÁN & PHÂN TÍCH:",
        hint_items=[
            "Áp dụng công thức: (21 / 25) × 100% = ?%",
            "Đối chiếu 2 nguyên nhân sai (nhầm biển cấm dừng & ảnh ngược sáng) để đề xuất dữ liệu bổ sung tương ứng.",
        ],
        badge_bg=ORANGE_BRIGHT, source_text="Bài 1 Luyện tập, SGK trang 43",
        notes_text="SLIDE 9 — LUYỆN TẬP (4p: 1p giao + 3p cá nhân). Click 1 hiện gợi ý.",
    )

    build_three_cards_slide(
        prs,
        badge="HOẠT ĐỘNG 4 • CHỐT BÀI TẬP 1 (3 PHÚT)",
        title="Đáp án chuẩn: Mô hình nhận diện biển báo giao thông",
        slide_num=10,
        cards=[
            ("a) ĐỘ CHÍNH XÁC", "Số mẫu đúng = 21; Tổng mẫu = 25.\nĐộ chính xác = (21 / 25) × 100% = 84%.", BLUE_BG, BLUE),
            ("b) RỦI RO THỰC TẾ", "Người lái (hoặc xe tự hành) có thể dừng xe ở nơi cấm dừng, gây ùn tắc, mất an toàn hoặc bị phạt.", RED_BG, RED),
            ("c) CẢI TIẾN DỮ LIỆU", "Bổ sung nhiều ảnh biển “cấm dừng và đỗ xe” ở nhiều góc độ và ảnh biển báo trong điều kiện ngược sáng, chói sáng.", GREEN_BG, GREEN),
        ],
        source_text="SGK trang 43",
        notes_text="SLIDE 10 — CHỐT BÀI 1 (3p): Gọi 1–2 HS trình bày → Click 1, 2, 3 chốt.",
    )

    build_mcq_slide(
        prs,
        badge="HOẠT ĐỘNG 4 • KIỂM TRA NHANH (CÂU 1/2)",
        title="Câu 1: So sánh kiểm tra AI nhận dạng ảnh và Chatbot",
        slide_num=11,
        question="Điểm khác biệt cơ bản khi kiểm tra Chatbot văn bản so với mô hình AI nhận dạng hình ảnh là gì?",
        options=[
            ("A.", "Chatbot không cần kiểm tra vì luôn trả lời đúng 100%."),
            ("B.", "Chatbot được kiểm tra bằng nhiều dạng câu hỏi (kể cả câu hỏi bẫy) theo tính chính xác & phù hợp."),
            ("C.", "AI nhận dạng hình ảnh chỉ được kiểm tra bằng các câu hỏi trắc nghiệm văn bản."),
            ("D.", "Cả hai đều chỉ cần kiểm tra bằng đúng dữ liệu cũ đã dùng để huấn luyện."),
        ],
        ans_letter="B",
        ans_explain="AI ảnh đo bằng % đúng/sai trên tập ảnh mới; Chatbot đánh giá qua đa dạng câu hỏi (có câu hỏi bẫy) theo tính chính xác và phù hợp.",
        source_text="Câu hỏi củng cố Bài 12 (từ Bài 2 trang 43)",
        notes_text="SLIDE 11 — CÂU 1 (1,5p): HS chọn nhanh → Click 1 hiện Đáp án B.",
    )

    build_mcq_slide(
        prs,
        badge="HOẠT ĐỘNG 4 • KIỂM TRA NHANH (CÂU 2/2)",
        title="Câu 2: Tránh “độ chính xác ảo” khi kiểm thử AI",
        slide_num=12,
        question="Một mô hình nhận diện rác đạt 90% vì đoán sai chai nhựa bị bẹp. Cách làm nào giúp cải thiện THỰC CHẤT khả năng ngoài đời?",
        options=[
            ("A.", "Xóa ảnh chai nhựa bị bẹp khỏi tập kiểm thử để nâng tỉ lệ lên 100%."),
            ("B.", "Thêm 20 ảnh chai nhựa nguyên vẹn hoàn hảo vào tập kiểm thử."),
            ("C.", "Bổ sung thêm nhiều ảnh chai nhựa bị bẹp, méo mó vào tập huấn luyện rồi huấn luyện lại."),
            ("D.", "Giữ nguyên mô hình và cấm người dùng vứt chai nhựa bị bẹp."),
        ],
        ans_letter="C",
        ans_explain="Muốn AI giỏi ngoài đời thực phải bổ sung đúng loại dữ liệu nó đang yếu (chai bẹp, méo) vào tập huấn luyện.",
        source_text="Câu hỏi củng cố Bài 12",
        notes_text="SLIDE 12 — CÂU 2 (1,5p): HS chọn nhanh → Click 1 hiện Đáp án C.",
    )

    build_vandung_slide(
        prs,
        badge="HOẠT ĐỘNG 5 • VẬN DỤNG (5 PHÚT)",
        title="Đánh giá & Cải tiến ứng dụng AI nhận diện bệnh trên lá cây",
        slide_num=13,
        task_label="NHIỆM VỤ VẬN DỤNG (Gợi ý định hướng 2 phút tại lớp, hoàn thiện vào vở ở nhà):",
        task_text="Để đánh giá ứng dụng AI nhận diện bệnh hại lá cây qua camera điện thoại: (1) Chuẩn bị tập kiểm thử thế nào cho khách quan? (2) Nếu AI hay sai lúc chụp buổi tối hoặc lá bám bụi thì cải tiến ra sao?",
        left_title="1. TẬP KIỂM THỬ KHÁCH QUAN",
        left_items=[
            "Chụp ảnh lá cây thật ngoài vườn hoàn toàn mới (chưa có trong tập huấn luyện).",
            "Bao gồm cả lá khỏe lẫn lá bị nhiều loại bệnh khác nhau.",
            "Chụp ở nhiều thời điểm sáng, chiều, góc nghiêng khác nhau.",
        ],
        right_title="2. GIẢI PHÁP CẢI TIẾN ỨNG DỤNG",
        right_items=[
            "Bổ sung ảnh lá cây chụp buổi tối, thiếu sáng hoặc có đèn flash.",
            "Thu thập thêm ảnh lá bị bám bụi, đọng nước mưa, rách nhẹ.",
            "Gán nhãn chuẩn xác, huấn luyện và kiểm thử lại độ chính xác.",
        ],
        source_text="Hoạt động Vận dụng, KHBD Bài 12",
        notes_text="SLIDE 13 — VẬN DỤNG (3p): Gọi 1–2 HS nêu định hướng nhanh → Click 1, 2 hiện gợi ý chuẩn.",
    )

    build_summary_hw_slide(
        prs,
        message_text="“Kiểm thử khách quan là bước bắt buộc trước khi đưa AI vào đời sống!\nMỗi lỗi sai được phát hiện chính là cơ hội để cải tiến sản phẩm AI hoàn thiện hơn.”",
        hw_items=[
            ("1. Hoàn thiện bài Vận dụng: ", "Trình bày phương án đánh giá và cải tiến ứng dụng AI nhận diện bệnh lá cây vào vở."),
            ("2. Hệ thống hóa kiến thức: ", "Ôn tập toàn bộ quy trình kiểm thử AI nhận dạng (% chính xác) và Chatbot (chính xác & phù hợp)."),
            ("3. Chuẩn bị ôn tập: ", "Xem lại toàn bộ kiến thức từ Bài 1 đến Bài 12 chuẩn bị kiểm tra đánh giá."),
        ],
        source_text=src,
        notes_text="SLIDE 14 — TỔNG KẾT & DẶN DÒ (2p + 3p dự phòng toàn tiết). Click 1 hiện BTVN.",
    )

    finalize_and_save_pptx(prs, pptx_path)

    build_khbd_docx({
        "lesson_title": "Bài 12. Đánh giá và cải tiến sản phẩm AI",
        "pptx_filename": pptx_name,
        "sgk_pages": "trang 40 – 43",
        "knowledge": [
            "Cách kiểm thử, tính độ chính xác (%) và cải tiến mô hình AI nhận dạng trên tập dữ liệu mới.",
            "Cách đánh giá Chatbot bằng 3 dạng câu hỏi (kể cả câu hỏi bẫy) theo 2 tiêu chí (tính chính xác, tính phù hợp) và 3 biện pháp cải tiến.",
        ],
        "competencies": [
            "Tính được độ chính xác (%) mô hình nhận dạng, phân tích nguyên nhân lỗi và đề xuất giải pháp bổ sung dữ liệu cải tiến.",
            "Phân biệt được cách kiểm tra AI nhận dạng hình ảnh với AI Chatbot văn bản.",
        ],
        "qualities": [
            ("Cẩn trọng & Tư duy phản biện: ", "Không chủ quan trước độ chính xác ảo; luôn kiểm chứng lỗi và rủi ro trước khi đưa AI vào thực tế."),
        ],
        "activities": [
            {
                "heading": "1. Hoạt động 1: Khởi động (4 phút — Slide 1, 2)",
                "goal": "Nhận thức vì sao phải kiểm thử AI bằng dữ liệu hoàn toàn mới.",
                "content": "Trả lời câu hỏi so sánh kiểm thử AI với đề thi học kì (Slide 2).",
                "product": "Ý kiến miệng của HS.",
                "left_steps": [
                    ("Bước 1. Chuyển giao nhiệm vụ (1 phút — Slide 1, 2): ", "GV nêu mục tiêu (Slide 1) và câu hỏi mở (Slide 2)."),
                    ("Bước 2. Thực hiện nhiệm vụ (1 phút): ", "HS suy nghĩ cá nhân."),
                    ("Bước 3. Báo cáo (1 phút): ", "Gọi 2 HS giải thích (tránh AI học vẹt dữ liệu cũ)."),
                    ("Bước 4. Dẫn bài (1 phút): ", "GV dẫn vào cách kiểm thử AI nhận dạng và Chatbot."),
                ],
                "right_items": [("Chốt mở đầu (Slide 2):", "", True), ("- ", "Kiểm thử bằng dữ liệu mới đảm bảo đánh giá khách quan năng lực thực tế của AI.")],
            },
            {
                "heading": "2. Hoạt động 2: Khám phá 1 — Đánh giá & Cải tiến AI nhận dạng (11 phút — Slide 3 đến Slide 5)",
                "goal": "Tính được độ chính xác (%) qua Ví dụ 1 (10 mẫu rác) và nêu cách cải tiến mẫu số 5.",
                "content": "Thảo luận cặp đôi Ví dụ 1 trang 40 – 41 (Slide 3), phân tích lỗi (Slide 4) và ghi bài (Slide 5).",
                "product": "Phép tính độ chính xác 90%, giải pháp cải tiến và phần ghi vở Mục 1.",
                "left_steps": [
                    ("Bước 1. Giao nhiệm vụ (2 phút — Slide 3): ", "Cặp đôi đọc Ví dụ 1 trang 40 – 41 SGK trong 4 phút, tính độ chính xác, giải thích mẫu 5 sai và đề xuất cải tiến."),
                    ("Bước 2. Thực hiện nhiệm vụ (4 phút): ", "HS tính 9/10 = 90% và phân tích nguyên nhân chai nhựa bị bẹp."),
                    ("Bước 3. Báo cáo, mở rộng (3 phút — Slide 4): ", "Gọi 2 cặp trình bày; GV nhấn mạnh tránh “tăng độ chính xác ảo” bằng cách nhồi thêm chai nguyên vẹn."),
                    ("Bước 4. Ghi bài (2 phút — Slide 5): ", "GV bấm hiện ✎ GHI BÀI Phần 1 trên Slide 5."),
                ],
                "right_items": [
                    ("✎ GHI BÀI — 1. AI nhận dạng (Slide 5):", "", True),
                    ("- ", "Kiểm thử trên dữ liệu mới; Độ chính xác (%) = (Số mẫu đúng / Tổng mẫu) × 100%."),
                    ("- ", "Cải tiến: Phân tích lỗi sai → Bổ sung dữ liệu tương ứng → Huấn luyện lại."),
                ],
            },
            {
                "heading": "3. Hoạt động 3: Khám phá 2 — Đánh giá & Cải tiến Chatbot (11 phút — Slide 6 đến Slide 8)",
                "goal": "Nêu được 3 dạng câu hỏi (có câu hỏi bẫy), 2 tiêu chí đánh giá và 3 giải pháp cải tiến Chatbot.",
                "content": "Thảo luận nhóm 4 HS Dự án Trợ lí KHTN 9 trang 41 – 42 (Slide 6 — Phiếu học tập số 1), báo cáo (Slide 7) và ghi bài (Slide 8).",
                "product": "Phiếu học tập số 1 và phần ghi vở Mục 2.",
                "left_steps": [
                    ("Bước 1. Giao nhiệm vụ (2 phút — Slide 6): ", "Nhóm 4 HS đọc mục 2 trang 41 – 42 hoàn thành Phiếu học tập số 1 trong 4 phút."),
                    ("Bước 2. Thực hiện nhiệm vụ (4 phút): ", "Các nhóm phân tích 3 dạng câu hỏi, 2 tiêu chí và 3 giải pháp cải tiến."),
                    ("Bước 3. Báo cáo, thảo luận (3 phút — Slide 7): ", "Đại diện nhóm báo cáo; GV chốt vai trò của “câu hỏi bẫy” trong phát hiện ảo giác AI."),
                    ("Bước 4. Ghi bài (2 phút — Slide 8): ", "GV bấm hiện ✎ GHI BÀI Phần 2 trên Slide 8."),
                ],
                "right_items": [
                    ("✎ GHI BÀI — 2. Chatbot văn bản (Slide 8):", "", True),
                    ("- Đánh giá: ", "Đặt câu hỏi kiến thức, diễn đạt lại, câu hỏi bẫy theo 2 tiêu chí: Tính chính xác & Tính phù hợp."),
                    ("- Cải tiến: ", "Bổ sung prompt hướng dẫn; giới hạn nguồn chuẩn; kiểm duyệt đầu ra."),
                ],
            },
            {
                "heading": "4. Hoạt động 4: Luyện tập — Biển báo giao thông & Kiểm tra nhanh (10 phút — Slide 9 đến Slide 12)",
                "goal": "Tính đúng độ chính xác 84% (21/25), phân tích rủi ro và củng cố qua 2 câu trắc nghiệm.",
                "content": "Giải Bài tập 1 trang 43 (Slide 9 – 10) và trả lời 2 câu trắc nghiệm nhanh (Slide 11 – 12).",
                "product": "Lời giải Bài tập 1 và đáp án 2 câu trắc nghiệm.",
                "left_steps": [
                    ("Bước 1. Giao nhiệm vụ (1 phút — Slide 9): ", "HS làm cá nhân 3 phút Bài tập 1 trang 43 (25 ảnh biển báo: 21 đúng, 3 nhầm cấm dừng/đỗ, 1 ngược sáng)."),
                    ("Bước 2. Thực hiện nhiệm vụ (3 phút): ", "HS tính 21/25 = 84% và nêu rủi ro, dữ liệu bổ sung."),
                    ("Bước 3. Báo cáo & Chốt (3 phút — Slide 10): ", "Gọi 2 HS trình bày → GV bấm chốt 3 thẻ trên Slide 10."),
                    ("Bước 4. Kiểm tra nhanh (3 phút — Slide 11, 12): ", "HS chọn đáp án Câu 1, Câu 2 → GV bấm hiện đáp án."),
                ],
                "right_items": [
                    ("Chốt Luyện tập (Slide 10 – 12):", "", True),
                    ("- ", "Độ chính xác = 21/25 = 84%; bổ sung ảnh biển cấm dừng nhiều góc độ và ảnh ngược sáng."),
                    ("- ", "Trắc nghiệm: Câu 1: B   |   Câu 2: C"),
                ],
            },
            {
                "heading": "5. Hoạt động 5: Vận dụng & Dặn dò (6 phút — Slide 13, 14)",
                "goal": "Vận dụng quy trình đánh giá và cải tiến vào ứng dụng AI nhận diện bệnh lá cây.",
                "content": "Định hướng nhanh tại lớp (Slide 13) và hoàn thiện bài tập ở nhà (Slide 14).",
                "product": "Phương án kiểm thử và cải tiến ứng dụng nhận diện bệnh lá cây.",
                "left_steps": [
                    ("Bước 1. Vận dụng (4 phút — Slide 13): ", "GV nêu tình huống ứng dụng AI nhận diện bệnh lá cây; gọi 1 – 2 HS định hướng cách lập tập kiểm thử khách quan và bổ sung ảnh tối/lá bám bụi."),
                    ("Bước 2. Tổng kết & Dặn dò (2 phút — Slide 14): ", "GV chốt thông điệp bài học và giao hoàn thiện bài vận dụng, ôn tập Bài 1 – 12."),
                ],
                "right_items": [("Thông điệp (Slide 14):", "", True), ("- ", "“Kiểm thử khách quan là bước bắt buộc trước khi đưa AI vào đời sống!”")],
            },
        ],
        "time_note": "Tổng thời gian giảng dạy 42 phút (4 + 11 + 11 + 10 + 6), dự phòng 3 phút — vừa khít 1 tiết 45 phút.",
        "worksheet_title": "PHỤ LỤC: PHIẾU HỌC TẬP SỐ 1 (DÙNG CHO HOẠT ĐỘNG 3 — 4 PHÚT)",
        "worksheet_rows": [
            ("Nhóm: ............................   Lớp: 9....", "Dự án: Đánh giá Chatbot Trợ lí KHTN 9"),
            ("1. Ba dạng câu hỏi kiểm tra Chatbot & Tác dụng của “câu hỏi bẫy”:", "....................................................................."),
            ("2. Hai tiêu chí đánh giá câu trả lời của Chatbot:", "1. ...................................   2. ..................................."),
            ("3. Ba giải pháp cải tiến chất lượng Chatbot:", "....................................................................."),
        ],
    }, docx_path)
    return docx_path, pptx_path


if __name__ == "__main__":
    make_diagrams_11_12()
    for label, fn in [("Bai 11", build_bai_11), ("Bai 12", build_bai_12)]:
        d, p = fn()
        print(f"{label} -> {audit_pair(d, p)}")
