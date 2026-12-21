# -*- coding: utf-8 -*-
"""
Bien soan va dung dong bo PPTX (14 slide co hieu ung Fade + Notes) va KHBD (.docx)
cho Dot 1: Bai 3, Bai 4, Bai 5 — Giao duc Tri tue nhan tao 9 (1 tiet/bai).
"""
import os
import sys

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


# =============================================================================
# BÀI 3: THIÊN VỊ VÀ THÀNH KIẾN TRONG AI (SGK trang 11 - 13)
# =============================================================================
def build_bai_03():
    pptx_name = "AI09.03_Bai3_Thien_vi_va_thanh_kien_trong_AI_1Tiet.pptx"
    docx_name = "AI09.03_Bai3_Thien_vi_va_thanh_kien_trong_AI_KHBD_1Tiet.docx"
    pptx_path = os.path.join(OUT_DIR, pptx_name)
    docx_path = os.path.join(OUT_DIR, docx_name)
    img1 = os.path.join(ASSET_DIR, "ill_b3_01_bias_input.jpg")
    img2 = os.path.join(ASSET_DIR, "ill_b3_02_fair_ai.jpg")

    prs = new_prs()
    src = "SGK Giáo dục Trí tuệ nhân tạo 9, trang 11 – 13"

    # Slide 1
    build_cover_slide(
        prs,
        title="BÀI 3. THIÊN VỊ VÀ THÀNH KIẾN TRONG AI",
        subtitle="Đầu vào định hình đầu ra • Hậu quả xã hội • Giải pháp AI công bằng",
        objectives=[
            "Giải thích được bản chất và 2 nguyên nhân gây ra thiên vị, thành kiến trong AI.",
            "Phân tích được hậu quả xã hội khi AI thiên vị trong tài chính và tuyển dụng.",
            "Đề xuất được giải pháp đảm bảo sự công bằng và đạo đức khi phát triển, sử dụng AI.",
        ],
        source_text=src,
        notes_text="SLIDE 1 — MỞ ĐẦU (1p): Giới thiệu Bài 3 và 3 mục tiêu cốt lõi. Tổng thời lượng 42p dạy + 3p dự phòng.",
        accent=ORANGE_BRIGHT,
    )

    # Slide 2: Khởi động (3p)
    build_image_task_slide(
        prs,
        badge="HOẠT ĐỘNG 1 • KHỞI ĐỘNG (3 PHÚT)",
        title="Vì sao AI gán “Giám đốc” là nam và “Y tá” là nữ?",
        slide_num=2,
        img_path=img1,
        img_caption="Nguyên lí “Đầu vào định hình đầu ra”: Dữ liệu lệch → Kết quả AI bị lệch",
        task_title="CÂU HỎI KHỞI ĐỘNG (1 PHÚT — QUAN SÁT TRANG 11 SGK):",
        task_lines=[
            "Khi gõ tìm kiếm hình ảnh “Giám đốc điều hành”, AI chủ yếu hiện nam giới; gõ “Y tá”, AI chủ yếu hiện nữ giới.",
            "Theo em, AI có tự sinh ra suy nghĩ phân biệt giới tính hay do đâu mà có kết quả như vậy?",
        ],
        badge_bg=BLUE, task_bg=BLUE_BG, task_acc=BLUE,
        source_text="Phần Mở đầu, SGK trang 11",
        notes_text="SLIDE 2 — KHỞI ĐỘNG (3p): Click 1 hiện nguyên lí; Click 2 hiện câu hỏi. Gọi 2 HS trả lời nhanh → Dẫn vào Hoạt động 2.",
    )

    # Slide 3: Khám phá 1 — Khái niệm & 2 nguyên nhân (Nhiệm vụ cặp đôi)
    build_prompt_hint_slide(
        prs,
        badge="HOẠT ĐỘNG 2 • KHÁM PHÁ 1 (10 PHÚT)",
        title="Tìm hiểu nguyên nhân gây thiên vị và thành kiến trong AI",
        slide_num=3,
        prompt_label="THẢO LUẬN CẶP ĐÔI (3 PHÚT — ĐỌC MỤC 1, SGK TRANG 11 – 12):",
        prompt_text="1. Tại sao AI tự động gán hình ảnh Giám đốc là nam, Y tá là nữ?\n2. Nêu 2 nguyên nhân chính dẫn đến thiên vị và thành kiến trong các quyết định của AI.",
        hint_title="GỢI Ý TƯ DUY TỪ THỰC TẾ:",
        hint_items=[
            "Nếu AI tuyển dụng học từ dữ liệu 10 năm trước (90% quản lí là nam), AI sẽ chấm điểm ứng viên nữ ra sao?",
            "Chú ý hai yếu tố tác động: Tập dữ liệu lịch sử đầu vào và Đội ngũ kĩ sư thiết kế AI.",
        ],
        badge_bg=NAVY,
        source_text="Mục 1 Khám phá, SGK trang 11 – 12",
        notes_text="SLIDE 3 — GIAO NHIỆM VỤ KHÁM PHÁ 1 (4p: 1p giao + 3p cặp đôi). Click 1 hiện gợi ý khi HS cần hỗ trợ.",
    )

    # Slide 4: Báo cáo & Chốt Nguyên nhân
    build_two_cols_conclusion_slide(
        prs,
        badge="HOẠT ĐỘNG 2 • PHÂN TÍCH NGUYÊN NHÂN (3 PHÚT)",
        title="Hai nguyên nhân gốc rễ tạo ra thiên vị trong AI",
        slide_num=4,
        left_title="1. DỮ LIỆU HUẤN LUYỆN LỆCH CHUẨN",
        left_items=[
            "Dữ liệu lịch sử thiếu cân bằng giữa các nhóm đối tượng.",
            "Chứa sẵn các định kiến xã hội cũ của con người trong quá khứ.",
            "AI học máy móc và khuếch đại lại đúng định kiến đó.",
        ],
        right_title="2. GÓC NHÌN HẠN HẸP CỦA NGƯỜI TẠO AI",
        right_items=[
            "Đội ngũ kĩ sư thiếu sự đa dạng về giới tính, vùng miền, độ tuổi.",
            "Định kiến vô thức lọt vào cách gán nhãn và chọn tiêu chí.",
            "Chưa thử nghiệm đầy đủ trên mọi nhóm người dùng.",
        ],
        concl_lead="BẢN CHẤT CỐT LÕI: ",
        concl_body="AI không có cảm xúc hay ác ý; mọi thiên vị của AI đều bắt nguồn từ nguyên lí “Đầu vào định hình đầu ra”.",
        source_text="SGK trang 11 – 12",
        notes_text="SLIDE 4 — BÁO CÁO & ĐỐI CHIẾU (3p): Mời 2 cặp báo cáo → Click 1, 2 hiện 2 nguyên nhân → Click 3 chốt bản chất.",
    )

    # Slide 5: ✎ GHI BÀI (Phần 1)
    build_ghibai_two_boxes_slide(
        prs,
        badge="✎ GHI BÀI • PHẦN 1 (3 PHÚT)",
        title="1. Bản chất và nguyên nhân thiên vị trong AI",
        slide_num=5,
        box1_title="BẢN CHẤT THIÊN VỊ & THÀNH KIẾN TRONG AI",
        box1_items=[
            ("• Không tự sinh ra: ", "AI không tự có thành kiến mà phản chiếu và khuếch đại định kiến vốn có trong dữ liệu đầu vào (“Đầu vào định hình đầu ra”)."),
        ],
        box2_title="HAI NGUYÊN NHÂN CHÍNH",
        box2_items=[
            ("1. Dữ liệu huấn luyện: ", "Bị lệch chuẩn, thiếu cân bằng hoặc chứa sẵn định kiến xã hội cũ."),
            ("2. Đội ngũ phát triển: ", "Góc nhìn hạn hẹp, mang định kiến vô thức và thiếu thử nghiệm đa dạng."),
        ],
        source_text="SGK trang 11 – 12",
        notes_text="SLIDE 5 — ✎ GHI BÀI PHẦN 1 (3p): Click 1 hiện Bản chất → Click 2 hiện 2 Nguyên nhân để HS chép vở.",
    )

    # Slide 6: Khám phá 2 — Phân tích 2 tình huống hậu quả xã hội (2 dãy)
    build_image_two_cols_slide(
        prs,
        badge="HOẠT ĐỘNG 3 • KHÁM PHÁ 2 (11 PHÚT)",
        title="Phân tích hậu quả xã hội qua 2 tình huống thực tế",
        slide_num=6,
        img_path=img1,
        col1_title="DÃY 1 • TÌNH HUỐNG 1 (TÀI CHÍNH — TRANG 12)",
        col1_body="Đọc SGK (3 phút): Trong xét duyệt hạn mức tín dụng, nhóm đối tượng nào bị phân biệt đối xử? Nguyên nhân và hậu quả là gì?",
        col2_title="DÃY 2 • TÌNH HUỐNG 2 (TUYỂN DỤNG — TRANG 13)",
        col2_body="Đọc SGK (3 phút): Trong xét duyệt tuyển dụng tự động, nhóm nào bị đánh giá thấp? Nguyên nhân và hậu quả là gì?",
        source_text="Tình huống 1 & 2, SGK trang 12 – 13",
        notes_text="SLIDE 6 — THẢO LUẬN NHÓM 2 DÃY (5p: 2p giao + 3p làm Phiếu học tập số 1). Click 1 hiện Dãy 1; Click 2 hiện Dãy 2.",
    )

    # Slide 7: Báo cáo & Chốt Hậu quả xã hội
    build_two_cols_conclusion_slide(
        prs,
        badge="HOẠT ĐỘNG 3 • BÁO CÁO TÌNH HUỐNG (3 PHÚT)",
        title="Khi thuật toán thiên vị: Ai là người chịu thiệt?",
        slide_num=7,
        left_title="TÌNH HUỐNG 1 — TÍN DỤNG TÀI CHÍNH",
        left_items=[
            "Đối tượng chịu thiệt: Phụ nữ bị cấp hạn mức thấp hơn nam dù cùng tài sản.",
            "Nguyên nhân: Dữ liệu lịch sử mặc định nam giới là chủ tài chính.",
        ],
        right_title="TÌNH HUỐNG 2 — TUYỂN DỤNG NHÂN SỰ",
        right_items=[
            "Đối tượng chịu thiệt: Ứng viên một số tỉnh thành / vùng miền.",
            "Nguyên nhân: Dữ liệu cũ mang định kiến về giọng nói, nguyên quán.",
        ],
        concl_lead="HẬU QUẢ XÃ HỘI NGHIÊM TRỌNG: ",
        concl_body="Gây mất công bằng, tước đoạt cơ hội chính đáng của nhóm yếu thế và đào sâu bất bình đẳng xã hội.",
        source_text="SGK trang 12 – 13",
        notes_text="SLIDE 7 — BÁO CÁO (3p): Dãy 1 báo cáo → Click 1; Dãy 2 báo cáo → Click 2; hỏi mở rộng nếu nạn nhân không biết mình bị thuật toán thiên vị → Click 3 chốt hậu quả.",
    )

    # Slide 8: ✎ GHI BÀI (Phần 2) — Hậu quả & 3 Giải pháp AI công bằng
    build_ghibai_rows_slide(
        prs,
        badge="✎ GHI BÀI • PHẦN 2 (3 PHÚT)",
        title="2. Hậu quả xã hội và 3 giải pháp xây dựng AI công bằng",
        slide_num=8,
        rows=[
            ("• Hậu quả xã hội: ", "Tạo bất bình đẳng (tài chính, việc làm), củng cố định kiến cũ và tước cơ hội của nhóm yếu thế.", RED_BG, RED),
            ("• Giải pháp kĩ thuật: ", "Thu thập tập dữ liệu đa dạng, đầy đủ, cân bằng đại diện (giới tính, vùng miền, độ tuổi...).", BLUE_BG, BLUE),
            ("• Giải pháp con người: ", "Xây dựng đội ngũ phát triển đa dạng; con người luôn giám sát, kiểm định đạo đức và chịu trách nhiệm cuối cùng.", GREEN_BG, GREEN),
        ],
        source_text="SGK trang 12 – 13",
        notes_text="SLIDE 8 — ✎ GHI BÀI PHẦN 2 (3p): Click 1, 2, 3 hiện lần lượt Hậu quả và 2 nhóm giải pháp để HS ghi vở.",
    )

    # Slide 9: Luyện tập — Bài tập giọng nói vùng miền
    build_image_task_slide(
        prs,
        badge="HOẠT ĐỘNG 4 • LUYỆN TẬP (10 PHÚT)",
        title="Luyện tập: Cải tiến AI nhận diện giọng nói vùng miền",
        slide_num=9,
        img_path=img2,
        img_caption="Dữ liệu đa dạng + Đội ngũ đa góc nhìn + Con người giám sát = AI công bằng",
        task_title="THẢO LUẬN CẶP ĐÔI (3 PHÚT — LUYỆN TẬP TRANG 13 SGK):",
        task_lines=[
            "Một phần mềm AI tuyển dụng không nghe rõ giọng nói của ứng viên một số vùng miền.",
            "1. Nêu 2 hậu quả có thể xảy ra.   2. Đề xuất ít nhất 2 giải pháp giúp kĩ sư cải tiến công bằng hơn.",
        ],
        badge_bg=ORANGE_BRIGHT, task_bg=ORANGE_BG, task_acc=ORANGE_BRIGHT,
        source_text="Phần Luyện tập, SGK trang 13",
        notes_text="SLIDE 9 — GIAO BÀI TẬP LUYỆN TẬP (4p: 1p giao + 3p cặp đôi). Click 1 hiện chú thích hình; Click 2 hiện đề bài.",
    )

    # Slide 10: Chốt bài tập Luyện tập
    build_three_cards_slide(
        prs,
        badge="HOẠT ĐỘNG 4 • CHỐT LUYỆN TẬP (3 PHÚT)",
        title="Hậu quả và Giải pháp cho AI nhận diện giọng nói",
        slide_num=10,
        cards=[
            ("HẬU QUẢ", "Ứng viên giỏi ở vùng miền có giọng đặc trưng bị đánh trượt oan; doanh nghiệp bỏ lỡ nhân tài.", RED_BG, RED),
            ("GIẢI PHÁP DỮ LIỆU", "Bổ sung mẫu giọng nói đầy đủ từ mọi vùng miền, độ tuổi để huấn luyện lại mô hình AI.", BLUE_BG, BLUE),
            ("GIÁM SÁT CON NGƯỜI", "Không giao 100% quyền loại hồ sơ cho AI; chuyên viên nhân sự phải kiểm tra lại kết quả.", GREEN_BG, GREEN),
        ],
        source_text="SGK trang 13",
        notes_text="SLIDE 10 — CHỐT LUYỆN TẬP (3p): Gọi 2 cặp báo cáo trước → Bấm lần lượt Click 1, 2, 3 hiện 3 thẻ chốt.",
    )

    # Slide 11: Trắc nghiệm nhanh Câu 1
    build_mcq_slide(
        prs,
        badge="HOẠT ĐỘNG 4 • KIỂM TRA NHANH (CÂU 1/2)",
        title="Câu 1: Nguyên lí hình thành thiên vị trong hệ thống AI",
        slide_num=11,
        question="Vì sao hệ thống AI có thể đưa ra các quyết định mang tính thiên vị hoặc thành kiến?",
        options=[
            ("A.", "Vì AI có cảm xúc yêu ghét cá nhân giống như con người."),
            ("B.", "Vì dữ liệu huấn luyện bị lệch chuẩn hoặc mang sẵn định kiến xã hội cũ."),
            ("C.", "Vì máy tính chạy lâu ngày tự động thay đổi quy tắc đạo đức."),
            ("D.", "Vì người dùng không biết cách bật nguồn máy tính."),
        ],
        ans_letter="B",
        ans_explain="Theo nguyên lí “Đầu vào định hình đầu ra”, AI học và khuếch đại định kiến từ dữ liệu huấn luyện.",
        source_text="Câu hỏi củng cố Bài 3",
        notes_text="SLIDE 11 — CÂU 1 (1,5p): HS chọn nhanh → Click 1 hiện Đáp án B.",
    )

    # Slide 12: Trắc nghiệm nhanh Câu 2
    build_mcq_slide(
        prs,
        badge="HOẠT ĐỘNG 4 • KIỂM TRA NHANH (CÂU 2/2)",
        title="Câu 2: Vai trò của con người trước quyết định của AI",
        slide_num=12,
        question="Cách làm nào sau đây là ĐÚNG NHẤT khi ứng dụng AI trong tuyển dụng hoặc duyệt vay vốn?",
        options=[
            ("A.", "Giao toàn bộ 100% quyền quyết định cho AI để tiết kiệm thời gian."),
            ("B.", "Cấm hoàn toàn không dùng bất kì công nghệ AI nào."),
            ("C.", "Dùng dữ liệu đa dạng và luôn có con người giám sát, kiểm định lại kết quả."),
            ("D.", "Chỉ dùng dữ liệu cũ từ 20 năm trước để huấn luyện AI."),
        ],
        ans_letter="C",
        ans_explain="Con người phải là chủ thể giám sát đạo đức và chịu trách nhiệm cuối cùng về tính công bằng.",
        source_text="Câu hỏi củng cố Bài 3",
        notes_text="SLIDE 12 — CÂU 2 (1,5p): HS chọn nhanh → Click 1 hiện Đáp án C.",
    )

    # Slide 13: Vận dụng
    build_vandung_slide(
        prs,
        badge="HOẠT ĐỘNG 5 • VẬN DỤNG (7 PHÚT)",
        title="Phát hiện thiên vị trong ứng dụng AI quen thuộc",
        slide_num=13,
        task_label="NHIỆM VỤ CÁ NHÂN (3 PHÚT PHÁC THẢO NHANH TẠI LỚP):",
        task_text="Chọn 1 ứng dụng AI quen thuộc (dịch thuật, gợi ý TikTok/YouTube, nhận diện khuôn mặt...). Nêu 1 biểu hiện nghi ngờ thiên vị và đề xuất 1 cách sửa dữ liệu để công bằng hơn.",
        left_title="VÍ DỤ GỢI Ý NHANH",
        left_items=[
            "AI dịch “engineer” thành “anh ấy”, “nurse” thành “cô ấy”.",
            "Nhận diện khuôn mặt kém chính xác với một số nhóm tuổi/màu da.",
            "Thuật toán gợi ý chỉ lặp lại một kiểu nội dung cực đoan.",
        ],
        right_title="LƯU Ý CHO NGƯỜI DÙNG SỐ",
        right_items=[
            "Luôn kiểm chứng và phản biện kết quả do AI đưa ra.",
            "Mỗi lượt bấm “Thích” hay “Chia sẻ” đều góp dữ liệu cho AI học.",
            "Không lan truyền định kiến sai lệch trên mạng xã hội.",
        ],
        source_text="Hoạt động Vận dụng, KHBD Bài 3",
        notes_text="SLIDE 13 — VẬN DỤNG (5p: 1p giao + 2p phác thảo + 2p gọi 2 HS chia sẻ). Click 1 hiện Ví dụ; Click 2 hiện Lưu ý.",
    )

    # Slide 14: Tổng kết & Dặn dò
    build_summary_hw_slide(
        prs,
        message_text="“AI là tấm gương phản chiếu dữ liệu của loài người.\nĐể AI công bằng, con người phải xây dựng dữ liệu chuẩn mực và luôn giữ vai trò giám sát đạo đức!”",
        hw_items=[
            ("1. Hoàn thiện bài Vận dụng: ", "Viết ngắn gọn (5 – 6 dòng) về 1 ví dụ thiên vị AI và cách khắc phục vào vở bài tập."),
            ("2. Ôn tập kiến thức: ", "Nắm chắc nguyên lí “Đầu vào định hình đầu ra”, hậu quả và 3 giải pháp AI công bằng."),
            ("3. Chuẩn bị bài mới: ", "Đọc trước Bài 4: Định hướng học tập trong kỉ nguyên AI (SGK trang 14 – 16)."),
        ],
        source_text=src,
        notes_text="SLIDE 14 — TỔNG KẾT & DẶN DÒ (2p + 3p dự phòng toàn tiết). Click 1 hiện BTVN.",
    )

    finalize_and_save_pptx(prs, pptx_path)

    # KHBD Word
    build_khbd_docx({
        "lesson_title": "Bài 3. Thiên vị và thành kiến trong AI",
        "pptx_filename": pptx_name,
        "sgk_pages": "trang 11 – 13",
        "knowledge": [
            "Hiểu bản chất thiên vị, thành kiến trong AI theo nguyên lí “Đầu vào định hình đầu ra” và 2 nguyên nhân chính.",
            "Nhận biết hậu quả xã hội của AI thiên vị (tài chính, tuyển dụng) và 3 giải pháp xây dựng AI công bằng.",
        ],
        "competencies": [
            "Giải thích được các vấn đề thiên vị, thành kiến mà AI có thể gây ra đối với xã hội.",
            "Đề xuất được giải pháp kĩ thuật và giám sát con người để cải tiến ứng dụng AI công bằng hơn.",
        ],
        "qualities": [
            ("Trách nhiệm số & Công bằng: ", "Thận trọng, có tư duy phản biện trước kết quả AI; không lan truyền định kiến sai lệch trên không gian mạng."),
        ],
        "activities": [
            {
                "heading": "1. Hoạt động 1: Khởi động (4 phút — Slide 1, 2)",
                "goal": "Gợi mở hiện tượng thiên vị giới tính trong kết quả tìm kiếm AI và đặt vấn đề bài học.",
                "content": "Quan sát ví dụ Giám đốc – Y tá (trang 11 SGK / Slide 2) và trả lời nhanh câu hỏi gợi mở.",
                "product": "Câu trả lời miệng ban đầu của HS về lí do AI đưa ra kết quả lệch giới tính.",
                "left_steps": [
                    ("Bước 1. Chuyển giao nhiệm vụ (1 phút — Slide 1, 2): ", "GV nêu mục tiêu bài học (Slide 1), chiếu Slide 2 mô tả việc AI tìm kiếm gán Giám đốc là nam, Y tá là nữ và hỏi: “AI tự nghĩ ra định kiến đó hay do đâu?”"),
                    ("Bước 2. Thực hiện nhiệm vụ (1 phút): ", "HS quan sát hình minh họa nguyên lí Đầu vào – Đầu ra và suy nghĩ cá nhân."),
                    ("Bước 3. Báo cáo, thảo luận (1 phút): ", "GV gọi nhanh 2 HS trả lời miệng."),
                    ("Bước 4. Kết luận, dẫn vào bài (1 phút): ", "GV chốt: AI không có cảm xúc, mọi thiên vị đều có nguyên nhân cụ thể → Vào Hoạt động 2."),
                ],
                "right_items": [
                    ("Dự kiến câu trả lời HS:", "", True),
                    ("- ", "AI học từ ảnh và dữ liệu trên mạng vốn có nhiều giám đốc nam, y tá nữ hơn."),
                    ("- ", "Dẫn dắt vào nguyên lí “Đầu vào định hình đầu ra”."),
                ],
            },
            {
                "heading": "2. Hoạt động 2: Khám phá 1 — Bản chất và nguyên nhân thiên vị (10 phút — Slide 3 đến Slide 5)",
                "goal": "Giải thích được bản chất và 2 nguyên nhân chính gây thiên vị, thành kiến trong AI.",
                "content": "Thảo luận cặp đôi đọc Mục 1 (SGK trang 11 – 12 / Slide 3), báo cáo (Slide 4) và ghi bài (Slide 5).",
                "product": "Câu trả lời cặp đôi và phần ghi vở Mục 1.",
                "left_steps": [
                    ("Bước 1. Chuyển giao nhiệm vụ (1 phút — Slide 3): ", "GV giao cặp đôi đọc Mục 1 (trang 11 – 12 SGK) trong 3 phút, giải thích ví dụ Giám đốc – Y tá và chỉ ra 2 nguyên nhân gây thiên vị."),
                    ("Bước 2. Thực hiện nhiệm vụ (3 phút): ", "HS thảo luận cặp đôi; GV gợi ý tình huống AI tuyển dụng học từ dữ liệu 10 năm trước (90% quản lí nam)."),
                    ("Bước 3. Báo cáo, thảo luận (3 phút — Slide 4): ", "Gọi 2 cặp đôi báo cáo; GV bấm hiện 2 cột nguyên nhân và chốt bản chất trên Slide 4."),
                    ("Bước 4. Kết luận và Ghi bài (3 phút — Slide 5): ", "GV bấm hiện từng khung ✎ GHI BÀI trên Slide 5 cho HS chép vở."),
                ],
                "right_items": [
                    ("✎ GHI BÀI — 1. Bản chất & Nguyên nhân (Slide 5):", "", True),
                    ("- Bản chất: ", "AI không tự thiên vị mà phản chiếu, khuếch đại định kiến có sẵn trong dữ liệu đầu vào (“Đầu vào định hình đầu ra”)."),
                    ("- Nguyên nhân 1: ", "Dữ liệu huấn luyện lệch chuẩn, thiếu cân bằng hoặc chứa định kiến cũ."),
                    ("- Nguyên nhân 2: ", "Góc nhìn hạn hẹp, định kiến vô thức của đội ngũ phát triển AI."),
                ],
            },
            {
                "heading": "3. Hoạt động 3: Khám phá 2 — Hậu quả xã hội và Giải pháp (11 phút — Slide 6 đến Slide 8)",
                "goal": "Phân tích hậu quả xã hội qua 2 tình huống thực tế và rút ra giải pháp đảm bảo AI công bằng.",
                "content": "Thảo luận nhóm theo 2 dãy về Tình huống 1 và 2 (SGK trang 12 – 13 / Slide 6 — Phiếu học tập số 1), báo cáo (Slide 7) và ghi bài (Slide 8).",
                "product": "Phiếu học tập số 1 và phần ghi vở Mục 2.",
                "left_steps": [
                    ("Bước 1. Chuyển giao nhiệm vụ (2 phút — Slide 6): ", "GV chia 2 dãy thảo luận nhóm 4 HS trong 3 phút: Dãy 1 phân tích Tình huống 1 (tín dụng tài chính); Dãy 2 phân tích Tình huống 2 (tuyển dụng giọng nói/vùng miền)."),
                    ("Bước 2. Thực hiện nhiệm vụ (3 phút): ", "HS đọc trang 12 – 13 SGK và điền nhanh Phiếu học tập số 1."),
                    ("Bước 3. Báo cáo, thảo luận (3 phút — Slide 7): ", "Đại diện Dãy 1 và Dãy 2 trình bày; GV bấm hiện đối chiếu trên Slide 7 và chốt hậu quả xã hội."),
                    ("Bước 4. Kết luận và Ghi bài (3 phút — Slide 8): ", "GV bấm hiện Hậu quả xã hội và 2 nhóm giải pháp (dữ liệu đa dạng + con người giám sát) trên Slide 8 để HS ghi vở."),
                ],
                "right_items": [
                    ("✎ GHI BÀI — 2. Hậu quả & Giải pháp (Slide 8):", "", True),
                    ("- Hậu quả: ", "Gây bất bình đẳng trong tài chính, việc làm; củng cố định kiến cũ; tước cơ hội của nhóm yếu thế."),
                    ("- Giải pháp: ", "(1) Tập dữ liệu đa dạng, cân bằng; (2) Đội ngũ phát triển đa góc nhìn; (3) Con người luôn giám sát và chịu trách nhiệm cuối cùng."),
                ],
            },
            {
                "heading": "4. Hoạt động 4: Luyện tập — Cải tiến AI giọng nói & Kiểm tra nhanh (10 phút — Slide 9 đến Slide 12)",
                "goal": "Vận dụng kiến thức đề xuất giải pháp cho AI nhận diện giọng nói vùng miền và củng cố qua 2 câu trắc nghiệm.",
                "content": "Thảo luận cặp đôi bài Luyện tập trang 13 (Slide 9 – 10) và trả lời nhanh 2 câu trắc nghiệm (Slide 11 – 12).",
                "product": "2 hậu quả + 2 giải pháp cải tiến và đáp án 2 câu trắc nghiệm.",
                "left_steps": [
                    ("Bước 1. Giao nhiệm vụ Luyện tập (1 phút — Slide 9): ", "GV chiếu tình huống AI tuyển dụng không nghe rõ giọng một số vùng miền (trang 13 SGK), yêu cầu cặp đôi nêu 2 hậu quả và 2 giải pháp."),
                    ("Bước 2. Thực hiện nhiệm vụ (3 phút): ", "HS thảo luận cặp đôi theo 2 hướng: dữ liệu và giám sát con người."),
                    ("Bước 3. Báo cáo & Chốt (3 phút — Slide 10): ", "Gọi 2 cặp đôi báo cáo → GV bấm hiện 3 thẻ chốt trên Slide 10."),
                    ("Bước 4. Kiểm tra nhanh (3 phút — Slide 11, 12): ", "HS giơ tay chọn đáp án Câu 1 và Câu 2 → GV bấm hiện đáp án đúng và giải thích ngắn."),
                ],
                "right_items": [
                    ("Kết quả Luyện tập (Slide 10):", "", True),
                    ("- Hậu quả: ", "Ứng viên giỏi bị loại oan; doanh nghiệp bỏ lỡ nhân tài."),
                    ("- Giải pháp: ", "Bổ sung mẫu giọng nói đủ các vùng miền; chuyên viên nhân sự kiểm tra lại kết quả."),
                    ("Đáp án kiểm tra nhanh (Slide 11 – 12):", "", True),
                    ("- ", "Câu 1: B   |   Câu 2: C"),
                ],
            },
            {
                "heading": "5. Hoạt động 5: Vận dụng và Dặn dò (7 phút — Slide 13, 14)",
                "goal": "Phát hiện biểu hiện thiên vị trong ứng dụng AI quen thuộc và đề xuất hướng khắc phục.",
                "content": "Phác thảo nhanh tại lớp (Slide 13), chia sẻ 1 – 2 ý tưởng và nhận BTVN (Slide 14).",
                "product": "Ý tưởng phác thảo tại lớp và đoạn trình bày 5 – 6 dòng hoàn thiện ở nhà.",
                "left_steps": [
                    ("Bước 1. Giao nhiệm vụ (1 phút — Slide 13): ", "HS chọn 1 ứng dụng AI quen thuộc (dịch thuật, gợi ý video, nhận diện mặt...), nêu 1 nghi ngờ thiên vị và 1 cách cải thiện dữ liệu."),
                    ("Bước 2. Thực hiện nhiệm vụ (2 phút): ", "HS phác thảo nhanh ý tưởng vào vở."),
                    ("Bước 3. Báo cáo, thảo luận (2 phút — Slide 13): ", "Gọi 2 HS chia sẻ; nhấn mạnh mỗi lượt “Thích/Chia sẻ” của người dùng cũng góp dữ liệu huấn luyện AI."),
                    ("Bước 4. Tổng kết & Dặn dò (2 phút — Slide 14): ", "GV chốt thông điệp bài học và dặn hoàn thiện bài Vận dụng, đọc trước Bài 4."),
                ],
                "right_items": [
                    ("Thông điệp bài học (Slide 14):", "", True),
                    ("- ", "“AI là tấm gương phản chiếu dữ liệu của loài người. Để AI công bằng, con người phải xây dựng dữ liệu chuẩn mực và luôn giữ vai trò giám sát đạo đức!”"),
                ],
            },
        ],
        "time_note": "Tổng thời gian giảng dạy 42 phút (4 + 10 + 11 + 10 + 7), dự phòng 3 phút — vừa khít 1 tiết 45 phút.",
        "worksheet_title": "PHỤ LỤC: PHIẾU HỌC TẬP SỐ 1 (DÙNG CHO HOẠT ĐỘNG 3 — 3 PHÚT)",
        "worksheet_rows": [
            ("Nhóm: ............................   Lớp: 9....", "Dãy:   ☐ Dãy 1 (Tình huống 1)     ☐ Dãy 2 (Tình huống 2)"),
            ("1. Nhóm đối tượng bị phân biệt đối xử là ai?", "....................................................................."),
            ("2. Nguyên nhân dẫn đến sự thiên vị của AI?", "....................................................................."),
            ("3. Hậu quả đối với nạn nhân và xã hội?", "....................................................................."),
        ],
    }, docx_path)
    return docx_path, pptx_path


