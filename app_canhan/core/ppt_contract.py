"""Hợp đồng kỹ thuật Tạo PowerPoint (.pptx) từ nhiều nguồn tài liệu (Word / PDF / Ảnh / Thư mục / ChatGPT).

Tham khảo & chuyển thể từ TaoBaiGiangBangAI_Source cho ứng dụng cá nhân Trợ lý Hoàng Thiên.
"""

from __future__ import annotations

from pathlib import Path

from core.config import REPO_ROOT

PPT_THEMES = {
    "navy": {
        "name": "Xanh Navy – Học thuật (Mặc định)",
        "header": "#1B365D",
        "accent": "#5B9BD5",
        "bg": "#F8FAFC",
        "text": "#1A202C",
        "box_q": "#EBF5FB",
        "box_sol": "#EAFAF1",
    },
    "teal": {
        "name": "Xanh Ngọc – Dịu mắt & Hiện đại",
        "header": "#0E6655",
        "accent": "#1ABC9C",
        "bg": "#F4FBF9",
        "text": "#1A202C",
        "box_q": "#E8F8F5",
        "box_sol": "#EAFAF1",
    },
    "indigo": {
        "name": "Tím Chàm – Sáng tạo",
        "header": "#312E81",
        "accent": "#818CF8",
        "bg": "#F5F3FF",
        "text": "#1E1B4B",
        "box_q": "#EEF2FF",
        "box_sol": "#ECFDF5",
    },
    "amber": {
        "name": "Cam Đất – Ấm áp & Năng động",
        "header": "#9A3412",
        "accent": "#F59E0B",
        "bg": "#FFFBF5",
        "text": "#1C1917",
        "box_q": "#FEF3C7",
        "box_sol": "#ECFDF5",
    },
    "dark": {
        "name": "Tối (Dark Mode) – Chiếu phòng tối",
        "header": "#0F172A",
        "accent": "#38BDF8",
        "bg": "#1E293B",
        "text": "#F8FAFC",
        "box_q": "#1E3A8A",
        "box_sol": "#064E3B",
    },
}

PPT_CONTRACT_RULES = """
HỢP ĐỒNG KỸ THUẬT TẠO POWERPOINT (.PPTX) BẮT BUỘC:
1. Cỡ chữ trình chiếu chuẩn 30 pt: Nội dung đề bài, 4 phương án trắc nghiệm (A, B, C, D) và từng bước lời giải tự luận mặc định cỡ chữ 30 pt (chỉ hạ tối thiểu xuống 26–28 pt ở bước hình học dài để không tràn khung; tuyệt đối không dùng chữ dưới 24 pt).
2. 100% Equation gốc (OMML): Mọi công thức Toán học phải dùng PowerPoint Equation gốc (`m:oMath` / `a14:m` qua `add_omml_inline` / `latex_to_omml`), tuyệt đối không để trần mã LaTeX (`$`, `\\frac`, `\\sqrt`, `\\begin{cases}`) và không dán ảnh công thức.
3. Quy tắc chống đè/tràn khung (`visible_len`):
   - Đo độ dài phương án theo ký tự hiển thị thực tế (loại bỏ thẻ LaTeX điều khiển).
   - Mọi câu trắc nghiệm chứa hệ phương trình (`\\begin{cases}`) hoặc phương án ngắn bắt buộc xếp lưới 2x2 rộng rãi (chiều cao mỗi ô >= 1.8 inch), tuyệt đối không xếp 4 hàng dọc hẹp gây đè dấu ngoặc nhọn.
   - Với lời giải tự luận, tự động cân trọng số chiều cao cho từng bước dựa trên số dòng, hệ phương trình và phân số.
4. Hiệu ứng lời giải từng bước phù hợp:
   - Trắc nghiệm: Click 1 highlight xanh chốt phương án đúng (`✓`); Click 2 hiện khung `💡 Giải nhanh / Lý giải vì sao chọn`.
   - Tự luận: Tách lời giải thành 2–4 bước độc lập (mỗi bước là một khối riêng), gắn hiệu ứng xuất hiện tuần tự theo từng cú nhấp chuột (`<p:timing>`), bước kết luận chốt đáp án nổi bật; ghi đầy đủ thang điểm chi tiết vào Speaker Notes.
5. Hình vẽ Hình học đi kèm (300 DPI): Tất cả câu hình học trong cả Trắc nghiệm và Tự luận bắt buộc có hình vẽ tọa độ giải tích chính xác 300 DPI (matplotlib, nền trắng sạch, nét đậm rõ ràng) đi kèm.
6. Cổng kiểm tra trực quan bắt buộc (Visual QA Gate): Sau khi dựng `.pptx`, kiểm tra XML (0 lỗi rò rỉ LaTeX, 0 chồng khung) và xuất ảnh kiểm tra đại diện nếu có PowerPoint, bảo đảm 0 lỗi đè chữ / tràn khung trước khi bàn giao.
""".strip()


