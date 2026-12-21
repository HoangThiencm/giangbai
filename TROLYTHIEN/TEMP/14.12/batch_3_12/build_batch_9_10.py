# -*- coding: utf-8 -*-
"""
Tao hinh minh hoa vector 300 DPI + dung dong bo PPTX (14 slide co hieu ung Fade + Notes)
va KHBD (.docx) cho Dot 3: Bai 9, Bai 10 — Giao duc Tri tue nhan tao 9 (1 tiet/bai).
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


def make_diagrams_9_10():
    # 1. Bai 9 - Quy trinh 4 buoc de xuat y tuong AI
    fig, ax = plt.subplots(figsize=(10.5, 2.5), dpi=220)
    ax.set_xlim(0, 10.5); ax.set_ylim(0, 2.5); ax.axis("off")
    s9 = [
        ("BƯỚC 1\nXÁC ĐỊNH VẤN ĐỀ", "Ùn tắc mượn/trả\nsách thư viện", "#EFF6FF", "#0284C7"),
        ("BƯỚC 2\nTHU THẬP DỮ LIỆU", "Ảnh khuôn mặt, QR,\ntình trạng sách", "#FFF7ED", "#EA580C"),
        ("BƯỚC 3\nCÔNG NGHỆ AI", "Thị giác máy tính\nnhận diện tự động", "#F5F3FF", "#6D28D9"),
        ("BƯỚC 4\nKẾT QUẢ ĐẦU RA", "Ghi nhận mượn/trả\nnhanh & chính xác", "#F0FDF4", "#15803D"),
    ]
    for i, (t, s, fc, ec) in enumerate(s9):
        x = 0.15 + i * 2.60
        _draw_box(ax, x, 0.35, 2.30, 1.80, t, s, fc=fc, ec=ec, tc=ec, tsize=9.5, ssize=8.5)
        if i < 3:
            ax.annotate("", xy=(x + 2.56, 1.25), xytext=(x + 2.34, 1.25),
                        arrowprops=dict(arrowstyle="->", color="#1E3A8A", lw=2.2))
    fig.savefig(os.path.join(ASSET_DIR, "ill_b9_01_4steps.png"), bbox_inches="tight", facecolor="white")
    plt.close(fig)

    # 2. Bai 9 - Phao noi thong minh xu li rac ho nuoc
    fig, ax = plt.subplots(figsize=(10.5, 2.5), dpi=220)
    ax.set_xlim(0, 10.5); ax.set_ylim(0, 2.5); ax.axis("off")
    p9 = [
        ("VẤN ĐỀ HỒ NƯỚC", "Rác thải trôi nổi\nsau mưa lớn", "#FEF2F2", "#B91C1C"),
        ("DỮ LIỆU & AI", "Camera quét ảnh +\nThị giác máy tính", "#EFF6FF", "#0284C7"),
        ("HÀNH ĐỘNG THÔNG MINH", "Di chuyển, vớt rác,\nbáo tọa độ trung tâm", "#F0FDF4", "#15803D"),
    ]
    for i, (t, s, fc, ec) in enumerate(p9):
        x = 0.30 + i * 3.40
        _draw_box(ax, x, 0.38, 3.05, 1.75, t, s, fc=fc, ec=ec, tc=ec, tsize=10.5, ssize=9.2)
        if i < 2:
            ax.annotate("", xy=(x + 3.35, 1.25), xytext=(x + 3.10, 1.25),
                        arrowprops=dict(arrowstyle="->", color="#1E3A8A", lw=2.4))
    fig.savefig(os.path.join(ASSET_DIR, "ill_b9_02_smart_buoy.png"), bbox_inches="tight", facecolor="white")
    plt.close(fig)

    # 3. Bai 10 - 3 loi du lieu tho -> Du lieu chuan
    fig, ax = plt.subplots(figsize=(10.5, 2.5), dpi=220)
    ax.set_xlim(0, 10.5); ax.set_ylim(0, 2.5); ax.axis("off")
    e10 = [
        ("1. DỮ LIỆU TRÙNG LẶP", "Xóa bản ghi lặp,\ngiữ 1 đại diện chuẩn", "#FFF7ED", "#EA580C"),
        ("2. DỮ LIỆU BỊ THIẾU", "Đo bổ sung hoặc xóa\ndòng khuyết không hồi phục", "#EFF6FF", "#0284C7"),
        ("3. SAI / GÁN NHÃN SAI", "Kiểm tra logic thuộc tính,\nsửa & gán nhãn lại đúng", "#FEF2F2", "#B91C1C"),
    ]
    for i, (t, s, fc, ec) in enumerate(e10):
        x = 0.25 + i * 3.40
        _draw_box(ax, x, 0.38, 3.10, 1.75, t, s, fc=fc, ec=ec, tc=ec, tsize=10, ssize=9)
    fig.savefig(os.path.join(ASSET_DIR, "ill_b10_01_3errors.png"), bbox_inches="tight", facecolor="white")
    plt.close(fig)

    # 4. Bai 10 - Bang 8 mau nong san NS01-NS08 (SGK trang 34)
    fig, ax = plt.subplots(figsize=(10.5, 2.75), dpi=220)
    ax.axis("off")
    cols = ["Mã mẫu", "Khối lượng (g)", "Màu sắc", "Đường kính (cm)", "Nhãn phân loại"]
    rows = [
        ["NS01", "150", "Đỏ", "7,5", "Táo"],
        ["NS02", "220", "Vàng", "(trống)", "Xoài"],
        ["NS03", "2800", "Xanh", "22,0", "Dưa hấu"],
        ["NS04", "150", "Đỏ", "7,5", "Táo"],
        ["NS05", "235", "Vàng", "9,0", "Xoài"],
        ["NS06", "155", "Đỏ", "7,4", "Dưa hấu (?)"],
        ["NS07", "(trống)", "Đỏ", "7,2", "Táo"],
        ["NS08", "3100", "Xanh", "24,0", "Dưa hấu"],
    ]
    tbl = ax.table(cellText=rows, colLabels=cols, cellLoc="center", loc="center")
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(9.5)
    tbl.scale(1.0, 1.32)
    for (r, c), cell in tbl.get_celld().items():
        cell.set_edgecolor("#94A3B8")
        if r == 0:
            cell.set_facecolor("#1E3A8A")
            cell.set_text_props(color="white", fontweight="bold")
        elif r in (2, 7):
            cell.set_facecolor("#EFF6FF")
        elif r == 4:
            cell.set_facecolor("#FFF7ED")
        elif r == 6:
            cell.set_facecolor("#FEF2F2")
        else:
            cell.set_facecolor("#FFFFFF")
    fig.savefig(os.path.join(ASSET_DIR, "ill_b10_02_table_ns08.png"), bbox_inches="tight", facecolor="white")
    plt.close(fig)


# =============================================================================
# BÀI 9: THỰC HÀNH VẬN DỤNG AI GIẢI QUYẾT VẤN ĐỀ, TẠO SẢN PHẨM ĐƠN GIẢN
# =============================================================================
def build_bai_09():
    pptx_name = "AI09.09_Bai9_Thuc_hanh_van_dung_AI_giai_quyet_van_de_1Tiet.pptx"
    docx_name = "AI09.09_Bai9_Thuc_hanh_van_dung_AI_giai_quyet_van_de_KHBD_1Tiet.docx"
    pptx_path, docx_path = os.path.join(OUT_DIR, pptx_name), os.path.join(OUT_DIR, docx_name)
    img1 = os.path.join(ASSET_DIR, "ill_b9_01_4steps.png")
    img2 = os.path.join(ASSET_DIR, "ill_b9_02_smart_buoy.png")

    prs = new_prs()
    src = "SGK Giáo dục Trí tuệ nhân tạo 9, trang 29 – 31"

    build_cover_slide(
        prs,
        title="BÀI 9. VẬN DỤNG AI GIẢI QUYẾT VẤN ĐỀ THỰC TẾ",
        subtitle="Quy trình 4 bước đề xuất ý tưởng • Nguyên tắc khả thi • Thực hành dự án",
        objectives=[
            "Trình bày được quy trình 4 bước đề xuất ý tưởng ứng dụng AI giải quyết vấn đề thực tế.",
            "Hiểu yếu tố sáng tạo và nguyên tắc khả thi qua dự án Thư viện thông minh & Phao nổi thông minh.",
            "Đề xuất được ý tưởng ứng dụng AI cho bài toán Bảo tồn chim hoang dã và vấn đề quanh trường học.",
        ],
        source_text=src,
        notes_text="SLIDE 1 — MỞ ĐẦU (1p): Giới thiệu Bài 9 (mã năng lực 9.C2.1) và 3 mục tiêu cốt lõi. Tổng 42p dạy + 3p dự phòng.",
        accent=BLUE,
    )

    build_prompt_hint_slide(
        prs,
        badge="HOẠT ĐỘNG 1 • KHỞI ĐỘNG (3 PHÚT)",
        title="Giải bài toán ùn tắc mượn/trả sách tại thư viện trường",
        slide_num=2,
        prompt_label="TÌNH HUỐNG MỞ ĐẦU (1 PHÚT — TRANG 29 SGK):",
        prompt_text="Giờ ra chơi chỉ có 15 phút nhưng hàng chục học sinh xếp hàng dài chờ cô thủ thư ghi chép mượn/trả sách. Nếu ứng dụng AI, em muốn máy tính tự động làm giúp khâu nào?",
        hint_title="ĐỊNH HƯỚNG BÀI HỌC:",
        hint_items=[
            "Camera AI có thể nhận diện khuôn mặt học sinh, quét mã QR và kiểm tra tình trạng sách chỉ trong vài giây!",
            "Để ý tưởng AI đi từ suy nghĩ thành giải pháp thực tế, ta cần tuân thủ Quy trình 4 bước chuẩn.",
        ],
        badge_bg=BLUE, source_text="Phần Mở đầu, SGK trang 29",
        notes_text="SLIDE 2 — KHỞI ĐỘNG (3p): Gọi 2 HS nêu ý tưởng nhanh → Click 1 hiện định hướng → Vào Hoạt động 2.",
    )

    build_image_task_slide(
        prs,
        badge="HOẠT ĐỘNG 2 • KHÁM PHÁ 1 (10 PHÚT)",
        title="Quy trình 4 bước qua mô hình “Thư viện thông minh”",
        slide_num=3,
        img_path=img1,
        img_caption="4 bước xây dựng ý tưởng AI: Vấn đề  ➜  Dữ liệu  ➜  Công nghệ AI  ➜  Kết quả đầu ra",
        task_title="THẢO LUẬN CẶP ĐÔI (3 PHÚT — ĐỌC MỤC 1, SGK TRANG 30):",
        task_lines=[
            "1. Trong “Thư viện thông minh”, Thị giác máy tính thu thập và xử lí dữ liệu gì? Kết quả đầu ra là gì?",
            "2. Nếu cuốn sách đã bị rách từ trước, làm sao AI biết để không đổ lỗi cho người trả sau đó?",
        ],
        badge_bg=NAVY, task_bg=BLUE_BG, task_acc=BLUE,
        source_text="Mục 1, SGK trang 30",
        notes_text="SLIDE 3 — KHÁM PHÁ 1 (4p: 1p giao + 3p cặp đôi). Click 1, 2 hiện sơ đồ & câu hỏi.",
    )

    build_two_cols_conclusion_slide(
        prs,
        badge="HOẠT ĐỘNG 2 • PHÂN TÍCH DỰ ÁN (3 PHÚT)",
        title="Giải mã mô hình “Thư viện thông minh” bằng 4 bước",
        slide_num=4,
        left_title="DỮ LIỆU ĐẦU VÀO & CÔNG NGHỆ AI",
        left_items=[
            "Dữ liệu đầu vào: Ảnh khuôn mặt HS, mã QR/bìa sách, ảnh chụp tình trạng sách lúc mượn và lúc trả.",
            "Công nghệ xử lí: Thị giác máy tính (Computer Vision) nhận diện và đối sánh ảnh.",
        ],
        right_title="KẾT QUẢ & XỬ LÍ SÁCH BỊ RÁCH",
        right_items=[
            "Kết quả đầu ra: Tự động cập nhật lịch sử mượn/trả, giảm ùn tắc giờ ra chơi.",
            "Chống đổ lỗi oan: Lưu ảnh tình trạng sách lúc mượn để đối chiếu chính xác với lúc trả!",
        ],
        concl_lead="BÀI HỌC QUAN TRỌNG: ",
        concl_body="Phân biệt rõ “Dữ liệu đầu vào” (cái máy thu nhận) với “Công nghệ xử lí” (cách AI phân tích dữ liệu đó).",
        source_text="SGK trang 30",
        notes_text="SLIDE 4 — BÁO CÁO (3p): Gọi 2 cặp trả lời → Click 1, 2, 3 đối chiếu và chốt.",
    )

    build_ghibai_rows_slide(
        prs,
        badge="✎ GHI BÀI • PHẦN 1 (3 PHÚT)",
        title="1. Quy trình 4 bước đề xuất ý tưởng ứng dụng AI",
        slide_num=5,
        rows=[
            ("• Bước 1 – Xác định vấn đề & Bước 2 – Thu thập dữ liệu: ", "Chỉ rõ bài toán thực tế cần giải và xác định loại dữ liệu đầu vào thu thập được (ảnh, âm thanh, số liệu...).", BLUE_BG, BLUE),
            ("• Bước 3 – Công nghệ AI xử lí: ", "Chọn công nghệ AI phù hợp (Thị giác máy tính, Xử lí âm thanh, Xử lí ngôn ngữ tự nhiên...).", ORANGE_BG, ORANGE_BRIGHT),
            ("• Bước 4 – Kết quả đầu ra: ", "Xác định hành động thông minh hoặc cảnh báo cụ thể giúp giải quyết vấn đề.", GREEN_BG, GREEN),
        ],
        source_text="SGK trang 30",
        notes_text="SLIDE 5 — ✎ GHI BÀI PHẦN 1 (3p): Click 1, 2, 3 hiện 4 bước để HS ghi vở.",
    )

    build_image_task_slide(
        prs,
        badge="HOẠT ĐỘNG 3 • KHÁM PHÁ 2 (11 PHÚT)",
        title="Phân tích ý tưởng “Phao nổi thông minh” & Nguyên tắc khả thi",
        slide_num=6,
        img_path=img2,
        img_caption="Sáng tạo phải đi đôi với Nguyên tắc khả thi — không đề xuất giải pháp viễn tưởng!",
        task_title="THẢO LUẬN NHÓM 4 HS (4 PHÚT — PHIẾU HỌC TẬP SỐ 1, SGK TRANG 31):",
        task_lines=[
            "1. Phân tích “Phao nổi thông minh” theo 4 bước (Vấn đề – Dữ liệu & AI – Hành động thông minh – Tính khả thi).",
            "2. Nếu gặp cá hoặc vịt bơi trên hồ, làm sao để AI không nhầm lẫn đó là rác thải?",
        ],
        badge_bg=NAVY, task_bg=GREEN_BG, task_acc=GREEN,
        source_text="Tình huống Phao nổi thông minh, SGK trang 31",
        notes_text="SLIDE 6 — KHÁM PHÁ 2 (6p: 2p giao + 4p nhóm làm Phiếu học tập số 1). Click 1, 2 hiện chú thích & nhiệm vụ.",
    )

    build_two_cols_conclusion_slide(
        prs,
        badge="HOẠT ĐỘNG 3 • BÁO CÁO & CHỐT KHẢ THI (3 PHÚT)",
        title="Phân tích “Phao nổi thông minh” và cách tránh bắt nhầm sinh vật",
        slide_num=7,
        left_title="PHÂN TÍCH 4 BƯỚC PHAO NỔI",
        left_items=[
            "Vấn đề: Rác thải trôi nổi gây ô nhiễm hồ nước sau mưa lớn.",
            "Dữ liệu & AI: Camera quét mặt nước + Thị giác máy tính nhận diện rác.",
            "Hành động: Tự di chuyển tới tọa độ rác, bật bộ vớt và gửi tín hiệu về trung tâm.",
        ],
        right_title="CHỐNG NHẦM LẪN & TÍNH KHẢ THI",
        right_items=[
            "Tránh vớt nhầm cá/vịt: Huấn luyện dữ liệu hình ảnh phân biệt rõ rác nhân tạo với sinh vật sống.",
            "Tính khả thi: Dữ liệu ảnh mặt nước dễ thu thập; camera + bộ vớt nằm trong khả năng kĩ thuật hiện nay.",
        ],
        concl_lead="NGUYÊN TẮC VÀNG: ",
        concl_body="Ý tưởng AI hay không phải là ý tưởng viễn tưởng, mà là ý tưởng có dữ liệu thu thập được và tối ưu vận hành, tiết kiệm năng lượng!",
        source_text="SGK trang 31",
        notes_text="SLIDE 7 — BÁO CÁO (3p): Đại diện nhóm báo cáo → Click 1, 2, 3 chốt.",
    )

    build_ghibai_two_boxes_slide(
        prs,
        badge="✎ GHI BÀI • PHẦN 2 (2 PHÚT)",
        title="2. Yếu tố sáng tạo và Nguyên tắc khả thi khi thiết kế AI",
        slide_num=8,
        box1_title="NGUYÊN TẮC KHẢ THI",
        box1_items=[
            ("• Dữ liệu thực tế: ", "Dữ liệu đầu vào phải có thể thu thập được bằng cảm biến, camera, micro..."),
            ("• Năng lực xử lí: ", "Bài toán phù hợp với khả năng của công nghệ AI hiện nay, không viễn tưởng."),
        ],
        box2_title="YẾU TỐ SÁNG TẠO & HIỆU QUẢ",
        box2_items=[
            ("• Tối ưu vận hành: ", "Giải pháp sáng tạo phải gắn với sự an toàn (không hại sinh vật/con người) và tiết kiệm năng lượng."),
        ],
        source_text="Mục Ghi nhớ, SGK trang 31",
        notes_text="SLIDE 8 — ✎ GHI BÀI PHẦN 2 (2p): Click 1, 2 hiện 2 khung cho HS ghi vở.",
    )

    build_prompt_hint_slide(
        prs,
        badge="HOẠT ĐỘNG 4 • LUYỆN TẬP (10 PHÚT)",
        title="Bài toán: Ứng dụng AI bảo tồn chim hoang dã (SGK trang 31)",
        slide_num=9,
        prompt_label="NHIỆM VỤ CÁ NHÂN (3 PHÚT — HOÀN THÀNH 3 CÂU HỎI VÀO VỞ):",
        prompt_text="1. Hệ thống AI bảo tồn chim hoang dã thu thập loại dữ liệu đầu vào nào?\n2. Sử dụng công nghệ AI gì?   3. Đưa ra cảnh báo hoặc hành động bảo vệ nào?\n(Mở rộng: Ban đêm hoặc tán lá rậm che khuất hình ảnh thì bổ sung dữ liệu gì?)",
        hint_title="GỢI Ý ÁP DỤNG 4 BƯỚC:",
        hint_items=[
            "Kết hợp nhiều nguồn dữ liệu: Camera giám sát (hình ảnh) + Micro ghi âm tiếng hót (âm thanh) + GPS.",
            "Cảnh báo tự động gửi tới lực lượng kiểm lâm khi phát hiện săn bắt trái phép.",
        ],
        badge_bg=ORANGE_BRIGHT, source_text="Phần Luyện tập, SGK trang 31",
        notes_text="SLIDE 9 — LUYỆN TẬP (4p: 1p giao + 3p cá nhân). Click 1 hiện gợi ý.",
    )

    build_three_cards_slide(
        prs,
        badge="HOẠT ĐỘNG 4 • CHỐT BÀI TOÁN BẢO TỒN (3 PHÚT)",
        title="Đáp án chuẩn: Hệ thống AI bảo tồn chim hoang dã",
        slide_num=10,
        cards=[
            ("DỮ LIỆU ĐẦU VÀO", "Hình ảnh/video từ camera rừng; dữ liệu âm thanh (tiếng hót/kêu vào ban đêm hoặc tán lá rậm); tọa độ GPS.", BLUE_BG, BLUE),
            ("CÔNG NGHỆ AI XỬ LÍ", "Thị giác máy tính (nhận diện loài chim, phát hiện người lạ) + Xử lí âm thanh (phân tích tần số tiếng kêu).", ORANGE_BG, ORANGE_BRIGHT),
            ("KẾT QUẢ & HÀNH ĐỘNG", "Thống kê số lượng cá thể chim quý hiếm; gửi cảnh báo tức thì cho kiểm lâm khi có dấu hiệu săn bắt trái phép.", GREEN_BG, GREEN),
        ],
        source_text="SGK trang 31",
        notes_text="SLIDE 10 — CHỐT LUYỆN TẬP (3p): Gọi 2–3 HS trình bày → Click 1, 2, 3 chốt.",
    )

    build_mcq_slide(
        prs,
        badge="HOẠT ĐỘNG 4 • KIỂM TRA NHANH (CÂU 1/2)",
        title="Câu 1: Trình tự đúng của Quy trình 4 bước đề xuất ý tưởng AI",
        slide_num=11,
        question="Thứ tự nào sau đây là ĐÚNG khi đề xuất một ý tưởng ứng dụng AI giải quyết vấn đề thực tế?",
        options=[
            ("A.", "Công nghệ AI → Kết quả đầu ra → Thu thập dữ liệu → Xác định vấn đề."),
            ("B.", "Xác định vấn đề → Thu thập dữ liệu → Công nghệ AI xử lí → Kết quả đầu ra."),
            ("C.", "Thu thập dữ liệu → Xác định vấn đề → Kết quả đầu ra → Công nghệ AI."),
            ("D.", "Kết quả đầu ra → Công nghệ AI → Xác định vấn đề → Thu thập dữ liệu."),
        ],
        ans_letter="B",
        ans_explain="Luôn bắt đầu từ Xác định vấn đề thực tế, sau đó xác định Dữ liệu, chọn Công nghệ AI và Kết quả đầu ra.",
        source_text="Câu hỏi củng cố Bài 9",
        notes_text="SLIDE 11 — CÂU 1 (1,5p): HS chọn nhanh → Click 1 hiện Đáp án B.",
    )

    build_mcq_slide(
        prs,
        badge="HOẠT ĐỘNG 4 • KIỂM TRA NHANH (CÂU 2/2)",
        title="Câu 2: Vận dụng đa phương thức dữ liệu trong thực tế",
        slide_num=12,
        question="Khi theo dõi chim hoang dã vào ban đêm hoặc trong tán lá rậm làm camera bị khuất, nên bổ sung dữ liệu nào cho AI?",
        options=[
            ("A.", "Dữ liệu âm thanh (tiếng hót, tiếng kêu) kết hợp công nghệ xử lí âm thanh."),
            ("B.", "Tắt toàn bộ hệ thống giám sát vào ban đêm."),
            ("C.", "Chặt hết tán lá rừng để camera dễ nhìn thấy chim hơn."),
            ("D.", "Đoán ngẫu nhiên số lượng chim mà không cần dữ liệu."),
        ],
        ans_letter="A",
        ans_explain="Kết hợp dữ liệu âm thanh giúp AI vẫn nhận diện chính xác loài chim ngay cả khi bị che khuất tầm nhìn.",
        source_text="Câu hỏi củng cố Bài 9",
        notes_text="SLIDE 12 — CÂU 2 (1,5p): HS chọn nhanh → Click 1 hiện Đáp án A.",
    )

    build_vandung_slide(
        prs,
        badge="HOẠT ĐỘNG 5 • VẬN DỤNG (7 PHÚT)",
        title="Đề xuất ý tưởng AI giải quyết vấn đề tại trường học / địa phương",
        slide_num=13,
        task_label="NHIỆM VỤ CÁ NHÂN (Phác thảo tên ý tưởng 2 phút tại lớp, hoàn thiện 4 bước ở nhà):",
        task_text="Chọn 1 vấn đề thực tế ở trường hoặc địa phương em và thiết kế ý tưởng AI theo đủ 4 bước: (1) Tên & Vấn đề; (2) Dữ liệu đầu vào; (3) Công nghệ AI; (4) Kết quả/Hành động.",
        left_title="GỢI Ý Ý TƯỞNG KHẢ THI",
        left_items=[
            "Thùng rác thông minh phân loại rác tái chế tại sân trường.",
            "Camera AI nhắc nhở đội mũ bảo hiểm khi học sinh ra cổng trường.",
            "Hệ thống điểm danh nhanh lớp học hoặc quản lí bãi xe đạp.",
        ],
        right_title="TIÊU CHÍ KIỂM TRA Ý TƯỞNG",
        right_items=[
            "Giải quyết đúng một vấn đề có thật, gần gũi.",
            "Dữ liệu đầu vào thu thập được (đảm bảo nguyên tắc khả thi).",
            "Chỉ rõ công nghệ AI và hành động đầu ra cụ thể.",
        ],
        source_text="Hoạt động Vận dụng, KHBD Bài 9",
        notes_text="SLIDE 13 — VẬN DỤNG (5p: 1p giao + 2p phác thảo tên ý tưởng + 2p gọi 2 HS chia sẻ). Click 1, 2 hiện gợi ý & tiêu chí.",
    )

    build_summary_hw_slide(
        prs,
        message_text="“Ý tưởng AI xuất sắc nhất bắt đầu từ sự quan sát tinh tế những vấn đề quanh ta,\nkết hợp tư duy sáng tạo với nguyên tắc khả thi!”",
        hw_items=[
            ("1. Hoàn thiện dự án mini 4 bước: ", "Trình bày ý tưởng ứng dụng AI của em ra giấy A4 hoặc vở bài tập theo đủ 4 bước."),
            ("2. Ôn tập kiến thức: ", "Ghi nhớ Quy trình 4 bước đề xuất ý tưởng AI và Nguyên tắc khả thi."),
            ("3. Chuẩn bị bài mới: ", "Đọc trước Bài 10: Cách cải thiện dữ liệu, nâng cao chất lượng sản phẩm AI (SGK trang 33 – 35)."),
        ],
        source_text=src,
        notes_text="SLIDE 14 — TỔNG KẾT & DẶN DÒ (2p + 3p dự phòng toàn tiết). Click 1 hiện BTVN.",
    )

    finalize_and_save_pptx(prs, pptx_path)

    build_khbd_docx({
        "lesson_title": "Bài 9. Thực hành vận dụng AI giải quyết vấn đề, tạo sản phẩm đơn giản",
        "pptx_filename": pptx_name,
        "sgk_pages": "trang 29 – 31",
        "knowledge": [
            "Quy trình 4 bước đề xuất ý tưởng AI: Xác định vấn đề → Thu thập dữ liệu → Công nghệ AI xử lí → Kết quả đầu ra.",
            "Yếu tố sáng tạo, nguyên tắc khả thi và ứng dụng vào các bài toán thực tế (Thư viện thông minh, Phao nổi thông minh, Bảo tồn chim hoang dã).",
        ],
        "competencies": [
            "9.C2.1: Đề xuất được ý tưởng mới, sáng tạo và khả thi để giải quyết một vấn đề thực tế bằng AI.",
        ],
        "qualities": [
            ("Trách nhiệm & Tư duy thực tế: ", "Đề xuất giải pháp AI bám sát khả năng thu thập dữ liệu và năng lực xử lí thực tế, không viễn tưởng."),
        ],
        "activities": [
            {
                "heading": "1. Hoạt động 1: Khởi động (4 phút — Slide 1, 2)",
                "goal": "Gợi mở nhu cầu ứng dụng AI từ tình huống ùn tắc thư viện trường.",
                "content": "Quan sát tình huống Mở đầu trang 29 SGK (Slide 2) và nêu nhanh ý tưởng hỗ trợ.",
                "product": "Chia sẻ miệng của HS.",
                "left_steps": [
                    ("Bước 1. Chuyển giao nhiệm vụ (1 phút — Slide 1, 2): ", "GV nêu mục tiêu (Slide 1) và đặt vấn đề ùn tắc mượn/trả sách giờ ra chơi (Slide 2)."),
                    ("Bước 2. Thực hiện nhiệm vụ (1 phút): ", "HS suy nghĩ cá nhân."),
                    ("Bước 3. Báo cáo (1 phút): ", "Gọi 2 HS nêu khâu muốn AI hỗ trợ."),
                    ("Bước 4. Dẫn bài (1 phút): ", "GV dẫn vào Quy trình 4 bước đề xuất ý tưởng AI."),
                ],
                "right_items": [("Định hướng (Slide 2):", "", True), ("- ", "Camera AI giúp nhận diện khuôn mặt, mã QR và tình trạng sách nhanh chóng.")],
            },
            {
                "heading": "2. Hoạt động 2: Khám phá 1 — Quy trình 4 bước qua “Thư viện thông minh” (10 phút — Slide 3 đến Slide 5)",
                "goal": "Trình bày quy trình 4 bước và phân biệt dữ liệu đầu vào với công nghệ xử lí.",
                "content": "Thảo luận cặp đôi bảng Mục 1 trang 30 SGK (Slide 3), phân tích (Slide 4) và ghi bài (Slide 5).",
                "product": "Câu trả lời cặp đôi và phần ghi vở Mục 1.",
                "left_steps": [
                    ("Bước 1. Chuyển giao nhiệm vụ (1 phút — Slide 3): ", "Cặp đôi đọc bảng trang 30 SGK trong 3 phút, chỉ rõ dữ liệu, công nghệ Thị giác máy tính và cách xử lí sách rách sẵn."),
                    ("Bước 2. Thực hiện nhiệm vụ (3 phút): ", "HS trao đổi cặp đôi."),
                    ("Bước 3. Báo cáo, thảo luận (3 phút — Slide 4): ", "Gọi 2 cặp báo cáo → GV bấm đối chiếu trên Slide 4."),
                    ("Bước 4. Ghi bài (3 phút — Slide 5): ", "GV bấm hiện ✎ GHI BÀI Phần 1 trên Slide 5."),
                ],
                "right_items": [
                    ("✎ GHI BÀI — 1. Quy trình 4 bước (Slide 5):", "", True),
                    ("- ", "Bước 1: Xác định vấn đề → Bước 2: Thu thập dữ liệu → Bước 3: Công nghệ AI xử lí → Bước 4: Kết quả đầu ra."),
                ],
            },
            {
                "heading": "3. Hoạt động 3: Khám phá 2 — “Phao nổi thông minh” & Nguyên tắc khả thi (11 phút — Slide 6 đến Slide 8)",
                "goal": "Phân tích ý tưởng Phao nổi thông minh và hiểu nguyên tắc khả thi.",
                "content": "Thảo luận nhóm 4 HS hoàn thành Phiếu học tập số 1 (SGK trang 31 / Slide 6), báo cáo (Slide 7) và ghi bài (Slide 8).",
                "product": "Phiếu học tập số 1 và phần ghi vở Mục 2.",
                "left_steps": [
                    ("Bước 1. Chuyển giao nhiệm vụ (2 phút — Slide 6): ", "Nhóm 4 HS phân tích “Phao nổi thông minh” theo 4 bước và giải thích cách tránh vớt nhầm cá, vịt."),
                    ("Bước 2. Thực hiện nhiệm vụ (4 phút): ", "Các nhóm hoàn thành Phiếu học tập số 1."),
                    ("Bước 3. Báo cáo, thảo luận (3 phút — Slide 7): ", "Đại diện nhóm báo cáo → GV bấm hiện chốt trên Slide 7."),
                    ("Bước 4. Ghi bài (2 phút — Slide 8): ", "GV bấm hiện ✎ GHI BÀI Phần 2 trên Slide 8."),
                ],
                "right_items": [
                    ("✎ GHI BÀI — 2. Nguyên tắc khả thi (Slide 8):", "", True),
                    ("- ", "Dữ liệu đầu vào phải thu thập được; bài toán xử lí phù hợp năng lực AI; tối ưu vận hành và tiết kiệm năng lượng."),
                ],
            },
            {
                "heading": "4. Hoạt động 4: Luyện tập — Bảo tồn chim hoang dã & Kiểm tra nhanh (10 phút — Slide 9 đến Slide 12)",
                "goal": "Đề xuất ý tưởng AI bảo tồn chim hoang dã theo 4 bước và củng cố 2 câu trắc nghiệm.",
                "content": "Làm cá nhân bài Luyện tập trang 31 (Slide 9 – 10) và 2 câu trắc nghiệm (Slide 11 – 12).",
                "product": "Phương án 4 bước cho bài toán bảo tồn chim và đáp án trắc nghiệm.",
                "left_steps": [
                    ("Bước 1. Giao nhiệm vụ (1 phút — Slide 9): ", "HS làm cá nhân 3 phút bài toán Bảo tồn chim hoang dã (kèm ý mở rộng ban đêm/tán lá rậm)."),
                    ("Bước 2. Thực hiện nhiệm vụ (3 phút): ", "HS viết câu trả lời vào vở."),
                    ("Bước 3. Báo cáo & Chốt (3 phút — Slide 10): ", "Gọi 2 – 3 HS chia sẻ → GV bấm chốt 3 thẻ trên Slide 10."),
                    ("Bước 4. Kiểm tra nhanh (3 phút — Slide 11, 12): ", "HS chọn đáp án Câu 1, Câu 2 → GV bấm hiện đáp án."),
                ],
                "right_items": [
                    ("Chốt Luyện tập (Slide 10 – 12):", "", True),
                    ("- ", "Dữ liệu: Ảnh/video, âm thanh tiếng hót, GPS → AI Thị giác + Xử lí âm thanh → Thống kê & cảnh báo kiểm lâm."),
                    ("- ", "Trắc nghiệm: Câu 1: B   |   Câu 2: A"),
                ],
            },
            {
                "heading": "5. Hoạt động 5: Vận dụng thực tiễn & Dặn dò (7 phút — Slide 13, 14)",
                "goal": "Phác thảo ý tưởng AI giải quyết một vấn đề cụ thể tại trường học hoặc địa phương.",
                "content": "Phác thảo tên ý tưởng tại lớp (Slide 13) và hoàn thiện 4 bước ở nhà (Slide 14).",
                "product": "Tên ý tưởng tại lớp và bản trình bày 4 bước ở nhà.",
                "left_steps": [
                    ("Bước 1. Giao nhiệm vụ (1 phút — Slide 13): ", "HS chọn 1 vấn đề gần gũi tại trường/địa phương và phác thảo tên ý tưởng trong 2 phút."),
                    ("Bước 2. Thực hiện nhiệm vụ (2 phút): ", "HS ghi nhanh tên ý tưởng ra vở."),
                    ("Bước 3. Chia sẻ nhanh (2 phút — Slide 13): ", "Gọi 2 HS chia sẻ; GV nhận xét độ khả thi."),
                    ("Bước 4. Tổng kết & Dặn dò (2 phút — Slide 14): ", "GV chốt thông điệp và giao hoàn thiện 4 bước, đọc trước Bài 10."),
                ],
                "right_items": [("Thông điệp (Slide 14):", "", True), ("- ", "“Ý tưởng AI xuất sắc kết hợp sự quan sát thực tế, tư duy sáng tạo và nguyên tắc khả thi!”")],
            },
        ],
        "time_note": "Tổng thời gian giảng dạy 42 phút (4 + 10 + 11 + 10 + 7), dự phòng 3 phút — vừa khít 1 tiết 45 phút.",
        "worksheet_title": "PHỤ LỤC: PHIẾU HỌC TẬP SỐ 1 (DÙNG CHO HOẠT ĐỘNG 3 — 4 PHÚT)",
        "worksheet_rows": [
            ("Nhóm: ............................   Lớp: 9....", "Dự án: Phao nổi thông minh xử lí rác hồ nước"),
            ("1. Vấn đề cần giải quyết & Dữ liệu đầu vào:", "....................................................................."),
            ("2. Công nghệ AI sử dụng & Hành động thông minh:", "....................................................................."),
            ("3. Làm sao tránh vớt nhầm cá, vịt & đảm bảo tính khả thi?", "....................................................................."),
        ],
    }, docx_path)
    return docx_path, pptx_path


# =============================================================================
# BÀI 10: CÁCH CẢI THIỆN DỮ LIỆU, NÂNG CAO CHẤT LƯỢNG SẢN PHẨM AI (SGK 33-35)
# =============================================================================
def build_bai_10():
    pptx_name = "AI09.10_Bai10_Cach_cai_thien_du_lieu_nang_cao_chat_luong_AI_1Tiet.pptx"
    docx_name = "AI09.10_Bai10_Cach_cai_thien_du_lieu_nang_cao_chat_luong_AI_KHBD_1Tiet.docx"
    pptx_path, docx_path = os.path.join(OUT_DIR, pptx_name), os.path.join(OUT_DIR, docx_name)
    img1 = os.path.join(ASSET_DIR, "ill_b10_01_3errors.png")
    img2 = os.path.join(ASSET_DIR, "ill_b10_02_table_ns08.png")

    prs = new_prs()
    src = "SGK Giáo dục Trí tuệ nhân tạo 9, trang 33 – 35"

    build_cover_slide(
        prs,
        title="BÀI 10. CẢI THIỆN DỮ LIỆU, NÂNG CAO CHẤT LƯỢNG AI",
        subtitle="3 Lỗi dữ liệu thô • Thực hành làm sạch NS01–NS08 • Xử lí bộ 1.000 ảnh",
        objectives=[
            "Trình bày được 3 loại lỗi phổ biến của dữ liệu thô (trùng lặp, khuyết thiếu, sai/nhầm nhãn) và tác hại.",
            "Thực hành phát hiện và đề xuất cách làm sạch bảng 8 mẫu nông sản (NS01 – NS08).",
            "Vận dụng làm sạch bộ dữ liệu 1.000 ảnh trái cây và dữ liệu cá nhân trong học tập, đời sống.",
        ],
        source_text=src,
        notes_text="SLIDE 1 — MỞ ĐẦU (1p): Giới thiệu Bài 10 và 3 mục tiêu cốt lõi. Tổng 42p dạy + 3p dự phòng.",
        accent=ORANGE_BRIGHT,
    )

    build_prompt_hint_slide(
        prs,
        badge="HOẠT ĐỘNG 1 • KHỞI ĐỘNG (3 PHÚT)",
        title="“Đầu vào rác thì đầu ra rác” (Garbage In, Garbage Out)",
        slide_num=2,
        prompt_label="CÂU HỎI KHỞI ĐỘNG (1 PHÚT):",
        prompt_text="Nếu ta đưa cho AI phân loại trái cây một bảng dữ liệu có ảnh bị nhòe tối đen, có quả ớt lại ghi nhầm nhãn là “cà chua”, thì AI học xong sẽ phân loại ra sao?",
        hint_title="ĐỊNH HƯỚNG BÀI HỌC:",
        hint_items=[
            "AI sẽ học nhầm đặc trưng và phân loại sai hàng loạt khi đưa vào sử dụng thực tế!",
            "Trước khi huấn luyện AI, bước quan trọng nhất là làm sạch dữ liệu thô thành “dữ liệu chuẩn”.",
        ],
        badge_bg=BLUE, source_text="Mở đầu Bài 10, SGK trang 33",
        notes_text="SLIDE 2 — KHỞI ĐỘNG (3p): Gọi 2 HS trả lời nhanh → Click 1 hiện định hướng → Vào Hoạt động 2.",
    )

    build_image_task_slide(
        prs,
        badge="HOẠT ĐỘNG 2 • KHÁM PHÁ 1 (10 PHÚT)",
        title="Ba lỗi phổ biến của dữ liệu thô và giải pháp làm sạch",
        slide_num=3,
        img_path=img1,
        img_caption="Làm sạch dữ liệu thô: Loại trùng lặp  •  Xử lí khuyết thiếu  •  Sửa dữ liệu / gán nhãn lại",
        task_title="NHIỆM VỤ CÁ NHÂN (3 PHÚT — ĐỌC MỤC 1, SGK TRANG 33):",
        task_lines=[
            "1. Nêu tác hại của từng loại lỗi: Dữ liệu trùng lặp, Dữ liệu bị thiếu và Dữ liệu sai/gán nhãn sai.",
            "2. Tại sao khi gặp ô trống (dữ liệu thiếu), việc máy tự điền số 0 lại làm sai lệch tính toán thống kê?",
        ],
        badge_bg=NAVY, task_bg=BLUE_BG, task_acc=BLUE,
        source_text="Mục 1, SGK trang 33",
        notes_text="SLIDE 3 — KHÁM PHÁ 1 (4p: 1p giao + 3p cá nhân đọc trang 33). Click 1, 2 hiện chú thích & câu hỏi.",
    )

    build_three_cards_slide(
        prs,
        badge="HOẠT ĐỘNG 2 • PHÂN TÍCH TÁC HẠI (3 PHÚT)",
        title="Vì sao phải loại bỏ ngay 3 lỗi dữ liệu thô này?",
        slide_num=4,
        cards=[
            ("TRÙNG LẶP", "Gây lãng phí bộ nhớ và khiến AI “học lệch” (quá thiên về các mẫu bị lặp nhiều lần).", ORANGE_BG, ORANGE_BRIGHT),
            ("BỊ THIẾU (Ô TRỐNG)", "Nếu tự điền số 0 sẽ kéo tụt giá trị trung bình, làm sai lệch hoàn toàn phép tính thống kê.", BLUE_BG, BLUE),
            ("SAI / GÁN NHÃN SAI", "Nhãn là “đáp án mẫu” cho AI học — đáp án sai thì AI chắc chắn dự đoán sai bản chất sự vật!", RED_BG, RED),
        ],
        source_text="SGK trang 33",
        notes_text="SLIDE 4 — BÁO CÁO (3p): Gọi 2 HS giải thích → Click 1, 2, 3 chốt tác hại từng lỗi.",
    )

    build_ghibai_rows_slide(
        prs,
        badge="✎ GHI BÀI • PHẦN 1 (3 PHÚT)",
        title="1. Ba biện pháp cải thiện dữ liệu thô thành dữ liệu chuẩn",
        slide_num=5,
        rows=[
            ("• Dữ liệu trùng lặp: ", "Xóa các bản ghi lặp lại, chỉ giữ 1 đại diện chuẩn xác để tránh “học lệch” và tốn bộ nhớ.", ORANGE_BG, ORANGE_BRIGHT),
            ("• Dữ liệu bị thiếu: ", "Thu thập đo bổ sung thông tin; nếu không thể khôi phục thì xóa bỏ dòng dữ liệu khuyết.", BLUE_BG, BLUE),
            ("• Dữ liệu sai / Gán nhãn sai: ", "Kiểm tra tính logic giữa các thuộc tính với nhãn rồi sửa đổi, gán nhãn lại cho đúng thực tế.", RED_BG, RED),
        ],
        source_text="SGK trang 33",
        notes_text="SLIDE 5 — ✎ GHI BÀI PHẦN 1 (3p): Click 1, 2, 3 hiện 3 biện pháp cho HS ghi vở.",
    )

    build_image_task_slide(
        prs,
        badge="HOẠT ĐỘNG 3 • THỰC HÀNH PHÂN TÍCH (11 PHÚT)",
        title="Thực hành làm sạch bảng 8 mẫu nông sản (NS01 – NS08)",
        slide_num=6,
        img_path=img2,
        img_caption="Bảng dữ liệu thô 8 mẫu trái cây của Hợp tác xã (SGK trang 34)",
        task_title="THẢO LUẬN CẶP ĐÔI (4 PHÚT — PHIẾU HỌC TẬP SỐ 1, SGK TRANG 34):",
        task_lines=[
            "1. Tìm mẫu bị trùng lặp hoàn toàn và các mẫu bị khuyết thiếu dữ liệu → Đề xuất cách xử lí.",
            "2. Phát hiện điểm vô lí ở mẫu NS06 và giải thích vì sao phải sửa nhãn thành “Táo” chứ không phải “Xoài”?",
        ],
        badge_bg=NAVY, task_bg=ORANGE_BG, task_acc=ORANGE_BRIGHT,
        source_text="Mục 2, SGK trang 34",
        notes_text="SLIDE 6 — THỰC HÀNH BẢNG NS01–NS08 (6p: 2p giao + 4p cặp đôi). Click 1, 2 hiện chú thích & câu hỏi.",
    )

    build_three_cards_slide(
        prs,
        badge="HOẠT ĐỘNG 3 • CHỐT BẢNG NS01 – NS08 (3 PHÚT)",
        title="Đáp án chuẩn hóa bảng dữ liệu nông sản (SGK trang 34)",
        slide_num=7,
        cards=[
            ("MẪU TRÙNG LẶP", "NS04 trùng hoàn toàn với NS01 (150g, Đỏ, 7,5 cm, Táo) → Xóa bỏ mẫu NS04.", ORANGE_BG, ORANGE_BRIGHT),
            ("MẪU KHUYẾT THIẾU", "NS02 thiếu đường kính; NS07 thiếu khối lượng → Đo bổ sung; nếu không đo lại được thì xóa dòng.", BLUE_BG, BLUE),
            ("MẪU SAI NHÃN", "NS06 nặng 155g, màu đỏ, rộng 7,4 cm — khớp đặc trưng Táo (không thể là Dưa hấu/Xoài vàng) → Gán lại “Táo”.", RED_BG, RED),
        ],
        bottom_lead="NGUYÊN TẮC KIỂM TRA NHÃN: ",
        bottom_body="Luôn đối chiếu logic giữa các thuộc tính (khối lượng, màu sắc, kích thước) với nhãn phân loại!",
        source_text="SGK trang 34",
        notes_text="SLIDE 7 — CHỐT ĐÁP ÁN NS01–NS08 (3p): Gọi 1–2 cặp báo cáo → Click 1, 2, 3, 4 chốt.",
    )

    build_ghibai_two_boxes_slide(
        prs,
        badge="✎ GHI BÀI • PHẦN 2 (2 PHÚT)",
        title="2. Quy trình kiểm tra & làm sạch một bảng dữ liệu thực tế",
        slide_num=8,
        box1_title="3 BƯỚC RÀ SOÁT DỮ LIỆU TRƯỚC KHI HUẤN LUYỆN AI",
        box1_items=[
            ("1. Quét trùng lặp: ", "Xóa các dòng giống hệt nhau (ví dụ NS04 trùng NS01)."),
            ("2. Quét ô trống: ", "Bổ sung số liệu thiếu hoặc loại bỏ dòng hỏng (NS02, NS07)."),
            ("3. Quét logic nhãn: ", "Đối chiếu thuộc tính với nhãn để sửa nhãn sai (NS06 → Táo)."),
        ],
        box2_title="PHẨM CHẤT CẦN CÓ KHI LÀM VIỆC VỚI DỮ LIỆU",
        box2_items=[
            ("• Cẩn thận, tỉ mỉ, chính xác: ", "Một sai lệch nhỏ trong dữ liệu mẫu có thể làm sai hàng nghìn dự đoán của AI."),
        ],
        source_text="SGK trang 34",
        notes_text="SLIDE 8 — ✎ GHI BÀI PHẦN 2 (2p): Click 1, 2 hiện 2 khung cho HS ghi vở.",
    )

    build_prompt_hint_slide(
        prs,
        badge="HOẠT ĐỘNG 4 • LUYỆN TẬP (10 PHÚT)",
        title="Xử lí bộ dữ liệu 1.000 ảnh trái cây của trang trại (SGK trang 35)",
        slide_num=9,
        prompt_label="NHIỆM VỤ CÁ NHÂN (3 PHÚT — LUYỆN TẬP TRANG 35 SGK):",
        prompt_text="Trang trại thu thập 1.000 bức ảnh phân loại trái cây: có 100 ảnh bị nhòe, tối đen không nhìn rõ và 50 ảnh quả ớt đỏ gán nhầm thành “cà chua chín”. Hãy hướng dẫn trang trại cách làm sạch bộ dữ liệu này.",
        hint_title="CÂU HỎI TƯ DUY MỞ RỘNG:",
        hint_items=[
            "Tại sao với 100 ảnh nhòe tối đen ta phải loại bỏ chứ không nên cố đoán để gán nhãn?",
            "Với 850 ảnh rõ nét còn lại, ta cần kiểm tra thêm lỗi gì trước khi đưa vào huấn luyện AI?",
        ],
        badge_bg=ORANGE_BRIGHT, source_text="Phần Luyện tập, SGK trang 35",
        notes_text="SLIDE 9 — LUYỆN TẬP (4p: 1p giao + 3p cá nhân). Click 1 hiện câu hỏi gợi mở.",
    )

    build_three_cards_slide(
        prs,
        badge="HOẠT ĐỘNG 4 • CHỐT BÀI TOÁN 1.000 ẢNH (3 PHÚT)",
        title="Hướng dẫn làm sạch bộ 1.000 ảnh trái cây chuẩn xác",
        slide_num=10,
        cards=[
            ("100 ẢNH NHÒE, TỐI ĐEN", "Loại bỏ hoàn toàn! Cố đoán nhãn cho ảnh hỏng sẽ làm nhiễu mô hình, khiến AI học đặc trưng sai.", RED_BG, RED),
            ("50 ẢNH ỚT GÁN NHẦM", "Đính chính và gán nhãn lại thành “ớt đỏ” để trả đúng đáp án mẫu cho AI học.", ORANGE_BG, ORANGE_BRIGHT),
            ("850 ẢNH CÒN LẠI", "Kiểm tra rà soát xem có ảnh nào bị chụp/lưu trùng lặp hoàn toàn không để xóa trùng trước khi huấn luyện.", GREEN_BG, GREEN),
        ],
        source_text="SGK trang 35",
        notes_text="SLIDE 10 — CHỐT BÀI 1.000 ẢNH (3p): Gọi 2 HS trình bày → Click 1, 2, 3 chốt.",
    )

    build_mcq_slide(
        prs,
        badge="HOẠT ĐỘNG 4 • KIỂM TRA NHANH (CÂU 1/2)",
        title="Câu 1: Xử lí dữ liệu khuyết thiếu đúng cách",
        slide_num=11,
        question="Khi phát hiện một số dòng dữ liệu bị thiếu thông tin khối lượng (ô trống), cách xử lí nào sau đây là SAI?",
        options=[
            ("A.", "Tiến hành đo lại mẫu vật để điền bổ sung giá trị chính xác."),
            ("B.", "Xóa bỏ dòng dữ liệu khuyết nếu không thể tìm lại mẫu vật để đo."),
            ("C.", "Tự động điền tất cả các ô trống bằng số 0 cho nhanh."),
            ("D.", "Ghi chú và rà soát lại quy trình thu thập để tránh thiếu sót lần sau."),
        ],
        ans_letter="C",
        ans_explain="Điền tùy tiện số 0 vào ô trống khối lượng sẽ làm sai lệch hoàn toàn phép tính trung bình và mô hình AI.",
        source_text="Câu hỏi củng cố Bài 10",
        notes_text="SLIDE 11 — CÂU 1 (1,5p): HS chọn nhanh → Click 1 hiện Đáp án C.",
    )

    build_mcq_slide(
        prs,
        badge="HOẠT ĐỘNG 4 • KIỂM TRA NHANH (CÂU 2/2)",
        title="Câu 2: Tác hại của dữ liệu trùng lặp",
        slide_num=12,
        question="Nếu trong tập dữ liệu huấn luyện có quá nhiều bản ghi trùng lặp của một loại trái cây, điều gì sẽ xảy ra?",
        options=[
            ("A.", "Mô hình AI bị lãng phí bộ nhớ và dễ gặp hiện tượng “học lệch”."),
            ("B.", "Mô hình AI tự động thông minh hơn và chạy nhanh gấp đôi."),
            ("C.", "Các ảnh bị nhòe sẽ tự động trở nên sắc nét hơn."),
            ("D.", "Không có bất kì ảnh hưởng nào đến chất lượng mô hình AI."),
        ],
        ans_letter="A",
        ans_explain="Dữ liệu trùng lặp làm mô hình ưu tiên quá mức các mẫu lặp, gây “học lệch” và tốn tài nguyên.",
        source_text="Câu hỏi củng cố Bài 10",
        notes_text="SLIDE 12 — CÂU 2 (1,5p): HS chọn nhanh → Click 1 hiện Đáp án A.",
    )

    build_vandung_slide(
        prs,
        badge="HOẠT ĐỘNG 5 • VẬN DỤNG (7 PHÚT)",
        title="Làm sạch dữ liệu trong đời sống và các môn học quanh em",
        slide_num=13,
        task_label="NHIỆM VỤ VẬN DỤNG (Chọn nhanh 1 bộ dữ liệu 2 phút tại lớp, hoàn thiện ở nhà):",
        task_text="Khảo sát 1 bộ dữ liệu nhỏ quanh em (Danh bạ điện thoại, thư viện ảnh, bảng số liệu Địa lí/Lịch sử...). Chỉ ra ít nhất 1 lỗi (trùng lặp, thiếu, sai) và nêu cách cải thiện.",
        left_title="VÍ DỤ QUEN THUỘC",
        left_items=[
            "Danh bạ lưu 1 người thành 2 – 3 số trùng nhau → Gộp/xóa trùng.",
            "Bảng số liệu dân số môn Địa lí bị thiếu năm 2022 → Tra cứu bổ sung.",
            "Thư viện ảnh có nhiều ảnh chụp mờ, trùng lặp → Xóa ảnh hỏng.",
        ],
        right_title="LỢI ÍCH CỦA TƯ DUY LÀM SẠCH",
        right_items=[
            "Quản lí thông tin cá nhân khoa học, tìm kiếm cực nhanh.",
            "Tính toán số liệu học tập chính xác, không sai sót.",
            "Rèn tính cẩn thận — nền tảng của khoa học dữ liệu.",
        ],
        source_text="Hoạt động Vận dụng, KHBD Bài 10",
        notes_text="SLIDE 13 — VẬN DỤNG (5p: 1p giao + 2p suy nghĩ + 2p gọi 2 HS chia sẻ). Click 1, 2 hiện ví dụ & lợi ích.",
    )

    build_summary_hw_slide(
        prs,
        message_text="“Dữ liệu sạch tạo nên AI thông minh!\nCẩn thận làm sạch từng dòng dữ liệu là chìa khóa nâng cao chất lượng mọi sản phẩm AI.”",
        hw_items=[
            ("1. Hoàn thiện bài Vận dụng: ", "Ghi vào vở 1 bộ dữ liệu quanh em, lỗi phát hiện được và cách em đã làm sạch."),
            ("2. Ôn tập kiến thức: ", "Ghi nhớ 3 loại lỗi dữ liệu thô và 3 biện pháp làm sạch chuẩn xác."),
            ("3. Chuẩn bị bài mới: ", "Đọc trước Bài 11: Con người dẫn dắt AI."),
        ],
        source_text=src,
        notes_text="SLIDE 14 — TỔNG KẾT & DẶN DÒ (2p + 3p dự phòng toàn tiết). Click 1 hiện BTVN.",
    )

    finalize_and_save_pptx(prs, pptx_path)

    build_khbd_docx({
        "lesson_title": "Bài 10. Cách cải thiện dữ liệu, nâng cao chất lượng của sản phẩm AI",
        "pptx_filename": pptx_name,
        "sgk_pages": "trang 33 – 35",
        "knowledge": [
            "3 loại lỗi phổ biến của dữ liệu thô (trùng lặp, khuyết thiếu, sai/gán nhãn sai) và tác hại đối với mô hình AI.",
            "3 biện pháp cải thiện bộ dữ liệu thô thành dữ liệu chuẩn và vận dụng vào bảng mẫu NS01 – NS08, bộ 1.000 ảnh trái cây.",
        ],
        "competencies": [
            "Trình bày và áp dụng được các cách làm sạch bộ dữ liệu (xóa trùng lặp, bổ sung/loại bỏ khuyết thiếu, sửa/gán nhãn lại).",
        ],
        "qualities": [
            ("Cẩn thận, Chính xác & Tỉ mỉ: ", "Kiểm tra kĩ sự hợp lí giữa thuộc tính và nhãn để đảm bảo độ chuẩn xác của bộ dữ liệu."),
        ],
        "activities": [
            {
                "heading": "1. Hoạt động 1: Khởi động (4 phút — Slide 1, 2)",
                "goal": "Nhận thức tầm quan trọng của dữ liệu sạch theo nguyên lí “Đầu vào rác – Đầu ra rác”.",
                "content": "Trả lời nhanh tình huống ảnh nhòe và ớt ghi nhầm cà chua (Slide 2).",
                "product": "Ý kiến miệng của HS.",
                "left_steps": [
                    ("Bước 1. Chuyển giao nhiệm vụ (1 phút — Slide 1, 2): ", "GV nêu mục tiêu (Slide 1) và đặt câu hỏi mở đầu (Slide 2)."),
                    ("Bước 2. Thực hiện nhiệm vụ (1 phút): ", "HS suy nghĩ cá nhân."),
                    ("Bước 3. Báo cáo (1 phút): ", "Gọi 2 HS trả lời nhanh."),
                    ("Bước 4. Dẫn bài (1 phút): ", "GV dẫn vào 3 loại lỗi dữ liệu thô và cách làm sạch."),
                ],
                "right_items": [("Chốt mở đầu (Slide 2):", "", True), ("- ", "Dữ liệu đầu vào sai/hỏng sẽ khiến AI dự đoán sai hàng loạt.")],
            },
            {
                "heading": "2. Hoạt động 2: Khám phá 1 — 3 lỗi dữ liệu thô & Giải pháp (10 phút — Slide 3 đến Slide 5)",
                "goal": "Nêu được 3 loại lỗi dữ liệu thô, tác hại và biện pháp cải thiện tương ứng.",
                "content": "Đọc cá nhân mục 1 trang 33 SGK (Slide 3), phân tích tác hại (Slide 4) và ghi bài (Slide 5).",
                "product": "Câu trả lời cá nhân và phần ghi vở Mục 1.",
                "left_steps": [
                    ("Bước 1. Chuyển giao nhiệm vụ (1 phút — Slide 3): ", "HS đọc mục 1 trang 33 SGK trong 3 phút, nêu 3 lỗi, tác hại và lí do không được điền số 0 vào ô trống."),
                    ("Bước 2. Thực hiện nhiệm vụ (3 phút): ", "HS đọc SGK và ghi ý chính."),
                    ("Bước 3. Báo cáo, thảo luận (3 phút — Slide 4): ", "Gọi 2 HS trình bày → GV bấm chốt tác hại trên Slide 4."),
                    ("Bước 4. Ghi bài (3 phút — Slide 5): ", "GV bấm hiện ✎ GHI BÀI Phần 1 trên Slide 5."),
                ],
                "right_items": [
                    ("✎ GHI BÀI — 1. Ba biện pháp làm sạch (Slide 5):", "", True),
                    ("- Trùng lặp: ", "Xóa bản ghi lặp, giữ 1 đại diện chuẩn."),
                    ("- Bị thiếu: ", "Đo bổ sung hoặc xóa dòng khuyết không khôi phục được."),
                    ("- Sai nhãn: ", "Kiểm tra logic thuộc tính và gán nhãn lại cho đúng."),
                ],
            },
            {
                "heading": "3. Hoạt động 3: Thực hành phân tích — Bảng 8 mẫu NS01 – NS08 (11 phút — Slide 6 đến Slide 8)",
                "goal": "Phát hiện và đề xuất cách xử lí chuẩn xác cho từng mẫu lỗi trong bảng NS01 – NS08.",
                "content": "Thảo luận cặp đôi bảng trang 34 SGK (Slide 6 — Phiếu học tập số 1), chốt đáp án (Slide 7) và ghi bài (Slide 8).",
                "product": "Phiếu học tập số 1 và phần ghi vở Mục 2.",
                "left_steps": [
                    ("Bước 1. Chuyển giao nhiệm vụ (2 phút — Slide 6): ", "GV chiếu bảng NS01 – NS08 (Slide 6), giao cặp đôi tìm mẫu trùng, mẫu thiếu và mẫu sai nhãn trong 4 phút."),
                    ("Bước 2. Thực hiện nhiệm vụ (4 phút): ", "Các cặp đối chiếu thuộc tính Khối lượng, Màu sắc, Đường kính với Nhãn."),
                    ("Bước 3. Báo cáo, thảo luận (3 phút — Slide 7): ", "Gọi 2 cặp trình bày → GV bấm hiện đáp án chuẩn trên Slide 7."),
                    ("Bước 4. Ghi bài (2 phút — Slide 8): ", "GV bấm hiện ✎ GHI BÀI Phần 2 trên Slide 8."),
                ],
                "right_items": [
                    ("Đáp án NS01 – NS08 (Slide 7):", "", True),
                    ("- Trùng lặp: ", "NS04 trùng NS01 → Xóa NS04."),
                    ("- Khuyết thiếu: ", "NS02, NS07 → Đo bổ sung hoặc xóa dòng."),
                    ("- Sai nhãn: ", "NS06 (155g, Đỏ, 7,4cm) → Gán lại “Táo”."),
                ],
            },
            {
                "heading": "4. Hoạt động 4: Luyện tập — Bộ 1.000 ảnh & Kiểm tra nhanh (10 phút — Slide 9 đến Slide 12)",
                "goal": "Xử lí đúng tình huống 1.000 ảnh trái cây (SGK trang 35) và trả lời 2 câu trắc nghiệm.",
                "content": "Làm cá nhân bài tập trang 35 (Slide 9 – 10) và 2 câu trắc nghiệm nhanh (Slide 11 – 12).",
                "product": "Phương án làm sạch 1.000 ảnh và đáp án trắc nghiệm.",
                "left_steps": [
                    ("Bước 1. Giao nhiệm vụ (1 phút — Slide 9): ", "HS làm cá nhân 3 phút bài toán 1.000 ảnh trang trại (100 ảnh nhòe + 50 ảnh ớt gán nhầm cà chua)."),
                    ("Bước 2. Thực hiện nhiệm vụ (3 phút): ", "HS ghi phương án xử lí vào vở."),
                    ("Bước 3. Báo cáo & Chốt (3 phút — Slide 10): ", "Gọi 2 HS trình bày → GV bấm chốt 3 thẻ trên Slide 10."),
                    ("Bước 4. Kiểm tra nhanh (3 phút — Slide 11, 12): ", "HS chọn đáp án Câu 1, Câu 2 → GV bấm hiện đáp án."),
                ],
                "right_items": [
                    ("Chốt Luyện tập (Slide 10 – 12):", "", True),
                    ("- ", "Xóa 100 ảnh nhòe; gán lại 50 ảnh thành “ớt đỏ”; rà soát xóa trùng ở 850 ảnh còn lại."),
                    ("- ", "Trắc nghiệm: Câu 1: C   |   Câu 2: A"),
                ],
            },
            {
                "heading": "5. Hoạt động 5: Vận dụng thực tiễn & Dặn dò (7 phút — Slide 13, 14)",
                "goal": "Vận dụng tư duy làm sạch dữ liệu vào quản lí danh bạ, ảnh cá nhân và số liệu các môn học.",
                "content": "Chọn bộ dữ liệu khảo sát tại lớp (Slide 13) và hoàn thiện ở nhà (Slide 14).",
                "product": "Ý tưởng khảo sát tại lớp và bài ghi ở nhà.",
                "left_steps": [
                    ("Bước 1. Giao nhiệm vụ (1 phút — Slide 13): ", "HS chọn 1 bộ dữ liệu quanh mình (danh bạ, ảnh, bảng số liệu Địa lí...) để khảo sát lỗi."),
                    ("Bước 2. Thực hiện nhiệm vụ (2 phút): ", "HS ghi nhanh tên bộ dữ liệu dự kiến chọn."),
                    ("Bước 3. Chia sẻ nhanh (2 phút — Slide 13): ", "Gọi 2 HS chia sẻ ví dụ."),
                    ("Bước 4. Tổng kết & Dặn dò (2 phút — Slide 14): ", "GV chốt thông điệp và dặn hoàn thiện bài vận dụng, đọc trước Bài 11."),
                ],
                "right_items": [("Thông điệp (Slide 14):", "", True), ("- ", "“Dữ liệu sạch tạo nên AI thông minh!”")],
            },
        ],
        "time_note": "Tổng thời gian giảng dạy 42 phút (4 + 10 + 11 + 10 + 7), dự phòng 3 phút — vừa khít 1 tiết 45 phút.",
        "worksheet_title": "PHỤ LỤC: PHIẾU HỌC TẬP SỐ 1 (DÙNG CHO HOẠT ĐỘNG 3 — 4 PHÚT)",
        "worksheet_rows": [
            ("Cặp đôi: ............................   Lớp: 9....", "Bảng dữ liệu 8 mẫu nông sản NS01 – NS08"),
            ("1. Mẫu bị trùng lặp hoàn toàn & Cách xử lí:", "....................................................................."),
            ("2. Các mẫu bị khuyết thiếu & Cách xử lí:", "....................................................................."),
            ("3. Mẫu bị gán nhãn sai & Giải thích lí do sửa nhãn:", "....................................................................."),
        ],
    }, docx_path)
    return docx_path, pptx_path


if __name__ == "__main__":
    make_diagrams_9_10()
    for label, fn in [("Bai 9", build_bai_09), ("Bai 10", build_bai_10)]:
        d, p = fn()
        print(f"{label} -> {audit_pair(d, p)}")