# =============================================================================
# BÀI 4: ĐỊNH HƯỚNG HỌC TẬP TRONG KỈ NGUYÊN AI (SGK trang 14 - 16)
# =============================================================================
def build_bai_04():
    pptx_name = "AI09.04_Bai4_Dinh_huong_hoc_tap_trong_ki_nguyen_AI_1Tiet.pptx"
    docx_name = "AI09.04_Bai4_Dinh_huong_hoc_tap_trong_ki_nguyen_AI_KHBD_1Tiet.docx"
    pptx_path = os.path.join(OUT_DIR, pptx_name)
    docx_path = os.path.join(OUT_DIR, docx_name)
    img1 = os.path.join(ASSET_DIR, "ill_b4_01_hallucination.jpg")
    img2 = os.path.join(ASSET_DIR, "ill_b4_02_3step_learn.jpg")

    prs = new_prs()
    src = "SGK Giáo dục Trí tuệ nhân tạo 9, trang 14 – 16"

    build_cover_slide(
        prs,
        title="BÀI 4. ĐỊNH HƯỚNG HỌC TẬP TRONG KỈ NGUYÊN AI",
        subtitle="4 Năng lực cốt lõi • Nguyên tắc “Người làm chủ” • Quy trình 3 bước học cùng AI",
        objectives=[
            "Trình bày được 4 năng lực con người cần rèn luyện trong thế giới có AI.",
            "Hiểu hiện tượng “ảo giác AI”, nguyên tắc “Người làm chủ – AI làm trợ lí” và Quy trình 3 bước.",
            "Xác định được mục tiêu và phác thảo Kế hoạch học tập cá nhân tích hợp AI.",
        ],
        source_text=src,
        notes_text="SLIDE 1 — MỞ ĐẦU (1p): Giới thiệu Bài 4 và 3 mục tiêu cốt lõi. Tổng 42p dạy + 3p dự phòng.",
        accent=BLUE,
    )

    # Slide 2: Khởi động — Tình huống bạn Nam
    build_image_task_slide(
        prs,
        badge="HOẠT ĐỘNG 1 • KHỞI ĐỘNG (4 PHÚT)",
        title="Tình huống bạn Nam dùng AI làm bài tập Lịch sử",
        slide_num=2,
        img_path=img1,
        img_caption="“Ảo giác AI” (AI Hallucination): AI có thể tạo ra mốc thời gian, thông tin sai lệch rất thuyết phục!",
        task_title="NHIỆM VỤ CẶP ĐÔI (2 PHÚT — ĐỌC TÌNH HUỐNG TRANG 15 SGK):",
        task_lines=[
            "1. Sai lầm của bạn Nam khi nhờ AI làm hộ bài Lịch sử là gì? Vì sao AI lại đưa ra mốc thời gian sai?",
            "2. Trước khi nộp bài, Nam nên làm gì để tránh sự cố đáng tiếc đó?",
        ],
        badge_bg=BLUE, task_bg=BLUE_BG, task_acc=BLUE,
        source_text="Tình huống bạn Nam, SGK trang 15",
        notes_text="SLIDE 2 — KHỞI ĐỘNG (4p): Click 1 hiện chú thích Ảo giác AI; Click 2 hiện câu hỏi cặp đôi. Gọi 2 cặp trả lời → Dẫn vào Hoạt động 2.",
    )

    # Slide 3: Khám phá 1 — 4 Năng lực cốt lõi
    build_prompt_hint_slide(
        prs,
        badge="HOẠT ĐỘNG 2 • KHÁM PHÁ 1 (10 PHÚT)",
        title="Bốn năng lực cốt lõi học sinh cần rèn luyện",
        slide_num=3,
        prompt_label="THẢO LUẬN CẶP ĐÔI (3 PHÚT — ĐỌC MỤC 2, SGK TRANG 15):",
        prompt_text="Để không bị phụ thuộc hay thay thế bởi AI, học sinh thế hệ số cần chủ động rèn luyện 4 năng lực cốt lõi nào? Nêu biểu hiện ngắn gọn của từng năng lực.",
        hint_title="4 TỪ KHÓA GỢI MỞ TRONG SGK:",
        hint_items=[
            "Học cách học (tự học suốt đời)   •   Tư duy phản biện (kiểm chứng thông tin, tránh ảo giác AI).",
            "Sáng tạo và cảm xúc con người   •   Hợp tác và giao tiếp (với con người và với AI).",
        ],
        badge_bg=NAVY,
        source_text="Mục 2, SGK trang 15",
        notes_text="SLIDE 3 — GIAO NHIỆM VỤ KHÁM PHÁ 1 (4p: 1p giao + 3p cặp đôi). Click 1 hiện 4 từ khóa gợi mở.",
    )

    # Slide 4: Báo cáo & Phân tích 4 năng lực
    build_two_cols_conclusion_slide(
        prs,
        badge="HOẠT ĐỘNG 2 • CHỐT 4 NĂNG LỰC (3 PHÚT)",
        title="Vì sao AI không thể thay thế 4 năng lực này?",
        slide_num=4,
        left_title="NĂNG LỰC TƯ DUY & HỌC TẬP",
        left_items=[
            "Học cách học, tự học suốt đời: Chủ động đặt mục tiêu và tự tìm tri thức.",
            "Tư duy phản biện: Đặt câu hỏi nghi vấn, kiểm tra chéo nguồn chuẩn để tránh “ảo giác AI”.",
        ],
        right_title="NĂNG LỰC CẢM XÚC & HỢP TÁC",
        right_items=[
            "Sáng tạo và cảm xúc: Trải nghiệm sống, lòng trắc ẩn và sự thấu cảm thật sự.",
            "Hợp tác và giao tiếp: Làm việc nhóm với người khác và biết đặt câu lệnh tốt cho AI.",
        ],
        concl_lead="GHI NHỚ QUAN TRỌNG: ",
        concl_body="AI xử lí nhanh theo xác suất ngôn ngữ nên có thể “bịa” thông tin sai; tư duy phản biện của con người là bộ lọc không thể thiếu.",
        source_text="SGK trang 15",
        notes_text="SLIDE 4 — BÁO CÁO (3p): Click 1, 2 hiện 4 năng lực; Click 3 chốt lí do cần tư duy phản biện.",
    )

    # Slide 5: ✎ GHI BÀI (Phần 1)
    build_ghibai_two_boxes_slide(
        prs,
        badge="✎ GHI BÀI • PHẦN 1 (3 PHÚT)",
        title="1. Bốn năng lực cần rèn luyện trong kỉ nguyên AI",
        slide_num=5,
        box1_title="NHÓM NĂNG LỰC HỌC TẬP & PHẢN BIỆN",
        box1_items=[
            ("1. Học cách học, tự học suốt đời: ", "Chủ động lập kế hoạch và tự chiếm lĩnh tri thức."),
            ("2. Tư duy phản biện: ", "Đối chiếu nhiều nguồn chuẩn để kiểm chứng thông tin, tránh “ảo giác AI”."),
        ],
        box2_title="NHÓM NĂNG LỰC SÁNG TẠO & KẾT NỐI",
        box2_items=[
            ("3. Sáng tạo và cảm xúc: ", "Phát huy ý tưởng độc đáo, trải nghiệm sống và sự thấu cảm."),
            ("4. Hợp tác và giao tiếp: ", "Phối hợp hiệu quả với con người và giao tiếp thông minh với AI."),
        ],
        source_text="SGK trang 15",
        notes_text="SLIDE 5 — ✎ GHI BÀI PHẦN 1 (3p): Click 1, 2 hiện từng khối cho HS ghi vở.",
    )

    # Slide 6: Khám phá 2 — Quy trình 3 bước & 4 định hướng mục tiêu
    build_image_task_slide(
        prs,
        badge="HOẠT ĐỘNG 3 • KHÁM PHÁ 2 (11 PHÚT)",
        title="Nguyên tắc “Người làm chủ” và Quy trình 3 bước học cùng AI",
        slide_num=6,
        img_path=img2,
        img_caption="Bước 1: Mình định hướng   ➜   Bước 2: AI hỗ trợ   ➜   Bước 3: Mình quyết định",
        task_title="THẢO LUẬN NHÓM 4 HS (3 PHÚT — PHIẾU HỌC TẬP SỐ 1, SGK TRANG 16):",
        task_lines=[
            "1. Nêu 4 định hướng xác định mục tiêu học tập cá nhân trong thế giới có AI.",
            "2. Áp dụng Quy trình 3 bước giúp bạn Nam làm lại bài tập Lịch sử một cách đúng đắn và trung thực.",
        ],
        badge_bg=NAVY, task_bg=BLUE_BG, task_acc=BLUE,
        source_text="Mục Khám phá & AI Ghi nhớ, SGK trang 16",
        notes_text="SLIDE 6 — THẢO LUẬN NHÓM (5p: 2p giao + 3p làm Phiếu học tập số 1). Click 1 hiện quy trình; Click 2 hiện nhiệm vụ.",
    )

    # Slide 7: Chốt áp dụng Quy trình 3 bước cho bạn Nam
    build_three_cards_slide(
        prs,
        badge="HOẠT ĐỘNG 3 • BÁO CÁO & PHẢN BIỆN (3 PHÚT)",
        title="Cách bạn Nam áp dụng Quy trình 3 bước học cùng AI",
        slide_num=7,
        cards=[
            ("BƯỚC 1: MÌNH ĐỊNH HƯỚNG", "Nam tự đọc SGK, xác định mục tiêu bài Lịch sử và phác thảo dàn ý ban đầu bằng suy nghĩ của mình.", BLUE_BG, BLUE),
            ("BƯỚC 2: AI HỖ TRỢ", "Nhờ AI gợi ý thêm tư liệu, tóm tắt sự kiện hoặc rà soát lỗi diễn đạt trong bài nháp.", ORANGE_BG, ORANGE_BRIGHT),
            ("BƯỚC 3: MÌNH QUYẾT ĐỊNH", "Tự đối chiếu lại mọi mốc thời gian với SGK chuẩn, chọn lọc và chịu trách nhiệm bài nộp cuối.", GREEN_BG, GREEN),
        ],
        bottom_lead="CÂU HỎI PHẢN BIỆN: ",
        bottom_body="Nếu nhờ AI viết hộ bài văn đạt điểm 10, HS đó có thực sự thành công không? → KHÔNG, vì không rèn được kĩ năng và vi phạm tính trung thực!",
        source_text="SGK trang 16",
        notes_text="SLIDE 7 — BÁO CÁO (3p): Mời 2 nhóm trình bày → Click 1, 2, 3 hiện 3 bước → Click 4 chốt câu hỏi phản biện.",
    )

    # Slide 8: ✎ GHI BÀI (Phần 2)
    build_ghibai_two_boxes_slide(
        prs,
        badge="✎ GHI BÀI • PHẦN 2 (3 PHÚT)",
        title="2. Nguyên tắc cốt lõi và Quy trình 3 bước học cùng AI",
        slide_num=8,
        box1_title="NGUYÊN TẮC VÀ 4 ĐỊNH HƯỚNG MỤC TIÊU CÁ NHÂN",
        box1_items=[
            ("• Nguyên tắc vàng: ", "“Người làm chủ – AI làm trợ lí”."),
            ("• 4 định hướng: ", "Tìm/tóm tắt thông tin; Rèn kĩ năng viết/đọc/vẽ/logic; Luyện giao tiếp/ngoại ngữ; Phát triển kĩ năng mềm AI không thay thế."),
        ],
        box2_title="QUY TRÌNH 3 BƯỚC HỌC CÙNG AI",
        box2_items=[
            ("• Bước 1 – Mình định hướng: ", "Tự xác định mục tiêu và suy nghĩ trước."),
            ("• Bước 2 – AI hỗ trợ: ", "Tìm gợi ý, tóm tắt, rà soát lỗi."),
            ("• Bước 3 – Mình quyết định: ", "Tự kiểm chứng và hoàn thiện kết quả cuối."),
        ],
        source_text="Mục AI Ghi nhớ, SGK trang 16",
        notes_text="SLIDE 8 — ✎ GHI BÀI PHẦN 2 (3p): Click 1, 2 hiện từng hộp cho HS ghi vở.",
    )

    # Slide 9: Luyện tập — So sánh "Làm thay" vs "Làm trợ lí"
    build_prompt_hint_slide(
        prs,
        badge="HOẠT ĐỘNG 4 • LUYỆN TẬP (10 PHÚT)",
        title="Phân biệt: “Để AI làm thay” và “Dùng AI làm trợ lí”",
        slide_num=9,
        prompt_label="NHIỆM VỤ CÁ NHÂN (3 PHÚT — LUYỆN TẬP TRANG 16 SGK):",
        prompt_text="1. So sánh “Để AI làm thay bài tập” với “Dùng AI làm trợ lí học tập” theo 3 tiêu chí: Mục đích – Vai trò người học – Kết quả.\n2. Đặt 2 mục tiêu cá nhân cụ thể rèn kĩ năng AI không thể thay thế.",
        hint_title="GỢI Ý ĐẶT MỤC TIÊU CỤ THỂ:",
        hint_items=[
            "Gắn với một môn học cụ thể (Toán, Văn, Tiếng Anh, Lịch sử...).",
            "Gắn với hành động rõ ràng (ví dụ: luôn đối chiếu 2 nguồn chuẩn; tự viết nháp trước khi nhờ AI sửa lỗi).",
        ],
        badge_bg=ORANGE_BRIGHT,
        source_text="Phần Luyện tập, SGK trang 16",
        notes_text="SLIDE 9 — GIAO BÀI LUYỆN TẬP (4p: 1p giao + 3p cá nhân). Click 1 hiện gợi ý.",
    )

    # Slide 10: Chốt bảng so sánh
    build_two_cols_conclusion_slide(
        prs,
        badge="HOẠT ĐỘNG 4 • CHỐT LUYỆN TẬP (3 PHÚT)",
        title="Bảng đối chiếu: AI làm thay vs. AI làm trợ lí",
        slide_num=10,
        left_title="✗ ĐỂ AI LÀM THAY BÀI TẬP",
        left_items=[
            "Mục đích: Đối phó, làm cho xong nhanh.",
            "Vai trò người học: Thụ động, ỷ lại, sao chép nguyên văn.",
            "Kết quả: Kiến thức rỗng, dễ mắc lỗi “ảo giác AI”.",
        ],
        right_title="✓ DÙNG AI LÀM TRỢ LÍ HỌC TẬP",
        right_items=[
            "Mục đích: Tìm gợi ý, mở rộng góc nhìn, rèn kĩ năng.",
            "Vai trò người học: Làm chủ, chủ động tư duy và kiểm chứng.",
            "Kết quả: Hiểu sâu bản chất, nâng cao năng lực thật sự.",
        ],
        concl_lead="KẾT LUẬN: ",
        concl_body="Công cụ giống nhau, nhưng cách sử dụng quyết định em trở nên giỏi hơn hay lệ thuộc hơn!",
        badge_bg=ORANGE_BRIGHT,
        l_bg=RED_BG, l_acc=RED, r_bg=GREEN_BG, r_acc=GREEN,
        source_text="SGK trang 16",
        notes_text="SLIDE 10 — CHỐT BẢNG SO SÁNH (3p): Gọi 2 HS trình bày bảng & mục tiêu cá nhân → Click 1, 2, 3 chốt.",
    )

    # Slide 11: MCQ 1
    build_mcq_slide(
        prs,
        badge="HOẠT ĐỘNG 4 • KIỂM TRA NHANH (CÂU 1/2)",
        title="Câu 1: Nhận diện hiện tượng “Ảo giác AI”",
        slide_num=11,
        question="Khi sử dụng AI tra cứu mốc sự kiện Lịch sử, thái độ đúng đắn nhất của học sinh là gì?",
        options=[
            ("A.", "Tin tưởng tuyệt đối 100% vì AI thông minh hơn con người."),
            ("B.", "Chép nguyên văn vào bài nộp để tiết kiệm thời gian đọc sách."),
            ("C.", "Đối chiếu kiểm chứng lại với SGK hoặc tài liệu lịch sử chính thống."),
            ("D.", "Không bao giờ dùng AI để hỗ trợ tìm hiểu bất kì môn học nào."),
        ],
        ans_letter="C",
        ans_explain="AI có thể tạo thông tin sai lệch (“ảo giác AI”), nên cần tư duy phản biện và kiểm chứng nguồn chuẩn.",
        source_text="Câu hỏi củng cố Bài 4",
        notes_text="SLIDE 11 — CÂU 1 (1,5p): HS giơ tay chọn → Click 1 hiện Đáp án C.",
    )

    # Slide 12: MCQ 2
    build_mcq_slide(
        prs,
        badge="HOẠT ĐỘNG 4 • KIỂM TRA NHANH (CÂU 2/2)",
        title="Câu 2: Áp dụng đúng Quy trình 3 bước học cùng AI",
        slide_num=12,
        question="Trong Quy trình 3 bước học cùng AI, hành động nào thuộc Bước 1 (“Mình định hướng”)?",
        options=[
            ("A.", "Yêu cầu AI viết trọn vẹn bài văn rồi nộp ngay cho giáo viên."),
            ("B.", "Tự xác định mục tiêu học tập và tự phác thảo dàn ý trước khi hỏi AI."),
            ("C.", "Chờ AI gợi ý xong rồi mới nghĩ xem đề bài yêu cầu điều gì."),
            ("D.", "Nhờ bạn cùng bàn làm hộ phần mở bài rồi đưa AI viết tiếp."),
        ],
        ans_letter="B",
        ans_explain="“Mình định hướng” nghĩa là người học luôn tự suy nghĩ và xác lập mục tiêu trước khi nhờ AI hỗ trợ.",
        source_text="Câu hỏi củng cố Bài 4",
        notes_text="SLIDE 12 — CÂU 2 (1,5p): HS giơ tay chọn → Click 1 hiện Đáp án B.",
    )

    # Slide 13: Vận dụng — Kế hoạch học tập 1 tuần
    build_vandung_slide(
        prs,
        badge="HOẠT ĐỘNG 5 • VẬN DỤNG (7 PHÚT)",
        title="Xây dựng Kế hoạch học tập cá nhân tích hợp AI (1 tuần)",
        slide_num=13,
        task_label="NHIỆM VỤ CÁ NHÂN (3 PHÚT PHÁC THẢO KHUNG TẠI LỚP):",
        task_text="Chọn 1 môn học em muốn cải thiện (Tiếng Anh, Ngữ văn, Toán...) và điền khung Kế hoạch 1 tuần theo đúng Quy trình 3 bước.",
        left_title="MẪU KẾ HOẠCH (VÍ DỤ: TIẾNG ANH)",
        left_items=[
            "Mục tiêu: Cải thiện kĩ năng viết đoạn văn Tiếng Anh.",
            "Bước 1 (Em làm): Tự viết nháp đoạn văn theo ý mình.",
            "Bước 2 (AI hỗ trợ): Nhờ AI soi lỗi ngữ pháp, gợi ý từ vựng.",
            "Bước 3 (Em quyết định): Tra từ điển kiểm tra và tự sửa bài.",
        ],
        right_title="TIÊU CHÍ KẾ HOẠCH TỐT",
        right_items=[
            "Có môn học và mục tiêu cụ thể, đo được trong 1 tuần.",
            "Thể hiện rõ nguyên tắc “Người làm chủ – AI làm trợ lí”.",
            "Có bước tự kiểm chứng trước khi hoàn thiện sản phẩm.",
        ],
        source_text="Hoạt động Vận dụng, KHBD Bài 4",
        notes_text="SLIDE 13 — VẬN DỤNG (5p: 1p giao + 2p phác thảo + 2p gọi 2 HS chia sẻ). Click 1 hiện Mẫu; Click 2 hiện Tiêu chí.",
    )

    # Slide 14: Tổng kết & Dặn dò
    build_summary_hw_slide(
        prs,
        message_text="“AI là công cụ hỗ trợ học tập mạnh mẽ,\nnhưng tư duy phản biện, sự trung thực và khả năng tự học của chính em mới tạo nên thành công thật sự!”",
        hw_items=[
            ("1. Hoàn thiện Kế hoạch 1 tuần: ", "Trình bày đầy đủ Kế hoạch học tập cá nhân tích hợp AI vào vở và áp dụng ngay trong tuần tới."),
            ("2. Ôn tập kiến thức: ", "Ghi nhớ 4 năng lực cốt lõi và Quy trình 3 bước học cùng AI."),
            ("3. Chuẩn bị bài mới: ", "Đọc trước Bài 5: AI giúp thể hiện bản thân (SGK trang 17 – 19)."),
        ],
        source_text=src,
        notes_text="SLIDE 14 — TỔNG KẾT & DẶN DÒ (2p + 3p dự phòng toàn tiết). Click 1 hiện BTVN.",
    )

    finalize_and_save_pptx(prs, pptx_path)

    build_khbd_docx({
        "lesson_title": "Bài 4. Định hướng học tập trong kỉ nguyên AI",
        "pptx_filename": pptx_name,
        "sgk_pages": "trang 14 – 16",
        "knowledge": [
            "4 năng lực con người cần rèn luyện trong kỉ nguyên AI (học cách học, tư duy phản biện, sáng tạo & cảm xúc, hợp tác & giao tiếp).",
            "Hiện tượng “ảo giác AI”, nguyên tắc “Người làm chủ – AI làm trợ lí” và Quy trình 3 bước học cùng AI.",
        ],
        "competencies": [
            "Phân biệt được việc để AI làm thay và dùng AI làm trợ lí học tập.",
            "Xác định mục tiêu và lập được Kế hoạch học tập cá nhân ngắn hạn tích hợp AI.",
        ],
        "qualities": [
            ("Trung thực và Trách nhiệm: ", "Chủ động tự học, kiểm chứng thông tin từ nguồn chuẩn, không sao chép nguyên văn hay ỷ lại vào AI."),
        ],
        "activities": [
            {
                "heading": "1. Hoạt động 1: Khởi động — Tình huống bạn Nam (4 phút — Slide 1, 2)",
                "goal": "Nhận diện hiện tượng “ảo giác AI” và rủi ro khi giao toàn bộ bài tập cho AI làm hộ.",
                "content": "Đọc tình huống bạn Nam dùng AI làm bài Lịch sử (SGK trang 15 / Slide 2) và thảo luận cặp đôi nhanh.",
                "product": "Câu trả lời miệng chỉ ra sai lầm của Nam và cách khắc phục.",
                "left_steps": [
                    ("Bước 1. Chuyển giao nhiệm vụ (1 phút — Slide 1, 2): ", "GV giới thiệu mục tiêu (Slide 1), chiếu Slide 2 về tình huống bạn Nam bị AI trích dẫn sai mốc thời gian Lịch sử và nêu 2 câu hỏi cặp đôi."),
                    ("Bước 2. Thực hiện nhiệm vụ (1 phút): ", "HS trao đổi nhanh theo cặp đôi dựa vào trang 15 SGK."),
                    ("Bước 3. Báo cáo, thảo luận (1 phút): ", "Gọi 2 cặp đôi nêu sai lầm của Nam (không kiểm chứng, không tự đọc hiểu) và cách sửa (đối chiếu SGK)."),
                    ("Bước 4. Kết luận, dẫn vào bài (1 phút): ", "GV giải thích ngắn “ảo giác AI” và dẫn vào 4 năng lực cần rèn luyện."),
                ],
                "right_items": [
                    ("Chốt tình huống (Slide 2):", "", True),
                    ("- ", "Nam sai vì giao AI làm hộ, không kiểm chứng thông tin."),
                    ("- ", "“Ảo giác AI” xảy ra do AI sinh văn bản theo xác suất ngôn ngữ nên có thể bịa số liệu/mốc thời gian sai."),
                ],
            },
            {
                "heading": "2. Hoạt động 2: Khám phá 1 — 4 năng lực cốt lõi (10 phút — Slide 3 đến Slide 5)",
                "goal": "Trình bày được 4 năng lực cốt lõi học sinh cần rèn luyện trong kỉ nguyên AI.",
                "content": "Thảo luận cặp đôi mục 2 (SGK trang 15 / Slide 3), báo cáo (Slide 4) và ghi bài (Slide 5).",
                "product": "Phần trình bày 4 năng lực và nội dung ghi vở Mục 1.",
                "left_steps": [
                    ("Bước 1. Chuyển giao nhiệm vụ (1 phút — Slide 3): ", "GV giao cặp đôi đọc mục 2 trang 15 SGK trong 3 phút để chỉ ra 4 năng lực cốt lõi và biểu hiện."),
                    ("Bước 2. Thực hiện nhiệm vụ (3 phút): ", "HS thảo luận cặp đôi, ghi gạch đầu dòng ra nháp."),
                    ("Bước 3. Báo cáo, thảo luận (3 phút — Slide 4): ", "Gọi 2 cặp báo cáo; GV bấm hiện phân tích trên Slide 4."),
                    ("Bước 4. Kết luận và Ghi bài (3 phút — Slide 5): ", "GV bấm hiện ✎ GHI BÀI Phần 1 trên Slide 5 cho HS ghi vở."),
                ],
                "right_items": [
                    ("✎ GHI BÀI — 1. Bốn năng lực cốt lõi (Slide 5):", "", True),
                    ("- ", "1. Học cách học, tự học suốt đời."),
                    ("- ", "2. Tư duy phản biện (kiểm chứng nguồn, tránh ảo giác AI)."),
                    ("- ", "3. Giữ vững tính sáng tạo và cảm xúc con người."),
                    ("- ", "4. Hợp tác và giao tiếp (với con người và với AI)."),
                ],
            },
            {
                "heading": "3. Hoạt động 3: Khám phá 2 — Nguyên tắc & Quy trình 3 bước (11 phút — Slide 6 đến Slide 8)",
                "goal": "Hiểu nguyên tắc “Người làm chủ – AI làm trợ lí”, 4 định hướng mục tiêu và Quy trình 3 bước học cùng AI.",
                "content": "Thảo luận nhóm 4 HS (SGK trang 16 / Slide 6 — Phiếu học tập số 1), báo cáo (Slide 7) và ghi bài (Slide 8).",
                "product": "Phiếu học tập số 1 và phần ghi vở Mục 2.",
                "left_steps": [
                    ("Bước 1. Chuyển giao nhiệm vụ (2 phút — Slide 6): ", "GV chiếu sơ đồ Quy trình 3 bước (Slide 6) và giao nhóm 4 HS làm Phiếu học tập số 1 trong 3 phút: nêu 4 định hướng mục tiêu và giúp bạn Nam làm lại bài Lịch sử theo 3 bước."),
                    ("Bước 2. Thực hiện nhiệm vụ (3 phút): ", "Các nhóm đọc trang 16 SGK và điền Phiếu học tập số 1."),
                    ("Bước 3. Báo cáo, thảo luận (3 phút — Slide 7): ", "Gọi 2 nhóm trình bày; GV bấm hiện 3 bước trên Slide 7 và đặt câu hỏi phản biện về việc nhờ AI viết hộ bài văn điểm 10."),
                    ("Bước 4. Kết luận và Ghi bài (3 phút — Slide 8): ", "GV bấm hiện ✎ GHI BÀI Phần 2 trên Slide 8 cho HS ghi vở."),
                ],
                "right_items": [
                    ("✎ GHI BÀI — 2. Nguyên tắc & Quy trình 3 bước (Slide 8):", "", True),
                    ("- Nguyên tắc: ", "“Người làm chủ – AI làm trợ lí”."),
                    ("- Quy trình 3 bước: ", "Bước 1: Mình định hướng → Bước 2: AI hỗ trợ → Bước 3: Mình quyết định."),
                ],
            },
            {
                "heading": "4. Hoạt động 4: Luyện tập — So sánh & Kiểm tra nhanh (10 phút — Slide 9 đến Slide 12)",
                "goal": "Phân biệt rõ “AI làm thay” và “AI làm trợ lí”, tự đặt 2 mục tiêu cá nhân và củng cố qua 2 câu trắc nghiệm.",
                "content": "Làm bài Luyện tập trang 16 (Slide 9 – 10) và 2 câu trắc nghiệm nhanh (Slide 11 – 12).",
                "product": "Bảng so sánh, 2 mục tiêu cá nhân và đáp án trắc nghiệm.",
                "left_steps": [
                    ("Bước 1. Giao nhiệm vụ (1 phút — Slide 9): ", "HS làm cá nhân 3 phút: so sánh “AI làm thay” vs “AI làm trợ lí” (3 tiêu chí) và viết 2 mục tiêu cá nhân."),
                    ("Bước 2. Thực hiện nhiệm vụ (3 phút): ", "HS ghi bảng tóm tắt vào vở; GV quan sát nhắc mục tiêu phải cụ thể."),
                    ("Bước 3. Báo cáo & Chốt (3 phút — Slide 10): ", "Gọi 2 HS trình bày → GV bấm hiện bảng đối chiếu trên Slide 10."),
                    ("Bước 4. Kiểm tra nhanh (3 phút — Slide 11, 12): ", "HS chọn đáp án Câu 1, Câu 2 → GV bấm hiện đáp án và giải thích."),
                ],
                "right_items": [
                    ("Chốt Luyện tập (Slide 10 – 12):", "", True),
                    ("- Làm thay: ", "Thụ động, kiến thức rỗng, dễ sai."),
                    ("- Làm trợ lí: ", "Chủ động tư duy, kiểm chứng, tiến bộ thật."),
                    ("- Trắc nghiệm: ", "Câu 1: C   |   Câu 2: B"),
                ],
            },
            {
                "heading": "5. Hoạt động 5: Vận dụng — Kế hoạch học tập 1 tuần & Dặn dò (7 phút — Slide 13, 14)",
                "goal": "Phác thảo được Kế hoạch học tập cá nhân 1 tuần tích hợp AI cho 1 môn học cụ thể.",
                "content": "Phác thảo nhanh tại lớp theo mẫu (Slide 13) và hoàn thiện, thực hành ở nhà (Slide 14).",
                "product": "Khung Kế hoạch học tập 1 tuần trong vở.",
                "left_steps": [
                    ("Bước 1. Giao nhiệm vụ (1 phút — Slide 13): ", "GV chiếu mẫu kế hoạch môn Tiếng Anh (Slide 13), yêu cầu HS chọn 1 môn học và phác thảo khung 3 bước trong 2 phút."),
                    ("Bước 2. Thực hiện nhiệm vụ (2 phút): ", "HS phác thảo vào vở."),
                    ("Bước 3. Báo cáo, góp ý (2 phút — Slide 13): ", "Gọi 2 HS chia sẻ nhanh, lớp góp ý theo 3 tiêu chí."),
                    ("Bước 4. Tổng kết & Dặn dò (2 phút — Slide 14): ", "GV chốt thông điệp và giao hoàn thiện kế hoạch, đọc trước Bài 5."),
                ],
                "right_items": [
                    ("Thông điệp bài học (Slide 14):", "", True),
                    ("- ", "“AI là công cụ mạnh mẽ, nhưng tư duy phản biện, sự trung thực và khả năng tự học của chính em mới tạo nên thành công thật sự!”"),
                ],
            },
        ],
        "time_note": "Tổng thời gian giảng dạy 42 phút (4 + 10 + 11 + 10 + 7), dự phòng 3 phút — bảo đảm gọn gàng trong 1 tiết 45 phút.",
        "worksheet_title": "PHỤ LỤC: PHIẾU HỌC TẬP SỐ 1 (DÙNG CHO HOẠT ĐỘNG 3 — 3 PHÚT)",
        "worksheet_rows": [
            ("Nhóm: ............................   Lớp: 9....", "Nội dung: Quy trình 3 bước học cùng AI"),
            ("1. Kể tên 4 định hướng mục tiêu học tập cùng AI (SGK trang 16):", "1. ....................................   2. ....................................\n3. ....................................   4. ...................................."),
            ("2. Giúp bạn Nam làm lại bài tập Lịch sử theo 3 bước:\n- Bước 1 (Mình định hướng):\n- Bước 2 (AI hỗ trợ):\n- Bước 3 (Mình quyết định):", ".....................................................................\n.....................................................................\n....................................................................."),
        ],
    }, docx_path)
    return docx_path, pptx_path