def build_chatgpt_prep_prompt(kind: str = "giai_de") -> str:
    """Prompt mẫu để copy sang ChatGPT soạn nội dung trước khi dán vào Tab 7."""
    if kind == "bai_giang":
        return (
            "Hãy đóng vai giáo viên Toán/KHTN giỏi để biên soạn nội dung chi tiết cho bài giảng PowerPoint 5 giai đoạn từ tài liệu tôi gửi kèm.\n\n"
            "YÊU CẦU ĐỊNH DẠNG ĐẦU RA ĐỂ TÔI ĐƯA VÀO PHẦN MỀM TẠO SLIDE TỰ ĐỘNG:\n"
            "1. Chia rõ từng Hoạt động (Khởi động, Hình thành kiến thức, Luyện tập, Vận dụng), ghi rõ thời lượng từng hoạt động.\n"
            "2. Giữ đúng trình tự sư phạm: Giao nhiệm vụ -> Câu hỏi gợi mở -> Chốt kiến thức (đánh dấu rõ mục [GHI BÀI]).\n"
            "3. Mọi công thức Toán học viết bằng LaTeX chuẩn đặt trong dấu `$ ... $` (ví dụ `$x^2 + 2x = 0$`, `$\\frac{1}{2}$`, `$\\widehat{AOB} = 60^\\circ$`).\n"
            "4. Không dùng dấu tương đương `$\\Leftrightarrow$` (dùng `suy ra` hoặc `$\\Rightarrow$`), không kết luận tập nghiệm `$S = \\{...\\}$`.\n"
            "5. Với các bài tập hoặc câu hỏi trắc nghiệm cuối hoạt động: ghi rõ Đáp án đúng + Giải thích ngắn gọn từng bước.\n"
            "6. Với các câu có hình vẽ: thêm dòng `[HÌNH VẼ: mô tả chi tiết các điểm, cạnh, góc, số đo cần vẽ]`.\n\n"
            "Hãy trình bày sạch sẽ, chính xác 100% số liệu theo tài liệu gốc."
        )
    return (
        "Hãy giải chi tiết và chuẩn hóa toàn bộ đề thi / đề cương tôi gửi kèm để tôi đưa vào phần mềm tạo PowerPoint bài giải tự động.\n\n"
        "YÊU CẦU ĐỊNH DẠNG ĐẦU RA:\n"
        "1. Với từng câu TRẮC NGHIỆM:\n"
        "   - Ghi nguyên văn câu hỏi và 4 phương án A., B., C., D.\n"
        "   - Ghi dòng `Đáp án đúng: [A/B/C/D]`\n"
        "   - Ghi dòng `Giải nhanh: [1–2 câu lý giải ngắn gọn vì sao chọn đáp án đó]`\n"
        "   - Nếu là câu hình học, thêm dòng `[HÌNH VẼ: mô tả đầy đủ giả thiết hình học để vẽ]`.\n"
        "2. Với từng ý TỰ LUẬN:\n"
        "   - Ghi nguyên văn đề bài và điểm số từng ý.\n"
        "   - Chia lời giải thành 2 đến 4 bước rõ ràng: `Bước 1: ...`, `Bước 2: ...`, `Kết luận: ...` (kèm thang điểm từng bước).\n"
        "   - Nếu là bài hình học, thêm dòng `[HÌNH VẼ: mô tả đầy đủ các điểm, đường tròn, tiếp tuyến, góc vuông...]`.\n"
        "3. Mọi công thức Toán học viết bằng LaTeX chuẩn trong `$ ... $` (ví dụ `$\\frac{a}{b}$`, `$\\sqrt{x}$`, `$\\begin{cases} x+y=1 \\\\ 2x-y=5 \\end{cases}$`, `$\\widehat{ABC}$`).\n"
        "4. Không dùng dấu tương đương `$\\Leftrightarrow$` và không kết luận tập nghiệm `$S = \\{...\\}$`.\n\n"
        "Hãy tự tính toán kiểm tra lại thật kỹ để bảo đảm chính xác tuyệt đối 100%."
    )