# =============================================================================
# BÀI 5: AI GIÚP THỂ HIỆN BẢN THÂN (SGK trang 17 - 19)
# =============================================================================
def build_bai_05():
    pptx_name = "AI09.05_Bai5_AI_giup_the_hien_ban_than_1Tiet.pptx"
    docx_name = "AI09.05_Bai5_AI_giup_the_hien_ban_than_KHBD_1Tiet.docx"
    pptx_path = os.path.join(OUT_DIR, pptx_name)
    docx_path = os.path.join(OUT_DIR, docx_name)
    img1 = os.path.join(ASSET_DIR, "ill_b5_01_creative_flow.jpg")
    img2 = os.path.join(ASSET_DIR, "ill_b5_02_prompt_4parts.jpg")

    prs = new_prs()
    src = "SGK Giáo dục Trí tuệ nhân tạo 9, trang 17 – 19"

    build_cover_slide(
        prs,
        title="BÀI 5. AI GIÚP THỂ HIỆN BẢN THÂN",
        subtitle="Quy trình 3 bước sáng tạo • 4 Yếu tố câu lệnh tạo ảnh • Bản sắc cá nhân",
        objectives=[
            "Mô tả được quy trình 3 bước thực hiện ý tưởng thể hiện bản thân cùng AI.",
            "Phân tích được 4 yếu tố cấu thành một câu lệnh (prompt) tạo ảnh hoàn chỉnh và 3 nguyên tắc dùng AI.",
            "Tự viết được một câu lệnh tạo ảnh thể hiện đam mê và bản sắc cá nhân của em.",
        ],
        source_text=src,
        notes_text="SLIDE 1 — MỞ ĐẦU (1p): Giới thiệu Bài 5 và 3 mục tiêu cốt lõi. Tổng 42p dạy + 3p dự phòng.",
        accent=PURPLE,
    )

    # Slide 2: Khởi động
    build_prompt_hint_slide(
        prs,
        badge="HOẠT ĐỘNG 1 • KHỞI ĐỘNG (3 PHÚT)",
        title="Biến đam mê trong đầu thành sản phẩm trực quan",
        slide_num=2,
        prompt_label="CÂU HỎI KHỞI ĐỘNG (1 PHÚT):",
        prompt_text="Em có ý tưởng hay về một bức tranh, poster hay bài nhạc thể hiện đam mê của mình, nhưng lại chưa vẽ đẹp hoặc chưa biết dựng clip. Công nghệ AI có thể giúp em vượt qua rào cản này như thế nào?",
        hint_title="ĐỊNH HƯỚNG BÀI HỌC:",
        hint_items=[
            "AI đóng vai trò “trợ lí trực quan hóa” giúp phá bỏ rào cản kĩ thuật ban đầu.",
            "Tuy nhiên, ý tưởng, thông điệp và bản sắc riêng vẫn do chính con người quyết định!",
        ],
        badge_bg=BLUE,
        source_text="Phần Mở đầu, SGK trang 17",
        notes_text="SLIDE 2 — KHỞI ĐỘNG (3p): Gọi 2 HS chia sẻ ước mơ/rào cản → Click 1 hiện định hướng → Vào Hoạt động 2.",
    )

    # Slide 3: Khám phá 1 — Ví dụ bạn Minh & Quy trình 3 bước
    build_image_task_slide(
        prs,
        badge="HOẠT ĐỘNG 2 • KHÁM PHÁ 1 (10 PHÚT)",
        title="Quy trình 3 bước sáng tạo sản phẩm của bạn Minh",
        slide_num=3,
        img_path=img1,
        img_caption="Bước 1: Viết câu lệnh   ➜   Bước 2: AI trực quan hóa   ➜   Bước 3: Dàn trang đa phương tiện",
        task_title="NHIỆM VỤ CÁ NHÂN (3 PHÚT — ĐỌC MỤC 1, SGK TRANG 18):",
        task_lines=[
            "1. Bạn Minh đã thực hiện poster truyền thông bảo vệ môi trường qua những bước cụ thể nào?",
            "2. Ở mỗi bước, vai trò của bạn Minh là gì và vai trò của AI là gì?",
        ],
        badge_bg=NAVY, task_bg=BLUE_BG, task_acc=BLUE,
        source_text="Mục 1, SGK trang 18",
        notes_text="SLIDE 3 — KHÁM PHÁ 1 (4p: 1p giao + 3p đọc SGK trang 18). Click 1 hiện sơ đồ 3 bước; Click 2 hiện câu hỏi.",
    )

    # Slide 4: Báo cáo & Phân tích vai trò
    build_three_cards_slide(
        prs,
        badge="HOẠT ĐỘNG 2 • PHÂN TÍCH VAI TRÒ (3 PHÚT)",
        title="Ai làm gì trong Quy trình 3 bước của bạn Minh?",
        slide_num=4,
        cards=[
            ("BƯỚC 1: VIẾT CÂU LỆNH", "Bạn Minh lên ý tưởng bảo vệ môi trường và viết mô tả chi tiết thành câu lệnh (prompt).", BLUE_BG, BLUE),
            ("BƯỚC 2: TRỰC QUAN HÓA", "Công cụ AI chuyển mô tả văn bản thành hình ảnh minh họa sinh động theo ý tưởng.", ORANGE_BG, ORANGE_BRIGHT),
            ("BƯỚC 3: DÀN TRANG", "Bạn Minh chọn lọc ảnh, thêm số liệu, khẩu hiệu và bố cục thành poster hoàn chỉnh.", GREEN_BG, GREEN),
        ],
        bottom_lead="CÂU HỎI MỞ RỘNG: ",
        bottom_body="Nếu bỏ Bước 3, chỉ lấy ảnh thô AI vẽ ở Bước 2 thì sản phẩm đã truyền tải trọn vẹn thông điệp chưa? → CHƯA! Dấu ấn con người nằm ở ý tưởng và dàn trang thông điệp.",
        source_text="SGK trang 18",
        notes_text="SLIDE 4 — BÁO CÁO (3p): Gọi 2 HS trả lời → Click 1, 2, 3 hiện 3 bước → Click 4 chốt câu hỏi mở rộng.",
    )

    # Slide 5: ✎ GHI BÀI (Phần 1)
    build_ghibai_rows_slide(
        prs,
        badge="✎ GHI BÀI • PHẦN 1 (3 PHÚT)",
        title="1. Quy trình 3 bước thể hiện ý tưởng cùng AI",
        slide_num=5,
        rows=[
            ("• Bước 1 – Viết câu lệnh: ", "Xác định ý tưởng, thông điệp cá nhân và viết câu lệnh miêu tả chi tiết.", BLUE_BG, BLUE),
            ("• Bước 2 – Trực quan hóa cùng AI: ", "Sử dụng công cụ AI để tạo chất liệu hình ảnh/âm thanh từ câu lệnh.", ORANGE_BG, ORANGE_BRIGHT),
            ("• Bước 3 – Dàn trang đa phương tiện: ", "Chọn lọc, thêm chữ, số liệu, khẩu hiệu và hoàn thiện sản phẩm mang dấu ấn riêng.", GREEN_BG, GREEN),
        ],
        source_text="SGK trang 18",
        notes_text="SLIDE 5 — ✎ GHI BÀI PHẦN 1 (3p): Click 1, 2, 3 hiện từng bước cho HS ghi vở.",
    )

    # Slide 6: Khám phá 2 — 4 yếu tố câu lệnh & 3 nguyên tắc
    build_image_task_slide(
        prs,
        badge="HOẠT ĐỘNG 3 • KHÁM PHÁ 2 (11 PHÚT)",
        title="4 yếu tố cấu thành câu lệnh tạo ảnh & 3 nguyên tắc dùng AI",
        slide_num=6,
        img_path=img2,
        img_caption="1. Chủ thể chính   •   2. Bối cảnh   •   3. Phong cách nghệ thuật   •   4. Ánh sáng & Cảm xúc",
        task_title="THẢO LUẬN NHÓM 4 HS (3 PHÚT — PHIẾU HỌC TẬP SỐ 1, SGK TRANG 18 – 19):",
        task_lines=[
            "1. Dãy 1: Phân tích 4 yếu tố cần có trong một câu lệnh (prompt) tạo ảnh AI hoàn chỉnh.",
            "2. Dãy 2: Đọc mục Ghi nhớ (trang 19 SGK) và tóm tắt 3 nguyên tắc sử dụng AI để thể hiện bản thân.",
        ],
        badge_bg=NAVY, task_bg=PURPLE_BG, task_acc=PURPLE,
        source_text="SGK trang 18 – 19",
        notes_text="SLIDE 6 — THẢO LUẬN NHÓM (5p: 2p giao + 3p làm Phiếu học tập số 1). Click 1 hiện 4 yếu tố; Click 2 hiện nhiệm vụ 2 dãy.",
    )

    # Slide 7: Báo cáo 4 yếu tố & 3 nguyên tắc
    build_two_cols_conclusion_slide(
        prs,
        badge="HOẠT ĐỘNG 3 • BÁO CÁO & PHÂN TÍCH (3 PHÚT)",
        title="Bí quyết viết câu lệnh hay & Nguyên tắc giữ bản sắc",
        slide_num=7,
        left_title="4 YẾU TỐ CÂU LỆNH TẠO ẢNH",
        left_items=[
            "Chủ thể chính: Là ai / con gì / vật gì đại diện đam mê?",
            "Bối cảnh: Diễn ra ở đâu, xung quanh có chi tiết gì?",
            "Phong cách nghệ thuật: Tranh 3D, màu nước, hoạt hình, ảnh chụp...",
            "Ánh sáng & cảm xúc: Tông màu, bầu không khí gợi ra.",
        ],
        right_title="3 NGUYÊN TẮC SỬ DỤNG AI",
        right_items=[
            "Con người luôn là chủ thể sáng tạo.",
            "AI là công cụ hỗ trợ trực quan hóa ý tưởng.",
            "Hoàn thiện bằng năng lực đa phương tiện và tôn trọng đạo đức, bản quyền.",
        ],
        concl_lead="THẢO LUẬN NHANH: ",
        concl_body="Chép nguyên sản phẩm AI mà không chỉnh sửa hay gửi gắm ý tưởng riêng thì KHÔNG thể hiện được bản thân và dễ vi phạm trung thực!",
        source_text="SGK trang 18 – 19",
        notes_text="SLIDE 7 — BÁO CÁO (3p): Dãy 1 báo cáo → Click 1; Dãy 2 báo cáo → Click 2; thảo luận nguyên tắc chủ thể sáng tạo → Click 3.",
    )

    # Slide 8: ✎ GHI BÀI (Phần 2)
    build_ghibai_two_boxes_slide(
        prs,
        badge="✎ GHI BÀI • PHẦN 2 (3 PHÚT)",
        title="2. Cấu trúc câu lệnh tạo ảnh & Nguyên tắc sáng tạo",
        slide_num=8,
        box1_title="4 YẾU TỐ CẤU THÀNH CÂU LỆNH (PROMPT) TẠO ẢNH",
        box1_items=[
            ("• Công thức 4 phần: ", "(1) Chủ thể chính  +  (2) Bối cảnh  +  (3) Phong cách nghệ thuật  +  (4) Ánh sáng và cảm xúc."),
        ],
        box2_title="3 NGUYÊN TẮC DÙNG AI THỂ HIỆN BẢN THÂN",
        box2_items=[
            ("1. ", "Con người là chủ thể sáng tạo (ý tưởng, thông điệp)."),
            ("2. ", "AI là công cụ hỗ trợ trực quan hóa."),
            ("3. ", "Hoàn thiện bằng kĩ năng đa phương tiện, bảo đảm đạo đức và bản quyền."),
        ],
        source_text="Mục Ghi nhớ, SGK trang 19",
        notes_text="SLIDE 8 — ✎ GHI BÀI PHẦN 2 (3p): Click 1, 2 hiện 2 khung cho HS ghi vở.",
    )

    # Slide 9: Luyện tập — Thiết kế câu lệnh đam mê cá nhân
    build_prompt_hint_slide(
        prs,
        badge="HOẠT ĐỘNG 4 • LUYỆN TẬP (10 PHÚT)",
        title="Thực hành: Thiết kế câu lệnh thể hiện đam mê của em",
        slide_num=9,
        prompt_label="NHIỆM VỤ CÁ NHÂN (3 PHÚT — VIẾT VÀO VỞ):",
        prompt_text="Chọn 1 lĩnh vực em yêu thích (khoa học, thể thao, âm nhạc, bảo vệ môi trường...). Xác định đủ 4 yếu tố rồi ghép thành 1 câu lệnh (prompt) tạo ảnh hoàn chỉnh.",
        hint_title="VÍ DỤ MẪU ĐỦ 4 YẾU TỐ:",
        hint_items=[
            "Chủ thể: Học sinh lớp 9 đang trồng cây xanh   |   Bối cảnh: Sân trường ngập nắng tương lai.",
            "Phong cách: Tranh minh họa 3D tươi sáng   |   Ánh sáng & cảm xúc: Nắng sớm ấm áp, tràn đầy hi vọng.",
        ],
        badge_bg=ORANGE_BRIGHT,
        source_text="Hoạt động Luyện tập, KHBD Bài 5",
        notes_text="SLIDE 9 — GIAO THỰC HÀNH (4p: 1p giao + 3p cá nhân). Click 1 hiện ví dụ mẫu.",
    )

    # Slide 10: Tiêu chí góp ý câu lệnh
    build_three_cards_slide(
        prs,
        badge="HOẠT ĐỘNG 4 • TRÌNH BÀY & GÓP Ý (3 PHÚT)",
        title="Chia sẻ câu lệnh trước lớp & Tiêu chí đánh giá",
        slide_num=10,
        cards=[
            ("1. ĐỦ 4 YẾU TỐ", "Có rõ Chủ thể, Bối cảnh, Phong cách nghệ thuật và Ánh sáng/Cảm xúc hay chưa?", BLUE_BG, BLUE),
            ("2. RÕ HÌNH ẢNH", "Người nghe đọc câu lệnh có hình dung ra ngay bức ảnh đẹp trong đầu không?", ORANGE_BG, ORANGE_BRIGHT),
            ("3. MANG BẢN SẮC", "Thể hiện đúng đam mê, cá tính riêng và thông điệp tích cực của người viết.", GREEN_BG, GREEN),
        ],
        source_text="KHBD Bài 5",
        notes_text="SLIDE 10 — CHIA SẺ & NHẬN XÉT (3p): Gọi 2–3 HS đọc câu lệnh vừa viết → Đối chiếu 3 tiêu chí (Click 1, 2, 3).",
    )

    # Slide 11: MCQ 1
    build_mcq_slide(
        prs,
        badge="HOẠT ĐỘNG 4 • KIỂM TRA NHANH (CÂU 1/2)",
        title="Câu 1: Bốn yếu tố cấu thành câu lệnh tạo ảnh AI",
        slide_num=11,
        question="Nhóm yếu tố nào sau đây giúp câu lệnh tạo ảnh AI chi tiết và sát ý tưởng nhất?",
        options=[
            ("A.", "Tên máy tính, dung lượng RAM, tốc độ mạng và mật khẩu."),
            ("B.", "Chủ thể chính, bối cảnh, phong cách nghệ thuật, ánh sáng và cảm xúc."),
            ("C.", "Chỉ cần gõ 1 từ khóa thật ngắn để AI tự đoán mọi thứ."),
            ("D.", "Tên giáo viên, ngày tháng năm sinh và địa chỉ nhà."),
        ],
        ans_letter="B",
        ans_explain="Đủ 4 yếu tố giúp AI hiểu rõ nội dung, phong cách và bầu không khí tác phẩm người dùng mong muốn.",
        source_text="Câu hỏi củng cố Bài 5",
        notes_text="SLIDE 11 — CÂU 1 (1,5p): HS chọn nhanh → Click 1 hiện Đáp án B.",
    )

    # Slide 12: MCQ 2
    build_mcq_slide(
        prs,
        badge="HOẠT ĐỘNG 4 • KIỂM TRA NHANH (CÂU 2/2)",
        title="Câu 2: Vai trò của con người trong sáng tạo cùng AI",
        slide_num=12,
        question="Trong quá trình sáng tạo sản phẩm đa phương tiện với AI, yếu tố nào quyết định giá trị độc đáo của tác phẩm?",
        options=[
            ("A.", "Giá tiền của phần mềm AI mà người dùng mua."),
            ("B.", "Ý tưởng, thông điệp, cảm xúc và bản sắc cá nhân của con người."),
            ("C.", "Việc sao chép nguyên si hình ảnh AI tạo ra mà không cần chỉnh sửa."),
            ("D.", "Số lượng hình ảnh AI sinh ra càng nhiều càng tốt."),
        ],
        ans_letter="B",
        ans_explain="AI chỉ là công cụ hỗ trợ trực quan hóa; ý tưởng và bản sắc cá nhân mới là linh hồn của tác phẩm.",
        source_text="Câu hỏi củng cố Bài 5",
        notes_text="SLIDE 12 — CÂU 2 (1,5p): HS chọn nhanh → Click 1 hiện Đáp án B.",
    )

    # Slide 13: Vận dụng
    build_vandung_slide(
        prs,
        badge="HOẠT ĐỘNG 5 • VẬN DỤNG (7 PHÚT)",
        title="Ý tưởng sản phẩm đa phương tiện & Giá trị bản sắc cá nhân",
        slide_num=13,
        task_label="NHIỆM VỤ CÁ NHÂN (Luyện tập trang 19 SGK — Phác thảo 2 phút tại lớp):",
        task_text="1. Nêu 1 ý tưởng sản phẩm đa phương tiện (poster, video, bài hát...) thể hiện đam mê của em cùng AI.\n2. Vì sao AI tạo ảnh rất đẹp nhưng bản sắc con người vẫn quyết định giá trị tác phẩm?",
        left_title="GỢI Ý Ý TƯỞNG SẢN PHẨM",
        left_items=[
            "Poster tuyên truyền bảo vệ động vật hoang dã / trường học xanh.",
            "Video ngắn giới thiệu đặc sản hoặc danh lam thắng cảnh quê hương.",
            "Tập tranh minh họa truyện ngắn do chính em sáng tác.",
        ],
        right_title="LÍ DO BẢN SẮC CON NGƯỜI LÀ SỐ 1",
        right_items=[
            "Con người có trải nghiệm sống, cảm xúc thật và câu chuyện riêng.",
            "Ý tưởng, thông điệp và sự tinh tế khi chọn lọc tạo nên “chất riêng”.",
            "Đạo đức và tôn trọng bản quyền làm tác phẩm có giá trị bền vững.",
        ],
        source_text="Phần Luyện tập, SGK trang 19",
        notes_text="SLIDE 13 — VẬN DỤNG (5p: 1p giao + 2p phác thảo + 2p gọi 2 HS chia sẻ). Click 1, 2 hiện 2 khung gợi ý.",
    )

    # Slide 14: Tổng kết & Dặn dò
    build_summary_hw_slide(
        prs,
        message_text="“AI là chiếc cọ vẽ thông minh giúp phá bỏ rào cản kĩ thuật,\nnhưng chính đam mê, cảm xúc và bản sắc riêng của em mới làm nên tác phẩm đáng nhớ!”",
        hw_items=[
            ("1. Hoàn thiện bài viết: ", "Viết đoạn văn 5 – 7 câu vào vở giải thích vì sao bản sắc cá nhân quyết định giá trị tác phẩm."),
            ("2. Ôn tập kiến thức: ", "Ghi nhớ Quy trình 3 bước, 4 yếu tố câu lệnh tạo ảnh và 3 nguyên tắc sáng tạo."),
            ("3. Chuẩn bị bài mới: ", "Đọc trước Bài 6: Nghề nghiệp tương lai trong SGK."),
        ],
        source_text=src,
        notes_text="SLIDE 14 — TỔNG KẾT & DẶN DÒ (2p + 3p dự phòng toàn tiết). Click 1 hiện BTVN.",
    )

    finalize_and_save_pptx(prs, pptx_path)

    build_khbd_docx({
        "lesson_title": "Bài 5. AI giúp thể hiện bản thân",
        "pptx_filename": pptx_name,
        "sgk_pages": "trang 17 – 19",
        "knowledge": [
            "Quy trình 3 bước thực hiện ý tưởng thể hiện bản thân cùng AI (Viết câu lệnh – Trực quan hóa – Dàn trang đa phương tiện).",
            "4 yếu tố cấu thành câu lệnh tạo ảnh AI và 3 nguyên tắc sử dụng AI tôn trọng bản quyền, đạo đức.",
        ],
        "competencies": [
            "Nêu được ví dụ và thiết kế được câu lệnh tạo ảnh thể hiện bản sắc, đam mê cá nhân.",
            "Giải thích được vai trò quyết định của ý tưởng và bản sắc con người trong sáng tạo cùng AI.",
        ],
        "qualities": [
            ("Trung thực và Trách nhiệm: ", "Tôn trọng bản quyền, không nhận vơ sản phẩm AI; kiên trì theo đuổi đam mê lành mạnh."),
        ],
        "activities": [
            {
                "heading": "1. Hoạt động 1: Khởi động (4 phút — Slide 1, 2)",
                "goal": "Gợi mở nhu cầu biến ý tưởng cá nhân thành sản phẩm trực quan khi còn rào cản kĩ thuật.",
                "content": "Trả lời nhanh câu hỏi khởi động (Slide 2) và xác định mục tiêu bài học (Slide 1).",
                "product": "Chia sẻ miệng của HS về đam mê và vai trò hỗ trợ của AI.",
                "left_steps": [
                    ("Bước 1. Chuyển giao nhiệm vụ (1 phút — Slide 1, 2): ", "GV giới thiệu mục tiêu (Slide 1) và nêu câu hỏi mở (Slide 2): AI giúp gì khi em có ý tưởng hay nhưng chưa giỏi vẽ/dựng clip?"),
                    ("Bước 2. Thực hiện nhiệm vụ (1 phút): ", "HS suy nghĩ cá nhân."),
                    ("Bước 3. Báo cáo, thảo luận (1 phút): ", "Gọi 2 HS chia sẻ ngắn."),
                    ("Bước 4. Kết luận, dẫn vào bài (1 phút): ", "GV chốt AI là trợ lí trực quan hóa và dẫn vào ví dụ bạn Minh."),
                ],
                "right_items": [
                    ("Định hướng (Slide 2):", "", True),
                    ("- ", "AI giúp phá bỏ rào cản kĩ thuật ban đầu, còn ý tưởng và bản sắc vẫn là của con người."),
                ],
            },
            {
                "heading": "2. Hoạt động 2: Khám phá 1 — Quy trình 3 bước sáng tạo cùng AI (10 phút — Slide 3 đến Slide 5)",
                "goal": "Mô tả được quy trình 3 bước thực hiện ý tưởng qua ví dụ bạn Minh (trang 18 SGK).",
                "content": "Đọc cá nhân mục 1 (Slide 3), phân tích vai trò Minh vs AI (Slide 4) và ghi bài (Slide 5).",
                "product": "Câu trả lời về 3 bước và phần ghi vở Mục 1.",
                "left_steps": [
                    ("Bước 1. Chuyển giao nhiệm vụ (1 phút — Slide 3): ", "GV chiếu sơ đồ 3 bước (Slide 3) và yêu cầu HS đọc mục 1 trang 18 SGK trong 3 phút, chỉ rõ 3 bước và vai trò của Minh – AI ở mỗi bước."),
                    ("Bước 2. Thực hiện nhiệm vụ (3 phút): ", "HS đọc SGK và gạch ý chính."),
                    ("Bước 3. Báo cáo, thảo luận (3 phút — Slide 4): ", "Gọi 2 HS trình bày; GV bấm hiện 3 thẻ trên Slide 4 và thảo luận câu hỏi mở rộng nếu bỏ Bước 3."),
                    ("Bước 4. Kết luận và Ghi bài (3 phút — Slide 5): ", "GV bấm hiện ✎ GHI BÀI Phần 1 trên Slide 5 cho HS ghi vở."),
                ],
                "right_items": [
                    ("✎ GHI BÀI — 1. Quy trình 3 bước (Slide 5):", "", True),
                    ("- Bước 1: ", "Viết câu lệnh miêu tả chi tiết ý tưởng."),
                    ("- Bước 2: ", "Trực quan hóa ý tưởng bằng công cụ AI."),
                    ("- Bước 3: ", "Dàn trang và hoàn thiện sản phẩm bằng năng lực đa phương tiện."),
                ],
            },
            {
                "heading": "3. Hoạt động 3: Khám phá 2 — 4 yếu tố câu lệnh & 3 nguyên tắc (11 phút — Slide 6 đến Slide 8)",
                "goal": "Phân tích được 4 yếu tố cấu thành câu lệnh tạo ảnh và 3 nguyên tắc dùng AI thể hiện bản thân.",
                "content": "Thảo luận nhóm 4 HS theo 2 dãy (SGK trang 18 – 19 / Slide 6 — Phiếu học tập số 1), báo cáo (Slide 7) và ghi bài (Slide 8).",
                "product": "Phiếu học tập số 1 và phần ghi vở Mục 2.",
                "left_steps": [
                    ("Bước 1. Chuyển giao nhiệm vụ (2 phút — Slide 6): ", "GV chia 2 dãy thảo luận nhóm 4 HS (3 phút): Dãy 1 phân tích 4 yếu tố câu lệnh tạo ảnh; Dãy 2 tóm tắt 3 nguyên tắc dùng AI trang 19 SGK."),
                    ("Bước 2. Thực hiện nhiệm vụ (3 phút): ", "Các nhóm hoàn thành Phiếu học tập số 1; GV lưu ý phân biệt Chủ thể chính với Bối cảnh."),
                    ("Bước 3. Báo cáo, thảo luận (3 phút — Slide 7): ", "Đại diện 2 dãy báo cáo; GV bấm hiện đối chiếu trên Slide 7 và thảo luận ý nghĩa “Con người là chủ thể sáng tạo”."),
                    ("Bước 4. Kết luận và Ghi bài (3 phút — Slide 8): ", "GV bấm hiện ✎ GHI BÀI Phần 2 trên Slide 8 cho HS ghi vở."),
                ],
                "right_items": [
                    ("✎ GHI BÀI — 2. Câu lệnh & Nguyên tắc (Slide 8):", "", True),
                    ("- 4 yếu tố câu lệnh: ", "Chủ thể chính; Bối cảnh; Phong cách nghệ thuật; Ánh sáng và cảm xúc."),
                    ("- 3 nguyên tắc: ", "Con người là chủ thể sáng tạo; AI hỗ trợ trực quan hóa; Hoàn thiện đa phương tiện, bảo đảm đạo đức và bản quyền."),
                ],
            },
            {
                "heading": "4. Hoạt động 4: Luyện tập — Thiết kế câu lệnh & Kiểm tra nhanh (10 phút — Slide 9 đến Slide 12)",
                "goal": "Tự viết được 1 câu lệnh đủ 4 yếu tố thể hiện đam mê cá nhân và củng cố qua 2 câu trắc nghiệm.",
                "content": "Viết câu lệnh cá nhân (Slide 9 – 10) và trả lời 2 câu trắc nghiệm nhanh (Slide 11 – 12).",
                "product": "Câu lệnh tạo ảnh hoàn chỉnh của HS và đáp án trắc nghiệm.",
                "left_steps": [
                    ("Bước 1. Giao nhiệm vụ (1 phút — Slide 9): ", "HS chọn 1 lĩnh vực yêu thích, điền 4 yếu tố và ghép thành 1 câu lệnh hoàn chỉnh trong 3 phút."),
                    ("Bước 2. Thực hiện nhiệm vụ (3 phút): ", "HS viết vào vở; GV hỗ trợ HS mô tả phong cách và ánh sáng."),
                    ("Bước 3. Chia sẻ & Góp ý (3 phút — Slide 10): ", "Gọi 2 – 3 HS đọc câu lệnh; lớp góp ý theo 3 tiêu chí trên Slide 10."),
                    ("Bước 4. Kiểm tra nhanh (3 phút — Slide 11, 12): ", "HS chọn đáp án Câu 1, Câu 2 → GV bấm hiện đáp án và giải thích."),
                ],
                "right_items": [
                    ("Tiêu chí câu lệnh tốt (Slide 10):", "", True),
                    ("- ", "Đủ 4 yếu tố; rõ hình ảnh; thể hiện đúng bản sắc cá nhân."),
                    ("Đáp án kiểm tra nhanh (Slide 11 – 12):", "", True),
                    ("- ", "Câu 1: B   |   Câu 2: B"),
                ],
            },
            {
                "heading": "5. Hoạt động 5: Vận dụng và Dặn dò (7 phút — Slide 13, 14)",
                "goal": "Đề xuất ý tưởng sản phẩm đa phương tiện và giải thích giá trị bản sắc cá nhân.",
                "content": "Phác thảo nhanh tại lớp (Slide 13) và hoàn thiện đoạn văn 5 – 7 câu ở nhà (Slide 14).",
                "product": "Ý tưởng sản phẩm và đoạn văn 5 – 7 câu về nhà.",
                "left_steps": [
                    ("Bước 1. Giao nhiệm vụ (1 phút — Slide 13): ", "HS chọn 1 ý tưởng sản phẩm đa phương tiện (Luyện tập trang 19 SGK) và chuẩn bị ý giải thích vai trò bản sắc cá nhân."),
                    ("Bước 2. Thực hiện nhiệm vụ (2 phút): ", "HS phác thảo nhanh ý tưởng ra vở."),
                    ("Bước 3. Chia sẻ nhanh (2 phút — Slide 13): ", "Gọi 2 HS nêu ý tưởng; GV bấm hiện khung gợi ý trên Slide 13."),
                    ("Bước 4. Tổng kết & Dặn dò (2 phút — Slide 14): ", "GV chốt thông điệp bài học và giao viết đoạn văn 5 – 7 câu, đọc trước Bài 6."),
                ],
                "right_items": [
                    ("Thông điệp bài học (Slide 14):", "", True),
                    ("- ", "“AI là chiếc cọ vẽ thông minh, nhưng đam mê, cảm xúc và bản sắc riêng của em mới làm nên tác phẩm đáng nhớ!”"),
                ],
            },
        ],
        "time_note": "Tổng thời gian giảng dạy 42 phút (4 + 10 + 11 + 10 + 7), dự phòng 3 phút — vừa khít 1 tiết 45 phút.",
        "worksheet_title": "PHỤ LỤC: PHIẾU HỌC TẬP SỐ 1 (DÙNG CHO HOẠT ĐỘNG 3 — 3 PHÚT)",
        "worksheet_rows": [
            ("Nhóm: ............................   Lớp: 9....", "Dãy:   ☐ Dãy 1 (4 yếu tố prompt)     ☐ Dãy 2 (3 nguyên tắc)"),
            ("Dãy 1: Nêu 4 yếu tố cấu thành câu lệnh tạo ảnh AI:", "1. ...............................   2. ...............................\n3. ...............................   4. ..............................."),
            ("Dãy 2: Tóm tắt 3 nguyên tắc dùng AI thể hiện bản thân:", "1. ..................................................................\n2. ..................................................................\n3. .................................................................."),
        ],
    }, docx_path)
    return docx_path, pptx_path


if __name__ == "__main__":
    for label, fn in [("Bai 3", build_bai_03), ("Bai 4", build_bai_04), ("Bai 5", build_bai_05)]:
        d, p = fn()
        res = audit_pair(d, p)
        print(f"{label} -> {res}")