def build_ppt_from_sources_prompt(
    sources: list[str],
    output_dir: str | Path,
    mode: str,
    extra_notes: str = "",
    contract_opts: dict | None = None,
    theme_key: str = "navy",
    custom_bg_path: str = "",
) -> str:
    opts = contract_opts or {}
    out_dir = Path(output_dir)
    engine_1 = REPO_ROOT / "TROLYTHIEN" / "TEMP" / "21.12" / "ppt_giai_de_engine.py"
    engine_2 = REPO_ROOT / "TROLYTHIEN" / "TEMP" / "10.12" / "ppt_math_engine.py"
    docx_helper = REPO_ROOT / "TROLYTHIEN" / "engine" / "de_cuong_docx_helper.py"

    src_lines = "\n".join(f"- {s}" for s in sources)
    mode_desc = (
        "BÀI GIẢI ĐỀ THI / ĐỀ CƯƠNG CHI TIẾT (theo Hợp đồng 30pt, hiệu ứng từng bước)"
        if mode == "giai_de"
        else "BÀI GIẢNG SƯ PHẠM 5 GIAI ĐOẠN (28–30pt, ✎ GHI BÀI sau khi HS thực hiện nhiệm vụ, củng cố & tự luận)"
    )

    if theme_key == "custom" and custom_bg_path.strip():
        theme_desc = (
            f"GIAO DIỆN / BACKGROUND TÙY CHỈNH: Dùng ảnh nền `{custom_bg_path.strip()}` "
            "(căng vừa khít slide 13.333 x 7.5 inch ở lớp dưới cùng, đảm bảo độ tương phản chữ dễ đọc)."
        )
    else:
        t = PPT_THEMES.get(theme_key, PPT_THEMES["navy"])
        theme_desc = (
            f"GIAO DIỆN / MÀU SẮC PPTX ({t['name']}):\n"
            f"- Thanh Header / Bìa: {t['header']}\n"
            f"- Đường nhấn (Accent): {t['accent']}\n"
            f"- Nền Slide: {t['bg']}  |  Màu chữ chính: {t['text']}\n"
            f"- Nền hộp Đề bài: {t['box_q']}  |  Nền hộp Lời giải: {t['box_sol']}"
        )

    extra_checks: list[str] = []
    if opts.get("font_30", True):
        extra_checks.append("- Bắt buộc cỡ chữ nội dung chính 30 pt.")
    if opts.get("omml", True):
        extra_checks.append("- Bắt buộc 100% công thức dùng Word/PowerPoint Equation gốc (OMML).")
    if opts.get("step_anim", True):
        extra_checks.append("- Bắt buộc gắn hiệu ứng từng bước: Trắc nghiệm (Click 1 chốt đáp án xanh -> Click 2 hiện lý giải); Tự luận (mỗi bước hiện theo click).")
    if opts.get("geom_300dpi", True):
        extra_checks.append("- Bắt buộc vẽ hình học tọa độ giải tích 300 DPI đi kèm cho mọi câu hình học (cả TN và TL).")
    if opts.get("visual_qa", True):
        extra_checks.append("- Bắt buộc kiểm tra XML (0 lỗi LaTeX, 0 chồng khung) và rà soát trực quan không đè/tràn khung.")

    checks_block = "\n".join(extra_checks)
    notes_block = f"\nGhi chú bổ sung từ giáo viên: {extra_notes.strip()}" if extra_notes.strip() else ""

    return (
        "Bạn là Trợ lý Sư phạm Hoàng Thiên. Hãy đọc kỹ tài liệu nguồn và tạo tệp trình chiếu PowerPoint (.pptx) hoàn chỉnh.\n\n"
        f"CHẾ ĐỘ THỰC HIỆN: {mode_desc}\n\n"
        "NGUỒN ĐẦU VÀO (tệp hoặc thư mục chứa PDF / Word / Ảnh / LaTeX / Text / Markdown):\n"
        f"{src_lines}\n\n"
        f"THƯ MỤC XUẤT KẾT QUẢ (.pptx):\n{out_dir.resolve()}\n\n"
        f"{theme_desc}\n\n"
        "ENGINE HỖ TRỢ CÓ SẴN TRONG HỆ THỐNG (hãy tái sử dụng trực tiếp nếu tồn tại):\n"
        f"- Engine PPTX Hợp đồng 30pt: {engine_1}\n"
        f"- Engine Math OMML gốc: {engine_2}\n"
        f"- Bộ chuyển LaTeX sang OMML: {docx_helper}\n\n"
        f"{PPT_CONTRACT_RULES}\n\n"
        "YÊU CẦU KÍCH HOẠT TỪ NGƯỜI DÙNG:\n"
        f"{checks_block}{notes_block}\n\n"
        "HƯỚNG DẪN THỰC THI:\n"
        "1. Đọc toàn bộ nội dung từ nguồn đầu vào (nếu là PDF scan thì xuất ảnh rồi xem; nếu là `.docx` thì trích xuất cả text, bảng và OMML; nếu là `.txt`/`.md` dán từ ChatGPT thì tôn trọng cấu trúc câu/bài và rà soát chính xác toán học).\n"
        "2. Tự tính toán kiểm chứng bằng Python để bảo đảm 100% chính xác khoa học.\n"
        "3. Vẽ đầy đủ hình vẽ Hình học 300 DPI bằng matplotlib cho mọi câu hình học hoặc thẻ `[HÌNH VẼ: ...]` và chèn vào slide.\n"
        f"4. Dựng file `.pptx` vào đúng thư mục xuất `{out_dir.resolve()}` theo đúng Giao diện / Màu sắc đã chọn.\n"
        "5. Tự kiểm tra XML (0 lỗi rò rỉ LaTeX, 0 lỗi chồng khung) trước khi kết thúc.\n"
        "6. Dòng cuối cùng in đúng định dạng:\n"
        "KET_QUA: <đường dẫn tuyệt đối tới tệp .pptx chính vừa tạo>\n"
    )


def build_ppt_followup_prompt(
    pptx_path: str | Path,
    user_request: str,
    output_dir: str | Path,
    sources: list[str] | None = None,
) -> str:
    p = Path(pptx_path)
    out_dir = Path(output_dir)
    src_note = ""
    if sources:
        src_note = "\nTài liệu nguồn ban đầu (tham chiếu khi cần):\n" + "\n".join(f"- {s}" for s in sources) + "\n"
    return (
        "Bạn là Trợ lý Sư phạm Hoàng Thiên. Hãy **chỉnh sửa trực tiếp bài giảng PowerPoint (.pptx)** vừa tạo theo yêu cầu mới của giáo viên.\n\n"
        f"TỆP PPTX HIỆN TẠI: `{p.resolve()}`\n"
        f"THƯ MỤC XUẤT: `{out_dir.resolve()}`\n"
        f"{src_note}\n"
        f"YÊU CẦU CHỈNH SỬA CỦA GIÁO VIÊN:\n{user_request.strip()}\n\n"
        "QUY TẮC BẮT BUỘC:\n"
        "- Giữ nguyên các slide đã đạt, chỉ sửa/bổ sung đúng các nội dung giáo viên yêu cầu.\n"
        "- Tuân thủ Hợp đồng 30pt, 100% Equation gốc (OMML), hiệu ứng từng bước, không chồng đè khung.\n"
        f"- Ghi đè trực tiếp vào `{p.resolve()}` (hoặc lưu phiên bản cập nhật cùng thư mục) và kiểm tra XML sạch lỗi.\n"
        f"- Dòng cuối cùng in đúng: `KET_QUA: {p.resolve()}`\n"
    )
