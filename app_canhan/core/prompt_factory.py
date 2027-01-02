"""Xây dựng prompt chuẩn theo đúng các hợp đồng trong TROLYTHIEN & app_trolythien."""

from __future__ import annotations

from pathlib import Path

from core.config import TROLYTHIEN_DIR, read_contract
from core.khbd_auditor import run_deterministic_khbd_audit
from core.school_profile import format_profile_context

SUPPORTED_INPUT_EXT = {
    ".docx", ".doc", ".pdf", ".md", ".txt", ".xlsx",
    ".png", ".jpg", ".jpeg", ".webp", ".bmp",
    ".m4a", ".mp3", ".wav", ".aac", ".mp4", ".ogg",
}


def _describe_inputs(input_path: str, extra_notes: str = "") -> str:
    lines: list[str] = []
    raw = (input_path or "").strip()
    if raw:
        p = Path(raw)
        if p.is_dir():
            files = sorted(
                f for f in p.rglob("*")
                if f.is_file() and f.suffix.lower() in SUPPORTED_INPUT_EXT and not f.name.startswith("~$")
            )
            lines.append(f"THƯ MỤC ĐẦU VÀO: {p.resolve()} ({len(files)} tệp)")
            for f in files[:60]:
                lines.append(f"- {f.resolve()}")
            if len(files) > 60:
                lines.append(f"- ... (còn {len(files) - 60} tệp nữa)")
        elif p.is_file():
            lines.append(f"TỆP ĐẦU VÀO: {p.resolve()}")
        else:
            lines.append(f"ĐƯỜNG DẪN ĐẦU VÀO: {raw}")
    if (extra_notes or "").strip():
        lines.append("\nYÊU CẦU / GHI CHÚ BỔ SUNG CỦA GIÁO VIÊN:")
        lines.append(extra_notes.strip())
    return "\n".join(lines) if lines else "Không có tệp đầu vào cụ thể."


AGENTS_HARD_GATES = (
    "\n\nQUY CHUẨN CỨNG HỆ THỐNG (BẮT BUỘC VƯỢT QUA HARD GATE TỰ ĐỘNG):\n"
    "1. 100% CÔNG THỨC TOÁN/KHTN TRONG WORD (.docx) BẮT BUỘC DÙNG NATIVE WORD EQUATION (OMML `m:oMath`) "
    "qua `TROLYTHIEN.engine.word_math_helper`; TUYỆT ĐỐI CẤM text Unicode thô (`(x+y)/4`, `x²`, `góc M = 100°`).\n"
    "2. Ký hiệu cung tròn bắt buộc dùng Office Math Accent `m:acc` với `\\u23DC`; TUYỆT ĐỐI CẤM ký tự thô `⌒` (U+2312).\n"
    "3. Dấu ngoặc kép trong Word dùng dấu nháy cong hành chính `“` (U+201C) và `”` (U+201D); "
    "TUYỆT ĐỐI CẤM rò rỉ Markdown rác (`***`, `**`), chữ rác `phantom`, hoặc thẻ `khbd-ill:`.\n"
    "4. Header/Footer Word kẻ đơn xanh dương `#5B9BD5` (Trường THCS Trần Phú | GV: Hoàng Tấn Thiên | Môn / - Trang X - / Năm học 2026-2027).\n"
    "5. Văn bản hành chính tuân thủ mô hình chính quyền 2 cấp (TUYỆT ĐỐI KHÔNG dùng Phòng GD&ĐT, UBND huyện).\n"
    "6. Với KHBD: không dùng dấu `⇔` / `\\Leftrightarrow`, không dùng tập nghiệm `S = {...}`, bảo đảm có hình ảnh nhúng (`a:blip >= 1`) cho bài Hình học / Luyện tập chung / Ôn tập.\n"
    "7. XUỐNG DÒNG BẮT BUỘC TRONG TOÀN BỘ APP: MỌI ý `a)`, `b)`, `c)`, `d)`, MỌI `Bước 1`, `Bước 2`, `Bước 3`, `Bước 4`, và MỌI chỉ mục `(i)`, `(ii)`, `(iii)`, `(iv)` trong tất cả tài liệu xuất ra (KHBD, Báo cáo, Biên bản, Bài tập, Đề thi, PowerPoint) BẮT BUỘC xuống dòng thành một đoạn (`<w:p>`) riêng biệt. TUYỆT ĐỐI KHÔNG viết gộp dính liền trên cùng một đoạn.\n"
)


def _common_footer(output_dir: Path, include_hard_gate: bool = True) -> str:
    hg = AGENTS_HARD_GATES if include_hard_gate else ""
    return (
        f"{hg}"
        "\n\nRÀNG BUỘC THỰC THI NHANH & CHÍNH XÁC:\n"
        f"- Chỉ đọc đúng tệp/thư mục đầu vào đã nêu ở trên; BỎ QUA mọi đường dẫn cũ trong hợp đồng (như `KHBD/FILE BAI HOC/`, `Ket_qua/`).\n"
        f"- Chỉ ghi file thành phẩm vào thư mục: {output_dir.resolve()}\n"
        "- Thực hiện gọn, trực tiếp trong ít bước nhất (mục tiêu ≤ 8–10 lượt tool cho 1 bài): đọc tài liệu → viết 1 script Python xuất thẳng `.docx` (dùng `TROLYTHIEN/engine/word_math_helper.py` nếu có) → chạy 1 lần kiểm tra → chốt `KET_QUA:`.\n"
        "- Giữ nguyên tiếng Việt có dấu UTF-8, tuyệt đối không ghi đè file gốc, không tự ý tìm kiếm lan man trong toàn bộ repo.\n"
        "- Dòng cuối cùng bắt buộc ghi đúng định dạng:\n"
        "KET_QUA: <đường dẫn tuyệt đối đến file thành phẩm chính>\n"
    )


# ---------------------------------------------------------------------------
# MỤC 1: TẠO KHBD
# ---------------------------------------------------------------------------
def build_khbd_prompt(info: dict, input_path: str, output_dir: Path, notes: str = "") -> str:
    c1 = read_contract("01_soan_khbd.md")
    is_batch = bool(info.get("hang_loat"))
    c2 = ("\n\n" + read_contract("01_soan_khbd_hang_loat.md")) if is_batch else ""
    ref_dir = info.get("ref_dir", "").strip()
    ref_block = (
        f"- Thư mục / Tệp Phụ lục 3 & PPCT đối chiếu (BẮT BUỘC ĐỌC để lấy đúng số tiết và mã Khung Năng lực số NLS): `{ref_dir}`\n"
        if ref_dir
        else "- Thư mục Phụ lục 3 / PPCT: (Chưa chọn riêng — tự kiểm tra nếu có file Phụ lục/PPCT nằm chung trong thư mục Bước 1).\n"
    )
    extra_atts = [str(p).strip() for p in (info.get("extra_attachments") or []) if str(p).strip()]
    att_block = ""
    if extra_atts:
        att_lines = "\n".join(f"  + `{Path(p).resolve()}`" for p in extra_atts)
        att_block = (
            "\nTÀI LIỆU ĐÍNH KÈM MỞ RỘNG (ĐỀ THI / ĐỀ CƯƠNG / MA TRẬN / PHIẾU BÀI TẬP — BẮT BUỘC ĐỌC & LỒNG GHÉP):\n"
            f"{att_lines}\n"
            "- Hãy đọc kỹ các tài liệu đính kèm trên và chọn lọc câu hỏi/bài tập/nội dung phù hợp để lồng ghép tự nhiên vào các hoạt động Luyện tập, Vận dụng hoặc Đánh giá cuối bài của KHBD (theo đúng định hướng trong Ghi chú nếu có).\n"
        )
    co_hs_hoa_nhap = bool(info.get("co_hs_hoa_nhap", False))
    inclusive_block = ""
    if co_hs_hoa_nhap:
        inclusive_block = (
            "\nYÊU CẦU BẮT BUỘC VỀ GIÁO DỤC HÒA NHẬP (LỚP CÓ HỌC SINH HÒA NHẬP — ĐANG BẬT):\n"
            "1. **Trong Mục I (MỤC TIÊU):** Bổ sung rõ yêu cầu phân hóa riêng cho **Học sinh hòa nhập** (ở mục Kiến thức, Năng lực, Phẩm chất): "
            "tập trung vào kiến thức nền tảng cốt lõi, mức độ nhận biết – thực hành đơn giản, không yêu cầu chứng minh phức tạp, chú trọng hình thành sự tự tin và kỹ năng hợp tác.\n"
            "2. **Trong Mục III (TIẾN TRÌNH DẠY HỌC):** Ở CÁC HOẠT ĐỘNG DẠY HỌC (Khởi động, Hình thành kiến thức, Luyện tập, Vận dụng), "
            "BẮT BUỘC thể hiện rõ phần hỗ trợ/nhiệm vụ riêng dành cho **HS hòa nhập** (ghi rõ nhãn `Đối với HS hòa nhập:` trong cả cột *Hoạt động của GV - HS* và *Nội dung dạy học*: "
            "GV hướng dẫn trực tiếp từng bước ngắn, phân công bạn học cùng bàn hỗ trợ, giao câu hỏi/bài tập vừa sức có gợi ý trực quan, kịp thời động viên khích lệ).\n"
        )
    noi_1_file = bool(info.get("noi_thanh_1_file", True))
    gv_name = (info.get("giao_vien") or "Hoàng Tấn Thiên").strip()
    mon_txt = (info.get("mon") or "Toán").strip()
    phan_mon = (info.get("phan_mon") or "").strip()
    footer_mon = f"{mon_txt} ({phan_mon})" if phan_mon else mon_txt
    phan_mon_line = (
        f"- Phân môn: {phan_mon} (ghi rõ trên Footer `Môn: {footer_mon}` và đối chiếu đúng phân môn trong Phụ lục 3)\n"
        if phan_mon
        else (
            "- Phân môn (nếu là môn Toán): Tự xác định đúng phân môn (Đại số / Hình học / Số học / Thống kê và Xác suất / HĐTN) theo bài học & Phụ lục 3 và ghi rõ trên Footer.\n"
            if "toán" in mon_txt.lower()
            else ""
        )
    )
    sign_block = ""
    if noi_1_file:
        sign_block = (
            "\nBIỂU MẪU KÝ DUYỆT CUỐI FILE (BẮT BUỘC ĐẶT Ở VỊ TRÍ CUỐI CÙNG CỦA TỆP HOÀN CHỈNH):\n"
            "- Thiết kế đúng bố cục chuẩn sau bằng bảng không viền (`borders=none`), phông Times New Roman cỡ 13pt:\n"
            "  * Hàng 1 (2 cột đều 50%–50%, căn giữa mỗi cột, IN ĐẬM): Cột trái `TỔ CHUYÊN MÔN` | Cột phải `GIÁO VIÊN`.\n"
            "  * Chừa khoảng trống ký tên ~3–4 dòng (~2,8–3,2 cm).\n"
            f"  * Hàng 2 (2 cột đều 50%–50%, căn giữa mỗi cột, IN ĐẬM): Cột trái để trống (để Tổ trưởng ký & ghi tên) | Cột phải ghi đúng tên giáo viên: `{gv_name}`.\n"
            "  * Hàng 3 (gộp 2 cột căn giữa toàn trang, cách hàng trên 1 dòng trống, IN ĐẬM VÀ GẠCH CHÂN `bold=True, underline=True`): `BAN GIÁM HIỆU`.\n"
            "- **QUY TẮC DÀN TRANG KHỐI KÝ DUYỆT (RẤT QUAN TRỌNG):** Đặt thuộc tính giữ liền khối (`<w:cantSplit/>` cho từng hàng bảng + `keep_with_next = True` cho các đoạn trong hàng 1 và hàng 2) sao cho **nếu cuối trang cuối cùng của giáo án còn đủ chỗ thì biểu mẫu ký duyệt nằm gọn ngay trên cùng trang đó; nếu không đủ chỗ thì TỰ ĐỘNG chuyển nguyên cả khối ký duyệt sang đầu trang mới** (tuyệt đối không để tách rời `TỔ CHUYÊN MÔN / GIÁO VIÊN` ở trang trên còn tên GV & `BAN GIÁM HIỆU` rớt sang trang dưới).\n"
        )
    if is_batch and noi_1_file:
        mon_slug = "".join(c for c in (info.get("mon", "KHBD") or "KHBD") if c.isalnum()) or "KHBD"
        lop_slug = "".join(c for c in str(info.get("lop", "")) if c.isalnum())
        pm_slug = ("_" + "".join(c for c in phan_mon if c.isalnum())) if phan_mon else ""
        merged_name = f"KHBD_Tong_Hop_{mon_slug}{lop_slug}{pm_slug}_Hoan_Chinh.docx"
        mode_block = (
            "CHẾ ĐỘ THỰC THI: SOẠN KHBD HÀNG LOẠT NHIỀU BÀI VÀ GHÉP THÀNH 1 TỆP HOÀN CHỈNH.\n"
            "- Duyệt từng tệp PDF/Word bài học trong thư mục đầu vào theo đúng thứ tự tiết/PPCT (bỏ qua không soạn lại file Phụ lục/PPCT nếu nằm chung), tự trích xuất chính xác Tên bài, Số tiết cho từng bài.\n"
            "- Không bỏ sót bài Luyện tập chung / Bài tập cuối chương / Ôn tập.\n"
            f"- Soạn đầy đủ từng bài (để không bị cắt cụt nội dung), lưu các bản lẻ gọn trong thư mục con `{ (output_dir / 'bai_le').resolve() }`, sau đó **BẮT BUỘC GHÉP TOÀN BỘ CÁC BÀI THEO ĐÚNG THỨ TỰ THÀNH 1 TỆP WORD (.docx) HOÀN CHỈNH DUY NHẤT** tại:\n"
            f"  `{(output_dir / merged_name).resolve()}`\n"
            "- Yêu cầu kỹ thuật khi ghép file: chèn ngắt trang (`page_break`) sạch sẽ giữa các bài, giữ nguyên 100% Header/Footer Phụ lục 4 THCS Trần Phú, đánh số trang liên tục, bảo toàn toàn bộ công thức OMML (`m:oMath`), hình ảnh nhúng (`a:blip`, sao chép đầy đủ relationship rId khi ghép hoặc sinh trực tiếp toàn bộ vào cùng 1 `Document` theo hàm từng bài để không bao giờ lỗi ảnh/công thức) và bảng biểu chuẩn 0pt.\n"
            f"{sign_block}"
            f"- Dòng `KET_QUA:` bắt buộc ghi đường dẫn tuyệt đối đến tệp tổng hợp hoàn chỉnh: `{(output_dir / merged_name).resolve()}`.\n"
        )
    elif is_batch:
        mode_block = (
            "CHẾ ĐỘ THỰC THI: SOẠN KHBD HÀNG LOẠT NHIỀU BÀI (XUẤT RIÊNG TỪNG BÀI).\n"
            "- Duyệt từng tệp PDF/Word bài học trong thư mục đầu vào (bỏ qua không soạn lại file Phụ lục/PPCT nếu nằm chung), tự trích xuất chính xác Tên bài, Số tiết (đối chiếu Phụ lục 3 / PPCT) cho từng tệp.\n"
            f"- Xuất MỖI BÀI thành một tệp Word (.docx) độc lập đặt tên gọn sạch trong `{output_dir.resolve()}`.\n"
            "- Không bỏ sót bài Luyện tập chung / Bài tập cuối chương / Ôn tập.\n"
            "- Dòng `KET_QUA:` ghi đường dẫn tệp `.docx` cuối cùng hoặc thư mục chứa các tệp đã tạo.\n"
        )
    else:
        mode_block = (
            "CHẾ ĐỘ THỰC THI: SOẠN NHANH 1 BÀI KHBD DUY NHẤT.\n"
            f"- Tên bài dạy: {info.get('ten_bai', '') or '(Tự lấy đúng tên bài từ tệp PDF đầu vào)'}\n"
            f"- Số tiết: {info.get('so_tiet', '')}\n"
            "- Chỉ làm đúng 1 tệp đầu vào này, KHÔNG quét thêm thư mục khác.\n"
            f"{sign_block}"
        )
    return (
        "Bạn là Trợ lý Sư phạm Hoàng Thiên. Hãy soạn Kế hoạch bài dạy (KHBD) chuẩn Công văn 5512 "
        "và xuất tệp Word (.docx) hoàn chỉnh.\n\n"
        f"{mode_block}\n"
        "THÔNG TIN CHUNG:\n"
        f"- Môn học: {mon_txt}\n"
        f"{phan_mon_line}"
        f"- Khối / Lớp: {info.get('lop', '')}\n"
        f"- Bộ sách: {info.get('bo_sach', '') or '(Tự nhận diện từ PDF đầu vào)'}\n"
        f"- Giáo viên: {info.get('giao_vien', '')}\n"
        f"- Trường / Đơn vị: {info.get('don_vi', '')}\n"
        f"{ref_block}"
        f"{att_block}"
        f"{inclusive_block}"
        f"{format_profile_context()}\n"
        "QUY ĐỊNH TÍCH HỢP MỚI NHẤT (BẮT BUỘC TUÂN THỦ):\n"
        "- **Khung Năng lực số (NLS — BẮT BUỘC 100% PHẢI SOẠN):** Đối chiếu đúng bài học với Phụ lục 3 / PPCT. Nếu bài có đăng ký NLS thì BẮT BUỘC 100% ghi đúng 1-1 Mã chỉ báo và Câu mô tả hành động ở Mục tiêu và lồng ghép vào các hoạt động trong Tiến trình dạy học, định dạng **IN ĐẬM, NGHIÊNG (`bold italic`)** trong file Word. Nếu bài không đăng ký NLS trong Phụ lục 3 thì không tự thêm.\n"
        "- **Khung Năng lực Trí tuệ nhân tạo (AI):** Nếu trong Phụ lục 3 / PPCT của bài đó **có đăng ký khung năng lực AI** thì **cứ soạn lồng ghép bình thường** (đúng mã & mô tả trong Phụ lục 3, định dạng in đậm nghiêng đồng bộ), KHÔNG bỏ đi.\n\n"
        "FORM GIÁO ÁN CHUẨN PHỤ LỤC 4 & CÔNG VĂN 5512 (BẮT BUỘC ĐẠT 100% KHI DUYỆT HỒ SƠ):\n"
        "1. **Khổ giấy, Font & Lề trang (Phụ lục 4 Trường THCS Trần Phú):** Khổ A4, 100% phông **Times New Roman cỡ 13pt** (in đứng); Lề Trên `1.5 cm`, Dưới `1.5 cm`, Trái `2.0 cm`, Phải `1.5 cm`; Dãn dòng: Before `0pt`, After `3pt`, Single (hoặc 1.15).\n"
        "2. **Header & Footer bắt buộc (kẻ đơn xanh dương `#5B9BD5`):**\n"
        f"   - Header: Trái `Trường THCS Trần Phú` | Phải `Giáo viên: {info.get('giao_vien', 'Hoàng Tấn Thiên')}`.\n"
        f"   - Footer: Trái `Môn: {footer_mon}` | Giữa `- Trang [X] -` (trường XML PAGE tự động) | Phải `Năm học: 2026 - 2027`.\n"
        "3. **Thông tin đầu bài dạy chuẩn Phụ lục 4 CV 5512:** **TUYỆT ĐỐI KHÔNG** chèn bảng/dòng `Ngày soạn`, `Ngày dạy`, `Tuần`, `Tiết theo PPCT` ở đầu bài dạy! Chỉ trình bày gọn đúng 3 dòng chuẩn Phụ lục 4: **TÊN BÀI DẠY** (in hoa đậm, căn giữa) → `Môn học/Hoạt động giáo dục: ...; lớp: ...` → `Thời gian thực hiện: (... tiết)`.\n"
        "4. **Cấu trúc 3 phần chuẩn mực:** `I. MỤC TIÊU` (1. Kiến thức; 2. Năng lực gồm a) Năng lực chung, b) Năng lực đặc thù, c) Năng lực số NLS bắt buộc in đậm nghiêng nếu có trong PL3; 3. Phẩm chất) → `II. THIẾT BỊ DẠY HỌC VÀ HỌC LIỆU` → `III. TIẾN TRÌNH DẠY HỌC` (tuyệt đối KHÔNG kèm số tiết/số phút ở tiêu đề Mục III; mỗi hoạt động trình bày đủ 4 bước *Chuyển giao nhiệm vụ / Thực hiện nhiệm vụ / Báo cáo, thảo luận / Kết luận, nhận định* trong bảng 2 cột có tiêu đề ĐÚNG CHÍNH XÁC là **`HOẠT ĐỘNG CỦA GV - HS`** | **`NỘI DUNG DẠY HỌC`** — tuyệt đối KHÔNG ghi `DỰ KIẾN SẢN PHẨM`, lề trái/phải trong ô bảng `0pt`).\n\n"
        f"{_describe_inputs(input_path, notes)}\n\n"
        "HỢP ĐỒNG & QUY CHUẨN SOẠN KHBD:\n"
        f"{c1}{c2}"
        f"{_common_footer(output_dir)}"
    )


# ---------------------------------------------------------------------------
# MỤC 2: TẠO BÁO CÁO KIỂM TRA NỘI BỘ
# ---------------------------------------------------------------------------
def build_ktnb_prompt(info: dict, input_path: str, output_dir: Path, notes: str = "") -> str:
    c1 = read_contract("08_tao_bao_cao.md")
    c2 = read_contract("03_duyet_giao_an.md")
    return (
        "Bạn là Trợ lý Sư phạm Hoàng Thiên. Hãy soạn Báo cáo / Biên bản Kiểm tra nội bộ "
        "chuẩn Nghị định 30/2020/NĐ-CP (mô hình chính quyền 2 cấp, không dùng Phòng GD&ĐT) "
        "và xuất tệp Word (.docx) hoàn chỉnh.\n\n"
        "THÔNG TIN KIỂM TRA NỘI BỘ:\n"
        f"- Loại văn bản: {info.get('loai_van_ban', 'Báo cáo kết quả kiểm tra nội bộ')}\n"
        f"- Đối tượng / Giáo viên được kiểm tra: {info.get('doi_tuong', '')}\n"
        f"- Chuyên đề / Nội dung kiểm tra: {info.get('noi_dung', '')}\n"
        f"- Thời gian kiểm tra: {info.get('thoi_gian', '')}\n"
        f"- Tổ chuyên môn / Đơn vị: {info.get('don_vi', '')}\n"
        f"- Người kiểm tra / Tổ trưởng: {info.get('nguoi_kiem_tra', '')}\n"
        f"{format_profile_context()}\n"
        f"{_describe_inputs(input_path, notes)}\n\n"
        "LƯU Ý BẮT BUỘC:\n"
        "- Bất kỳ số liệu/nhận xét nào chưa chốt hoặc cần tổ trưởng duyệt lại phải IN CHỮ ĐỎ (#FF0000) trong file Word và `\\textcolor{red}{...}` trong file `.tex`.\n"
        f"- XUẤT ĐỒNG THỜI ĐÚNG 2 TỆP CÙNG TÊN TRONG `{output_dir.resolve()}`: tệp Word (`.docx` — file chính ghi ở dòng `KET_QUA:`) và tệp LaTeX (`.tex` chuẩn tiếng Việt UTF-8, khớp 100% nội dung với `.docx`).\n\n"
        "HỢP ĐỒNG BÁO CÁO & KIỂM TRA HỒ SƠ:\n"
        f"{c1}\n\n{c2}"
        f"{_common_footer(output_dir)}"
    )


# ---------------------------------------------------------------------------
# MỤC 3: TẠO BIÊN BẢN HỌP TỔ THEO NĂM HỌC
# ---------------------------------------------------------------------------
def build_bien_ban_prompt(info: dict, input_path: str, output_dir: Path, notes: str = "") -> str:
    c1 = read_contract("08_bien_ban_hop_to.md")
    file_dot_truoc = (info.get("file_dot_truoc") or "").strip()
    raw_slug = f"{info.get('thang_dot', '')}_{info.get('lan_hop', '')}".strip("_") or "ky_nay"
    ky_slug = "".join(c if c.isalnum() else "_" for c in raw_slug).strip("_").lower()
    while "__" in ky_slug:
        ky_slug = ky_slug.replace("__", "_")
    bb_json_out = (output_dir / f"ket_qua_bien_ban_hop_to_{ky_slug or 'ky_nay'}.json").resolve()

    if file_dot_truoc:
        prev_bb_block = (
            f"- **FILE JSON BIÊN BẢN KỲ TRƯỚC (BẮT BUỘC ĐỌC ĐỂ ĐÁNH GIÁ GỐI ĐẦU 1-1):** `{Path(file_dot_truoc).resolve()}`\n"
            "  → Ở **Phần I (Đánh giá công tác kỳ trước)**, BẮT BUỘC đối chiếu đúng từng nhiệm vụ trong `ke_hoach_goi_dau_ky_sau`, "
            "`nhiem_vu_da_giao` và `ton_tai_can_khac_phuc` của file JSON kỳ trước để đánh giá cụ thể việc nào đã hoàn thành, việc nào còn chậm/tồn tại và ai thực hiện tốt.\n"
        )
    else:
        prev_bb_block = (
            f"- File JSON Biên bản kỳ trước: Chưa chọn (tự kiểm tra nếu có `ket_qua_bien_ban_hop_to_*.json` trong `{output_dir.resolve()}` hoặc coi là cuộc họp khởi đầu).\n"
        )

    return (
        "Bạn là Trợ lý Sư phạm Hoàng Thiên. Hãy soạn Biên bản họp Tổ chuyên môn "
        "chuẩn Nghị định 30/2020/NĐ-CP theo đúng 3 phần bắt buộc và nguyên tắc Kế hoạch gối đầu liên thông giữa các kỳ họp.\n\n"
        "THÔNG TIN CUỘC HỌP TỔ:\n"
        f"- Năm học: {info.get('nam_hoc', '2026 - 2027')}\n"
        f"- Tháng / Đợt họp: {info.get('thang_dot', '')}\n"
        f"- Lần họp: {info.get('lan_hop', '')}\n"
        f"- Thời gian & địa điểm: {info.get('thoi_gian', '')}\n"
        f"- Chủ trì: {info.get('chu_tri', '')}\n"
        f"- Thư ký: {info.get('thu_ky', '')}\n"
        f"- Thành phần tham dự: {info.get('thanh_phan', '')}\n"
        f"- Trọng tâm công tác tới / Định hướng: {info.get('dinh_huong', '')}\n"
        f"{prev_bb_block}"
        f"{format_profile_context()}\n"
        f"{_describe_inputs(input_path, notes)}\n\n"
        "LƯU Ý BẮT BUỘC:\n"
        f"1. XUẤT ĐỒNG THỜI ĐÚNG 2 TỆP CÙNG TÊN TRONG `{output_dir.resolve()}`: tệp Word (`.docx` — file chính ghi ở dòng `KET_QUA:`) và tệp LaTeX (`.tex` chuẩn tiếng Việt UTF-8).\n"
        f"2. **BẮT BUỘC XUẤT FILE JSON GỐI ĐẦU KỲ HỌP** (UTF-8 chuẩn) tại: `{bb_json_out}` — gồm các trường:\n"
        "   - `nam_hoc`, `thang_dot`, `lan_hop`, `thoi_gian_hop`, `chu_tri`, `thu_ky`\n"
        "   - `danh_gia_ky_truoc`: tóm tắt kết quả thực hiện các đầu việc kỳ trước (nếu có)\n"
        "   - `ton_tai_can_khac_phuc`: danh sách tồn tại cần theo dõi khắc phục ở kỳ sau\n"
        "   - `nhiem_vu_da_giao`: mảng các object `{\"giao_vien\", \"nhiem_vu\", \"han_hoan_thanh\", \"trang_thai\": \"dang_thuc_hien\"}`\n"
        "   - `ke_hoach_goi_dau_ky_sau`: danh sách đầu việc trọng tâm triển khai cho tháng/kỳ họp tới\n"
        "   - `ghi_chu_ho_so_chuyen_mon`: tổng hợp tình hình duyệt KHBD, dự giờ, chuyên đề, kiểm tra định kỳ (nếu có trong tài liệu đầu vào)\n"
        "   để kỳ họp tháng sau chỉ cần chọn đúng tệp JSON này ở Bước 2 là tự động đánh giá gối đầu khớp 100%.\n\n"
        "HỢP ĐỒNG BIÊN BẢN HỌP TỔ:\n"
        f"{c1}"
        f"{_common_footer(output_dir)}"
    )


# ---------------------------------------------------------------------------
# MỤC 4: TẠO BÁO CÁO (THEO HỢP ĐỒNG TRỢ LÝ THIÊN — XUẤT ĐÚNG 2 FILE .DOCX + .TEX)
# ---------------------------------------------------------------------------
def build_baocao_chung_prompt(info: dict, input_path: str, output_dir: Path, notes: str = "") -> str:
    c1 = read_contract("08_tao_bao_cao.md")
    c2 = read_contract("08_ke_hoach_thang_to.md")
    loai_vb = info.get("loai_bao_cao", "").strip() or "Tự xác định đúng loại văn bản (Kế hoạch / Báo cáo / Quy định / Tờ trình...) dựa trên tài liệu đầu vào và ghi chú yêu cầu"
    tieu_de = info.get("tieu_de", "").strip() or "Tự đặt tên văn bản & trích yếu chuẩn NĐ 30 dựa trên tài liệu đầu vào và ghi chú yêu cầu"
    thoi_gian = info.get("thoi_gian", "").strip() or "Tự xác định theo tài liệu đầu vào và ghi chú yêu cầu"

    pnum_pos = info.get("page_num_pos", "top_center")
    pnum_start_mode = info.get("page_num_start_mode", "from2_num2")
    pnum_fmt = info.get("page_num_fmt", "number")
    if pnum_pos == "none":
        pnum_rule = (
            "KHÔNG đánh số trang (ẩn hoàn toàn số trang ở cả Header và Footer trong `.docx`; "
            "trong `.tex` dùng `\\pagestyle{empty}`)."
        )
    else:
        pos_desc = {
            "top_center": "Header canh giữa phía trên (chuẩn Nghị định 30/2020, Times New Roman 13pt, màu đen)",
            "bottom_center": "Footer canh giữa phía dưới (Times New Roman 13pt, màu đen)",
            "bottom_right": "Footer canh phải phía dưới (Times New Roman 13pt, màu đen)",
        }.get(pnum_pos, "Header canh giữa phía trên")
        if pnum_start_mode == "from2_num1":
            start_desc = (
                "bắt đầu hiển thị từ **trang 2 trở đi và đánh lại từ số 1** (trang 1 là bìa nên ẩn số trang, trang 2 hiện số `1`, trang 3 hiện số `2`...: "
                "trong Word đặt `section.different_first_page_header_footer = True`, để trống Header/Footer trang 1 và đặt `<w:pgNumType w:start=\"0\"/>` trong `sectPr` hoặc ngắt section sang trang 2 với `w:start=\"1\"`; "
                "trong LaTeX dùng `\\thispagestyle{empty}` ở trang 1 và `\\setcounter{page}{1}` ở đầu trang 2)"
            )
        elif pnum_start_mode == "from1_num1":
            start_desc = (
                "hiển thị ngay từ **trang 1 trở đi với số 1, 2, 3...** "
                "(trong Word đặt `section.different_first_page_header_footer = False`)"
            )
        else:
            start_desc = (
                "bắt đầu hiển thị từ **trang 2 trở đi và hiện đúng số 2, 3, 4...** (chuẩn NĐ 30 — ẩn số 1 ở trang 1: "
                "trong Word đặt `section.different_first_page_header_footer = True` và để trống Header/Footer trang 1, giữ `w:start=\"1\"`; "
                "trong LaTeX thêm `\\thispagestyle{empty}` ở trang 1)"
            )
        fmt_desc = {
            "number": "chỉ số tự nhiên `1, 2, 3...` (XML field `PAGE` trong Word; `\\thepage` trong LaTeX)",
            "page_x": "dạng `Trang 1, Trang 2...` (chữ `Trang ` + XML field `PAGE`)",
            "page_x_of_n": "dạng `Trang 1/N` (XML field `PAGE` + `/` + `NUMPAGES`)",
        }.get(pnum_fmt, "chỉ số tự nhiên `1, 2, 3...`")
        pnum_rule = f"Vị trí: {pos_desc}; Phạm vi: {start_desc}; Định dạng: {fmt_desc}."

    template_path = info.get("ref_dir", "").strip()
    template_block = ""
    if template_path:
        template_block = (
            "\nCHẾ ĐỘ ĐIỀN TRỰC TIẾP VÀO FILE WORD MẪU (BẮT BUỘC GIỮ NGUYÊN KHUNG MẪU):\n"
            f"- Tệp mẫu gốc cần giữ nguyên khung: `{Path(template_path).resolve()}`\n"
            "- Hãy mở trực tiếp tệp `.docx` mẫu trên bằng `python-docx` (sao chép sang thư mục kết quả, tuyệt đối không ghi đè tệp mẫu gốc), "
            "**GIỮ NGUYÊN 100% khung bảng, đầu trang, lề, phông chữ và bố cục của file mẫu**, chỉ thay thế/điền nội dung & số liệu mới vào đúng các vị trí/ô tương ứng.\n"
        )
    return (
        "Bạn là Trợ lý Sư phạm Hoàng Thiên. Hãy soạn thảo Báo cáo / Kế hoạch / Văn bản hành chính "
        "chuẩn Nghị định 30/2020/NĐ-CP (mô hình chính quyền 2 cấp, tuyệt đối không dùng Phòng GD&ĐT hay UBND huyện).\n\n"
        "THÔNG TIN BAN HÀNH & CẤU TRÚC VĂN BẢN:\n"
        f"- Cấp ban hành: {info.get('cap_ban_hanh', 'Cấp Trường')}\n"
        f"- Cơ quan chủ quản (dòng 1 góc trái Quốc hiệu): {info.get('chu_quan', 'UBND XÃ XUÂN ĐÔNG')}\n"
        f"- Cơ quan ban hành (dòng 2 góc trái Quốc hiệu): {info.get('don_vi', 'TRƯỜNG THCS TRẦN PHÚ')}\n"
        f"- Chức danh & Người ký cuối văn bản: {info.get('nguoi_lap', 'HIỆU TRƯỞNG — Bùi Ngọc Nam')}\n"
        f"- Loại văn bản: {loai_vb}\n"
        f"- Tên / Trích yếu văn bản: {tieu_de}\n"
        f"- Thời gian / Năm học: {thoi_gian}\n"
        f"- ĐÁNH SỐ TRANG (BẮT BUỘC THỰC HIỆN ĐÚNG Ở CẢ `.docx` VÀ `.tex`): {pnum_rule}\n"
        f"{template_block}"
        f"{format_profile_context()}\n"
        f"{_describe_inputs(input_path, notes)}\n\n"
        "LƯU Ý BẮT BUỘC:\n"
        "- Mọi số liệu, phân công hoặc nhận xét chưa chốt phải IN CHỮ ĐỎ (#FF0000) trong Word và `\\textcolor{red}{...}` trong `.tex`.\n"
        f"- XUẤT ĐỒNG THỜI ĐÚNG 2 TỆP CÙNG TÊN TRONG `{output_dir.resolve()}`: tệp Word (`.docx` — file chính ghi ở dòng `KET_QUA:`) và tệp LaTeX (`.tex` chuẩn tiếng Việt UTF-8, khớp 100% nội dung với `.docx`).\n\n"
        "HỢP ĐỒNG TẠO BÁO CÁO TRỢ LÝ THIÊN:\n"
        f"{c1}\n\n{c2}"
        f"{_common_footer(output_dir)}"
    )


# ---------------------------------------------------------------------------
# MỤC 4 (CŨ): TẠO BÀI TẬP
# ---------------------------------------------------------------------------
def build_baitap_prompt(info: dict, input_path: str, output_dir: Path, notes: str = "") -> str:
    c1 = read_contract("02_tao_phieu_bai_tap.md")
    c2 = read_contract("02_tao_de_ma_tran.md")
    return (
        "Bạn là Trợ lý Sư phạm Hoàng Thiên. Hãy tạo bộ Bài tập / Phiếu bài tập / Đề luyện tập "
        "chuẩn sư phạm Toán – Tin THCS (100% công thức dùng native Word Equation OMML nếu xuất .docx).\n\n"
        "THÔNG TIN BÀI TẬP:\n"
        f"- Loại sản phẩm: {info.get('loai_san_pham', 'Phiếu bài tập Word (.docx)')}\n"
        f"- Môn & Khối lớp: {info.get('mon_lop', '')}\n"
        f"- Chủ đề / Bài học: {info.get('chu_de', '')}\n"
        f"- Số câu & cấu trúc (TN / Đúng-Sai / TL): {info.get('cau_truc', '')}\n"
        f"- Mức độ (NB - TH - VD - VDC): {info.get('muc_do', '')}\n"
        f"- Kèm đáp án & lời giải chi tiết: {info.get('kem_loi_giai', 'Có')}\n\n"
        f"{_describe_inputs(input_path, notes)}\n\n"
        "HỢP ĐỒNG TẠO BÀI TẬP:\n"
        f"{c1}\n\n{c2}"
        f"{_common_footer(output_dir)}"
    )


# ---------------------------------------------------------------------------
# MỤC 5A: CHUYỂN WORD / PDF / ẢNH -> FILE .TEX (GÓI ex_test)
# ---------------------------------------------------------------------------
def build_convert_to_extest_prompt(
    input_path: str,
    output_dir: Path,
    teacher: str,
    unit: str,
    grade: str,
    exam_title: str = "",
    notes: str = "",
) -> str:
    out_tex = output_dir / "de_thi_extest.tex"
    return (
        "Bạn là chuyên gia Toán THCS & LaTeX gói ex_test.\n"
        "NHIỆM VỤ: Đọc toàn bộ tệp đầu vào (Word .docx có cả Word Equation/MathType, hoặc PDF, hoặc Ảnh chụp đề thi) "
        "và chuyển đổi CHÍNH XÁC 100% nội dung sang mã LaTeX chuẩn gói `ex_test`.\n\n"
        "THÔNG TIN ĐỀ THI:\n"
        f"- Đơn vị: {unit}\n"
        f"- Giáo viên: {teacher}\n"
        f"- Khối: {grade}\n"
        f"- Tiêu đề đề thi (nếu có): {exam_title or 'Tự trích xuất từ tệp gốc'}\n\n"
        f"{_describe_inputs(input_path, notes)}\n\n"
        "YÊU CẦU BẮT BUỘC VỀ MÃ LATEX (ex_test):\n"
        "1. Khai báo chuẩn: `\\documentclass[12pt,a4paper]{article}`, `\\usepackage[utf8]{inputenc}`, "
        "`\\usepackage[vietnamese]{babel}`, `\\usepackage{amsmath,amssymb,graphicx}`, `\\usepackage[dethi]{ex_test}`.\n"
        "2. Giữ nguyên 100% số liệu, công thức, thứ tự câu hỏi, KHÔNG bỏ sót phần Trắc nghiệm hay Tự luận.\n"
        "3. Tiêu đề phần bắt buộc dùng `\\section*{I. PHẦN TRẮC NGHIỆM (... điểm)}` và `\\section*{II. PHẦN TỰ LUẬN (... điểm)}`.\n"
        "4. Câu trắc nghiệm 4 lựa chọn dùng:\n"
        "   `\\begin{ex} ... \\choice {A} {B} {C} {D} \\end{ex}` (đánh dấu `\\True` trước phương án đúng dựa theo gạch chân/in đỏ hoặc bảng đáp án cuối đề gốc).\n"
        "5. Câu Đúng/Sai dùng `\\choiceTF{...}{...}{...}{...}`; Trả lời ngắn dùng `\\shortans{...}`.\n"
        "6. Câu tự luận (Bài 1, Bài 2...) dùng `\\begin{bt} ... \\end{bt}`.\n"
        "7. Công thức Toán THCS chuẩn đẹp: `\\dfrac{...}{...}`, `\\sqrt{...}`, `\\widehat{ABC}`, `\\wideparen{AB}`, `\\triangle`, `\\heva{...}`.\n"
        "8. Nếu tệp gốc có hình vẽ/ảnh minh họa, trích xuất sang thư mục `images/` nằm cạnh file `.tex` và chèn trực tiếp bằng `\\includegraphics[width=0.45\\linewidth]{images/...}` (không bọc dư `\\begin{center}` thừa chữ).\n"
        "9. Nếu tệp gốc có sẵn phần Hướng dẫn chấm / Đáp án chi tiết, trích xuất đẩy vào cuối file giữa 2 thẻ `% === BAT_DAU_HUONG_DAN_GIAI_CUOI_FILE ===` và `% === KET_THUC_HUONG_DAN_GIAI_CUOI_FILE ===`.\n"
        f"10. Ghi toàn bộ mã LaTeX ra tệp: `{out_tex.resolve()}` (UTF-8).\n"
        f"{_common_footer(output_dir)}"
    )


# ---------------------------------------------------------------------------
# MỤC 5A-2: CHUYỂN VĂN BẢN HÀNH CHÍNH / KẾ HOẠCH / BÁO CÁO -> .TEX (GIỮ NGUYÊN BỐ CỤC & BẢNG, KHÔNG DÙNG ex_test)
# ---------------------------------------------------------------------------
def build_convert_to_doc_tex_prompt(
    input_path: str,
    output_dir: Path,
    notes: str = "",
) -> str:
    out_tex = output_dir / "van_ban_chuan_hoa.tex"
    return (
        "Bạn là chuyên gia LaTeX văn bản hành chính Việt Nam (Nghị định 30/2020/NĐ-CP).\n"
        "NHIỆM VỤ: Đọc toàn bộ tệp văn bản đầu vào (Kế hoạch / Báo cáo / Biên bản / Công văn trong Word hoặc PDF) "
        "và chuyển đổi CHÍNH XÁC 100% nội dung, bố cục, mục lục, gạch đầu dòng và TẤT CẢ CÁC BẢNG sang mã LaTeX (`article`) sạch đẹp để dàn trang.\n\n"
        f"{_describe_inputs(input_path, notes)}\n\n"
        "YÊU CẦU BẮT BUỘC:\n"
        "1. **TUYỆT ĐỐI KHÔNG dùng gói `ex_test`, TUYỆT ĐỐI KHÔNG tự ý bịa thêm câu hỏi trắc nghiệm/tự luận hay phụ lục không có trong file gốc!**\n"
        "2. Giữ nguyên 100% toàn văn: Quốc hiệu – Tiêu ngữ, Cơ quan ban hành, Số hiệu, Địa danh ngày tháng, Tên văn bản, các Căn cứ, tất cả các mục I, II, III, IV, V..., toàn bộ bảng biểu và khối Nơi nhận / Chữ ký.\n"
        "3. Khai báo chuẩn: `\\documentclass[13pt,a4paper]{article}`, `\\usepackage[utf8]{inputenc}`, `\\usepackage[vietnamese]{babel}`, `\\usepackage{amsmath,amssymb,array,longtable,xcolor,graphicx}`.\n"
        "4. Bảng biểu dài dùng `\\begin{tabular}` hoặc `\\begin{longtable}` rõ từng cột, đầy đủ `\\hline`, không bỏ sót ô nào.\n"
        "5. Các mục tiêu đề lớn dùng `\\section*{...}`, mục nhỏ dùng `\\subsection*{...}` hoặc `\\textbf{...}`.\n"
        f"6. Ghi toàn bộ mã LaTeX UTF-8 ra tệp: `{out_tex.resolve()}`.\n"
        f"{_common_footer(output_dir, include_hard_gate=False)}"
    )


# ---------------------------------------------------------------------------
# MỤC 5B: TOOLTIP BÀI GIẢI TỪNG CÂU (ĐẨY XUỐNG CUỐI FILE .TEX)
# ---------------------------------------------------------------------------
def build_solve_question_prompt(
    question_index: int,
    question_latex: str,
    grade: str,
    output_dir: Path,
) -> str:
    sol_file = output_dir / f"_sol_cau_{question_index}.tex"
    return (
        f"Bạn là giáo viên Toán THCS ({grade}). Hãy giải chi tiết, chính xác tuyệt đối Câu {question_index} dưới đây bằng mã LaTeX sạch.\n\n"
        "NỘI DUNG CÂU HỎI:\n"
        "```latex\n"
        f"{question_latex.strip()}\n"
        "```\n\n"
        "YÊU CẦU:\n"
        "- Trình bày lời giải rõ ràng, sư phạm, đúng chuẩn chương trình Toán THCS (không dùng dấu tương đương `\\Leftrightarrow` nếu không cần thiết, không viết tắt khó hiểu).\n"
        "- Nếu là câu trắc nghiệm, chốt rõ: `Chọn đáp án ...` ở cuối lời giải.\n"
        "- Chỉ xuất phần NỘI DUNG lời giải bằng LaTeX (KHÔNG có `\\documentclass`, KHÔNG có `\\begin{document}`, KHÔNG bọc `\\loigiai{}`).\n"
        f"- Ghi nội dung lời giải vào tệp UTF-8: `{sol_file.resolve()}`.\n"
        f"- Dòng cuối cùng ghi đúng: `KET_QUA: {sol_file.resolve()}`\n"
    )


# ---------------------------------------------------------------------------
# MỤC 5C: TOOLTIP VẼ HÌNH CHO CÂU HÌNH HỌC
# ---------------------------------------------------------------------------
def build_draw_geometry_prompt(
    question_index: int,
    question_latex: str,
    grade: str,
    output_dir: Path,
) -> str:
    img_dir = output_dir / "images"
    img_path = img_dir / f"hinh_cau_{question_index}.png"
    return (
        f"Vẽ hình Hình học Toán THCS ({grade}) cho Câu {question_index} NHANH TRONG 1 BƯỚC.\n\n"
        "ĐỀ BÀI:\n"
        f"{question_latex.strip()}\n\n"
        "QUY TẮC THỰC HIỆN NHANH (TỐI ĐA 1–2 LỆNH TOOL):\n"
        "1. KHÔNG đọc thêm tệp tài liệu hay tìm kiếm trong thư mục dự án.\n"
        "2. Chạy NGAY 1 script Python dùng `matplotlib` (`agg` backend) xuất ảnh PNG 300 DPI nền trắng (`bbox_inches='tight'`, `pad_inches=0.15`), "
        "tỉ lệ thực (`ax.set_aspect('equal')`, `ax.axis('off')`), nét rõ (`linewidth=1.8`, màu `#0f172a` / `#1d4ed8`), "
        "đầy đủ ký hiệu góc vuông / bán kính / nhãn đỉnh font đậm không đè lên nét.\n"
        f"3. Tạo thư mục `{img_dir.resolve()}` nếu chưa có và lưu đúng tại: `{img_path.resolve()}`.\n"
        f"4. Xong là dừng ngay, dòng cuối ghi đúng: `KET_QUA: {img_path.resolve()}`\n"
    )


# ---------------------------------------------------------------------------
# MỤC 5D: TẠO / TẠO LẠI PPTX THEO YÊU CẦU BỔ SUNG QUA ACLI
# ---------------------------------------------------------------------------
def build_ai_pptx_prompt(
    tex_path: Path,
    output_pptx: Path,
    teacher: str,
    unit: str,
    grade: str,
    mode_label: str,
    theme_name: str,
    extra_request: str = "",
) -> str:
    ppt_rule = read_contract("10_BAI_GIANG_HTML/QUY_CHUAN_SOAN_BAI_GIANG_PPT.md")
    return (
        "Bạn là chuyên gia thiết kế bài giảng PowerPoint (.pptx) Toán THCS bằng Python (`python-pptx`).\n"
        f"Hãy đọc tệp LaTeX `{tex_path.resolve()}` (và thư mục `images/` cạnh nó nếu có) rồi viết & chạy script Python tạo tệp PowerPoint tại:\n"
        f"`{output_pptx.resolve()}`\n\n"
        "THÔNG TIN BẮT BUỘC:\n"
        f"- Giáo viên: {teacher}\n"
        f"- Đơn vị: {unit}\n"
        f"- Khối: {grade}\n"
        f"- Hướng xuất PPT: {mode_label}\n"
        f"- Phong cách giao diện (Theme): {theme_name}\n"
        f"- YÊU CẦU BỔ SUNG / CHỈNH SỬA CỦA GIÁO VIÊN: {extra_request.strip() or 'Không có thêm, làm chuẩn đẹp theo hợp đồng.'}\n\n"
        "TIÊU CHUẨN KỸ THUẬT BẮT BUỘC:\n"
        "1. Slide 16:9, cỡ chữ nội dung chính **30pt** (tiêu đề 34–40pt), căn chỉnh khung chữ chuẩn xác, **tuyệt đối không để các text chồng đè lên nhau** (tự tách slide nếu nội dung dài).\n"
        "2. Gắn **hiệu ứng xuất hiện từng bước (OOXML `<p:timing>`)** cho từng ý nội dung/bước giải VÀ **hiệu ứng xuất hiện cho hình vẽ**.\n"
        "3. Nếu có hình vẽ trong `images/`, chèn vào vùng phải sạch sẽ, không che chữ.\n"
        "4. Chạy script Python và xác minh file `.pptx` mở hợp lệ.\n\n"
        "HỢP ĐỒNG SOẠN PPT:\n"
        f"{ppt_rule}\n"
        f"{_common_footer(output_pptx.parent)}"
    )


# ---------------------------------------------------------------------------
# MỤC 5E: TẠO ĐỀ THI TỪ MA TRẬN & BẢNG ĐẶC TẢ -> .TEX (ex_test)
# ---------------------------------------------------------------------------
def build_de_tu_ma_tran_prompt(
    input_path: str,
    output_dir: Path,
    teacher: str,
    unit: str,
    grade: str,
    extra_notes: str = "",
) -> str:
    c_mt = read_contract("02_tao_de_ma_tran.md")
    out_tex = output_dir / "de_thi_tu_ma_tran.tex"
    return (
        "Bạn là chuyên gia ra đề Toán THCS & LaTeX gói `ex_test`.\n"
        "NHIỆM VỤ: Đọc kỹ Ma trận đề kiểm tra & Bảng đặc tả từ tệp đầu vào, sau đó biên soạn **Đề kiểm tra hoàn chỉnh** "
        "khớp 100% số câu, mức độ nhận thức (NB – TH – VD – VDC), thang điểm và xuất ra tệp LaTeX chuẩn `ex_test`.\n\n"
        "THÔNG TIN ĐỀ THI:\n"
        f"- Đơn vị: {unit}\n"
        f"- Giáo viên: {teacher}\n"
        f"- Khối: {grade}\n\n"
        f"{_describe_inputs(input_path, extra_notes)}\n\n"
        "YÊU CẦU ĐẦU RA LATEX (`ex_test`):\n"
        "1. Đủ `\\section*{I. PHẦN TRẮC NGHIỆM (... điểm)}` (`\\begin{ex}...\\choice` có `\\True` đúng đáp án) và `\\section*{II. PHẦN TỰ LUẬN (... điểm)}` (`\\begin{bt}...\\end{bt}`).\n"
        "2. Dùng Python tự tính kiểm chứng 100% mọi phép tính, phương trình, nghiệm trước khi xuất.\n"
        "3. Đẩy phần Hướng dẫn giải chi tiết vào cuối file giữa 2 thẻ `% === BAT_DAU_HUONG_DAN_GIAI_CUOI_FILE ===` và `% === KET_THUC_HUONG_DAN_GIAI_CUOI_FILE ===` "
        "(mỗi câu bọc bởi `% --- LOI_GIAI_CAU_N ---` ... `% --- HET_LOI_GIAI_CAU_N ---`).\n"
        "4. Xuống dòng rõ ràng từng ý `a)`, `b)`, `c)`.\n"
        f"5. Ghi tệp UTF-8 tại: `{out_tex.resolve()}`.\n\n"
        "HỢP ĐỒNG TẠO ĐỀ TỪ MA TRẬN:\n"
        f"{c_mt[:5000]}"
        f"{_common_footer(output_dir, include_hard_gate=False)}"
    )


# ---------------------------------------------------------------------------
# MỤC 5F: TẠO ĐỀ TƯƠNG TỰ (ĐỔI NGỮ CẢNH & SỐ LIỆU, GIỮ NGUYÊN CÁCH GIẢI & TÍNH CHIA HẾT)
# ---------------------------------------------------------------------------
def build_de_tuong_tu_prompt(
    source_tex_path: Path,
    output_dir: Path,
    grade: str,
    extra_notes: str = "",
) -> str:
    out_tex = output_dir / f"{source_tex_path.stem}_tuong_tu.tex"
    return (
        f"Bạn là chuyên gia ra đề Toán THCS ({grade}) & LaTeX gói `ex_test`.\n"
        f"NHIỆM VỤ: Đọc đề gốc tại `{source_tex_path.resolve()}` và tạo ra **1 ĐỀ THI TƯƠNG TỰ (SONG SINH)** "
        "bằng cách **đổi mới ngữ cảnh bài toán thực tế và đổi số liệu**, nhưng **GIỮ NGUYÊN 100% dạng toán, cấu trúc, mức độ và phương pháp giải**.\n\n"
        "RÀNG BUỘC TOÁN HỌC BẮT BUỘC (KIỂM CHỨNG BẰNG PYTHON TRƯỚC KHI XUẤT):\n"
        "1. **Bảo toàn tính chất số học đẹp:**\n"
        "   - Nếu đề gốc có phép chia hết / ước chung / bội chung → đề tương tự BẮT BUỘC cũng chia hết.\n"
        "   - Nếu đề gốc có căn bậc hai/ba rút gọn đẹp (VD: $\\sqrt{48}$, $\\sqrt[3]{-64}$), biệt thức $\\Delta$ chính phương, nghiệm nguyên hoặc phân số tối giản đẹp → đề tương tự BẮT BUỘC cho căn đẹp / nghiệm đẹp tương đương.\n"
        "   - Nếu đề gốc là bài toán thực tế (giảm giá, chuyển động, năng suất...) → đổi sang ngữ cảnh đời sống mới tự nhiên, số liệu hợp lý thực tế.\n"
        "   - Nếu đề gốc có câu hình học với góc đặc biệt ($30^\\circ, 45^\\circ, 60^\\circ$) hoặc tỉ số đẹp → giữ đúng tính đặc biệt đó, chỉ đổi tên điểm/số đo cạnh tương ứng.\n"
        "2. **Cập nhật chính xác `\\True`** vào phương án đúng mới của mọi câu trắc nghiệm (và bảo đảm 4 phương án A, B, C, D khác nhau, nhiễu hợp lý).\n"
        "3. Nếu đề gốc có mục lời giải cuối file thì cập nhật lời giải khớp 100% số liệu mới.\n"
        "4. Xuống dòng rõ từng ý `a)`, `b)`, `c)`.\n"
        f"5. Yêu cầu bổ sung của giáo viên: {extra_notes.strip() or 'Không có.'}\n"
        f"6. Ghi đề tương tự UTF-8 tại: `{out_tex.resolve()}`.\n"
        f"{_common_footer(output_dir, include_hard_gate=False)}"
    )


# ---------------------------------------------------------------------------
# MỤC 5G: TẠO PHIẾU BÀI TẬP THEO HỢP ĐỒNG (TỪ WORD / PDF / ẢNH) -> .TEX (ex_test)
# ---------------------------------------------------------------------------
def build_phieu_bai_tap_extest_prompt(
    input_path: str,
    output_dir: Path,
    teacher: str,
    unit: str,
    grade: str,
    extra_notes: str = "",
) -> str:
    c_phieu = read_contract("02_tao_phieu_bai_tap.md")
    out_tex = output_dir / "phieu_bai_tap_extest.tex"
    return (
        "Bạn là Trợ lý Sư phạm Hoàng Thiên. Hãy tạo **Phiếu bài tập** chuẩn theo hợp đồng tạo phiếu của trợ lý "
        "(từ nguồn Word / PDF / Ảnh đầu vào) và xuất ra tệp LaTeX gói `ex_test` để giáo viên xem trước A4, xuất PDF hoặc PPTX.\n\n"
        "THÔNG TIN PHIẾU BÀI TẬP:\n"
        f"- Đơn vị: {unit}\n"
        f"- Giáo viên: {teacher}\n"
        f"- Khối: {grade}\n\n"
        f"{_describe_inputs(input_path, extra_notes)}\n\n"
        "YÊU CẦU ĐẦU RA LATEX (`ex_test`):\n"
        "1. Chia rõ các phần (VD: `\\section*{PHẦN I. BÀI TẬP TẠI LỚP}`, `\\section*{PHẦN II. BÀI TẬP TƯƠNG TỰ / VỀ NHÀ}`).\n"
        "2. Câu trắc nghiệm dùng `\\begin{ex}...\\choice` (có `\\True`), câu tự luận dùng `\\begin{bt}...\\end{bt}`.\n"
        "3. Xuống dòng rõ từng ý `a)`, `b)`, `c)`; kiểm chứng 100% kết quả bằng Python.\n"
        "4. Đẩy phần đáp án & lời giải vào cuối file giữa 2 thẻ `% === BAT_DAU_HUONG_DAN_GIAI_CUOI_FILE ===` và `% === KET_THUC_HUONG_DAN_GIAI_CUOI_FILE ===`.\n"
        f"5. Ghi tệp UTF-8 tại: `{out_tex.resolve()}`.\n\n"
        "HỢP ĐỒNG TẠO PHIẾU BÀI TẬP:\n"
        f"{c_phieu[:5000]}"
        f"{_common_footer(output_dir, include_hard_gate=False)}"
    )


# ---------------------------------------------------------------------------
# MỤC 5H: TẠO ĐÁP ÁN & HƯỚNG DẪN GIẢI CHO TOÀN BỘ ĐỀ THI .TEX HIỆN TẠI
# ---------------------------------------------------------------------------
def build_tao_dap_an_toan_de_prompt(
    source_tex_path: Path,
    grade: str,
    mc_mode: str = "table",
) -> str:
    if mc_mode == "table":
        mc_instruction = (
            "   - **PHẦN TRẮC NGHIỆM (CHẾ ĐỘ BẢNG ĐÁP ÁN):** Ở đầu mục Hướng dẫn giải, tạo BẢNG ĐÁP ÁN TRẮC NGHIỆM gọn đẹp dạng `\\begin{tabular}` (hàng 1: `Câu | 1 | 2 | ...`, hàng 2: `Đáp án | C | A | ...`), bọc giữa 2 thẻ:\n"
            "     `% --- LOI_GIAI_CAU_0 ---`\n"
            "     `\\noindent\\textbf{I. BẢNG ĐÁP ÁN TRẮC NGHIỆM}\\\\ \\begin{tabular}{|c|...|}\\hline Câu & 1 & 2 ... \\\\\\hline Đáp án & C & A ... \\\\\\hline\\end{tabular}`\n"
            "     `% --- HET_LOI_GIAI_CAU_0 ---`\n"
            "   - **PHẦN TỰ LUẬN:** Giải chi tiết từng Bài tự luận (mỗi bài bọc bằng `% --- LOI_GIAI_CAU_k ---` ... `% --- HET_LOI_GIAI_CAU_k ---`, xuống dòng rõ từng ý `a)`, `b)`, `c)`).\n"
        )
    else:
        mc_instruction = (
            "   - **GIẢI CHI TIẾT TỪNG CÂU (CẢ TRẮC NGHIỆM & TỰ LUẬN):** Với từng câu thứ $k$ ($k = 1, 2, \\dots$ tính liên tục cả TN lẫn TL), bọc bằng:\n"
            "     `% --- LOI_GIAI_CAU_k ---`\n"
            "     `\\noindent\\textbf{Câu k.} <lời giải chi tiết, chốt đáp án A/B/C/D nếu là TN, xuống dòng rõ các ý a), b), c)>`\n"
            "     `% --- HET_LOI_GIAI_CAU_k ---`\n"
        )
    return (
        f"Bạn là giáo viên Toán THCS ({grade}). Hãy xây dựng **ĐÁP ÁN & HƯỚNG DẪN GIẢI CHI TIẾT** cho toàn bộ đề thi tại `{source_tex_path.resolve()}`.\n\n"
        "YÊU CẦU BẮT BUỘC:\n"
        "1. Đọc toàn bộ các câu `\\begin{ex}` (trắc nghiệm) và `\\begin{bt}` (tự luận) trong tệp.\n"
        "2. Dùng Python tự giải & kiểm chứng chính xác 100% từng câu (không nhẩm sai).\n"
        "3. Với mọi câu trắc nghiệm `\\begin{ex}...\\choice` chưa có `\\True`, chèn đúng `\\True ` vào trước đáp án đúng (giữ nguyên toàn bộ đề bài gốc).\n"
        "4. KHÔNG viết chuỗi biến đổi quá dài trên 1 dòng duy nhất (tách mỗi bước biến đổi xuống dòng riêng để luôn nằm gọn trong khổ giấy A4; KHÔNG dùng `\\\\[4pt]` dính dòng).\n"
        "5. Thêm (hoặc cập nhật) mục Hướng dẫn giải chi tiết ở CUỐI FILE (ngay trước `\\end{document}`), bọc đúng định dạng:\n"
        "   `% === BAT_DAU_HUONG_DAN_GIAI_CUOI_FILE ===`\n"
        "   `\\newpage`\n"
        "   `\\section*{HƯỚNG DẪN GIẢI CHI TIẾT}`\n"
        f"{mc_instruction}"
        "   `% === KET_THUC_HUONG_DAN_GIAI_CUOI_FILE ===`\n"
        f"5. Ghi đè sạch sẽ vào đúng tệp `{source_tex_path.resolve()}` (UTF-8).\n"
        f"- Dòng cuối cùng ghi đúng: `KET_QUA: {source_tex_path.resolve()}`\n"
    )


# ---------------------------------------------------------------------------
# MỤC 5I: CHUẨN HÓA FILE .TEX HIỆN TẠI THEO THỂ THỨC NGHỊ ĐỊNH 30/2020/NĐ-CP (VĂN BẢN & ĐỀ THI)
# ---------------------------------------------------------------------------
def build_chuan_hoa_nd30_tex_prompt(source_tex_path: Path) -> str:
    c_nd30 = read_contract("12_chuan_hoa.md")
    return (
        "Bạn là chuyên gia thể thức văn bản hành chính Việt Nam (Nghị định 30/2020/NĐ-CP), cấu trúc Đề thi Toán THCS (`ex_test`) và LaTeX.\n"
        f"NHIỆM VỤ: Đọc toàn bộ tệp `{source_tex_path.resolve()}`, tự nhận diện đây là **Văn bản hành chính** hay **Đề thi (`ex_test`)**, "
        "sau đó chuẩn hóa 100% theo Nghị định 30/2020/NĐ-CP sao cho khi mở trên khung Preview A4 của App và xuất PDF sẽ **ĐẸP TUYỆT ĐỐI NGAY LẬP TỨC, KHÔNG CẦN SỬA TAY**.\n\n"
        "CÚ PHÁP LATEX SẠCH BẮT BUỘC (ĐỂ PREVIEW & PDF DỰNG CHUẨN 100%):\n"
        "- **TUYỆT ĐỐI KHÔNG DÙNG** các lệnh gây vỡ hiển thị: `\\mbox`, `\\parbox`, `\\begin{minipage}`, `\\end{minipage}`, `\\fontsize`, `\\arraybackslash`, `\\rowcolor`, `\\cellcolor`, `\\par`, `\\multicolumn`, `\\renewcommand{\\arraystretch}`.\n"
        "- **QUY TẮC XUỐNG DÒNG TRONG BẢNG (CỰC KỲ QUAN TRỌNG)**: Bên trong 1 ô của bảng, muốn xuống dòng BẮT BUỘC dùng `\\newline ` — TUYỆT ĐỐI KHÔNG dùng `\\\\` bên trong ô bảng (vì `\\\\` chỉ dành để kết thúc 1 HÀNG đầy đủ của bảng!).\n"
        "- **BẮT BUỘC thoát dấu phần trăm**: mọi `100%`, `35%` phải viết là `100\\%`, `35\\%` (tuyệt đối không để `%` trần làm cắt mất câu).\n"
        "- **Dấu nháy kép cong**: dùng `“` `”` thay cho `\"`.\n"
        "- **Không cắt xén nội dung**: giữ đủ 100% câu chữ, số liệu, bảng biểu của bản gốc; rà soát chính tả và chính quyền 2 cấp (không dùng cấp huyện cũ).\n\n"
        "TRƯỜNG HỢP 1 — NẾU LÀ VĂN BẢN HÀNH CHÍNH / KẾ HOẠCH / BÁO CÁO / BIÊN BẢN:\n"
        "1. Lề giấy: `\\usepackage[a4paper,top=20mm,bottom=20mm,left=30mm,right=15mm]{geometry}` (vùng chữ rộng đúng `165mm`).\n"
        "2. Khối Quốc hiệu – Tiêu ngữ dùng ĐÚNG mẫu 2 cột không viền sau:\n"
        "   `\\begin{tabular}{@{}C{70mm}@{}C{95mm}@{}}`\n"
        "   `TÊN CƠ QUAN CHỦ QUẢN & \\textbf{CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM} \\\\`\n"
        "   `\\textbf{TÊN CƠ QUAN BAN HÀNH} & \\textbf{Độc lập - Tự do - Hạnh phúc} \\\\[-4pt]`\n"
        "   `\\rule{18mm}{0.75pt} & \\rule{49mm}{0.75pt} \\\\[2pt]`\n"
        "   `Số: ... & \\textit{Địa danh, ngày ... tháng ... năm ...}`\n"
        "   `\\end{tabular}`\n"
        "3. Tên loại & Trích yếu bọc trong `\\begin{center} ... \\\\[2pt] \\rule{55mm}{0.75pt} \\end{center}`.\n"
        "4. **Mỗi đoạn văn, mỗi mục (`I.`, `1.`, `a)`), mỗi gạch đầu dòng (`- ...`) viết trên 1 dòng riêng, cách nhau bằng 1 dòng trống** để không bao giờ bị dính chùm.\n"
        "5. **Phủ độ rộng cột bảng linh hoạt theo từng bảng thực tế (ÁP DỤNG CHO MỌI LOẠI VĂN BẢN, MỌI SỐ CỘT — 2, 3, 4, 5, 6+ CỘT)**:\n"
        "   - Đọc toàn bộ nội dung của TỪNG bảng trong tài liệu hiện tại để tự quyết định độ rộng (`C{...mm}` hoặc `L{...mm}`) và căn lề tối ưu cho mỗi cột theo mật độ chữ thực tế (cột mã số/STT/số liệu ngắn thì gọn vừa đủ, cột mô tả/nội dung dài thì mở rộng tương xứng), sao cho tổng độ rộng các cột phủ đều đúng `165mm` (khổ in A4 NĐ 30) — tuyệt đối không áp cứng mẫu 1 file cố định hay chia đều máy móc.\n"
        "   - Dùng `\\begin{longtable}`, hàng đầu tiên là tiêu đề in đậm `\\textbf{...}`; xuống dòng BÊN TRONG ô dùng `\\newline `, kết thúc trọn vẹn 1 hàng bảng mới dùng `\\\\ \\hline`.\n"
        "6. Khối Nơi nhận & Chữ ký cuối văn bản dùng ĐÚNG mẫu 2 cột không viền 1 HÀNG DUY NHẤT sau (chừa đúng `24mm` khoảng ký tên):\n"
        "   `\\begin{tabular}{@{}L{90mm}@{}C{75mm}@{}}`\n"
        "   `\\textbf{\\textit{Nơi nhận:}} \\newline - ...; \\newline - Lưu: VT. & \\textbf{HIỆU TRƯỞNG} \\vspace*{24mm} \\textbf{Họ và tên}`\n"
        "   `\\end{tabular}`\n\n"
        "TRƯỜNG HỢP 2 — NẾU LÀ ĐỀ THI / ĐỀ CƯƠNG TOÁN (`ex_test`):\n"
        "1. Lề giấy gọn đẹp: `\\usepackage[a4paper,top=15mm,bottom=15mm,left=16mm,right=15mm]{geometry}`.\n"
        "2. Giữ đúng cấu trúc `\\section*{I. PHẦN TRẮC NGHIỆM ...}`, `\\begin{ex}...\\choice` (có `\\True`), `\\section*{II. PHẦN TỰ LUẬN ...}`, `\\begin{bt}...\\end{bt}` và khối Hướng dẫn giải cuối file (nếu có).\n"
        "3. Tách dòng sạch các ý `a)`, `b)`, `c)`, `Bước 1..`, `(i), (ii)`; hệ phương trình dùng `\\heva{...}`; không viết biểu thức quá dài tràn lề phải A4.\n\n"
        "TỐI ƯU THẨM MỸ DÀN TRANG & HÌNH ẢNH (ÁP DỤNG CHO CẢ 2 TRƯỜNG HỢP):\n"
        "- **Hình ảnh (`\\includegraphics`)**: Kiểm tra kích thước hợp lý theo loại hình — hình vẽ hình học/minh họa đặt `width=0.38\\linewidth` đến `0.48\\linewidth` (nếu câu ngắn có thể thêm `% wt-img: layout=float-right` ngay dòng trên ảnh để chữ ôm gọn bên trái tiết kiệm trang), ảnh sơ đồ/bảng lớn đặt `width=0.78\\linewidth` đến `0.90\\linewidth`; giữ nguyên đúng đường dẫn ảnh gốc.\n"
        "- **Dàn trang hợp lý**: Chỉ chèn `\\newpage` khi thực sự cần tách phần lớn (như sang Đáp án cuối file hoặc Phụ lục), không chèn ngắt trang thừa gây trang trắng; rà soát để bảng biểu, đề mục và khối chữ ký cân đối đẹp mắt nhất khi xuất PDF.\n\n"
        "TỰ KIỂM TRA BẰNG PYTHON TRƯỚC KHI KẾT THÚC (BẮT BUỘC):\n"
        f"- Ghi đè sạch sẽ vào `{source_tex_path.resolve()}` (UTF-8).\n"
        "- Chạy nhanh 1 lệnh Python kiểm tra file vừa ghi: (a) KHÔNG chứa `\\mbox`, `\\parbox`, `\\minipage`, `\\arraybackslash`, `\\newline`, `\\par`, `\\fontsize`; "
        "(b) KHÔNG chứa `%` trần sau chữ số (`\\d%`); (c) bảo toàn đủ số từ so với file gốc (>= 95%). Nếu còn lỗi thì sửa ngay trước khi báo xong.\n\n"
        "QUY CHUẨN CHUẨN HÓA VĂN BẢN:\n"
        f"{c_nd30[:3000]}\n"
        f"- Dòng cuối cùng ghi đúng: `KET_QUA: {source_tex_path.resolve()}`\n"
    )


# ---------------------------------------------------------------------------
# MỤC 8: DUYỆT KHBD THEO HỢP ĐỒNG BẰNG AI (CV 5512 + PHỤ LỤC 3/4 THCS TRẦN PHÚ)
# ---------------------------------------------------------------------------
def build_duyet_khbd_prompt(info: dict, input_path: str, output_dir: Path, notes: str = "") -> str:
    c1 = read_contract("03_duyet_giao_an.md")
    ref_dir = (
        info.get("ref_dir", "").strip()
        or info.get("phu_luc_3_dir", "").strip()
        or str((TROLYTHIEN_DIR / "3_DUYET_GIAO_AN" / "Dau_vao").resolve())
    )
    engine_py = (TROLYTHIEN_DIR / "engine" / "duyet_giao_an_engine.py").resolve()
    gv_scope = info.get("giao_vien", "").strip() or "Tự động duyệt toàn bộ các tệp / thư mục con giáo viên có trong nguồn đầu vào"

    chi_dinh_tuan = bool(info.get("chi_dinh_tuan", False))
    tu_tuan = info.get("tu_tuan", 0)
    den_tuan = info.get("den_tuan", 0)
    if chi_dinh_tuan and tu_tuan and den_tuan:
        week_rule = (
            f"Từ Tuần {tu_tuan} đến Tuần {den_tuan} (CHỐT CỨNG theo Tổ trưởng chỉ định — "
            "BẮT BUỘC đối chiếu đúng 100% khoảng tuần này trên PPCT/Phụ lục 3, không tự suy đoán tuần khác)."
        )
    else:
        week_rule = (
            "Tự xác định theo Khung kế hoạch thời gian năm học / Lịch công tác có trong thư mục Bước 2; "
            "nếu không có file khung thời gian thì đối chiếu theo đúng các tuần xuất hiện trong hồ sơ nộp và ghi chú đề nghị Tổ trưởng xác nhận lại mốc tuần."
        )

    lich_ngoai_le = info.get("lich_ngoai_le", "").strip() or "Không có khai báo thêm."
    file_dot_truoc = info.get("file_dot_truoc", "").strip()
    dot_khoi_dau = bool(info.get("dot_khoi_dau", False))
    thang_slug = "".join(c if c.isalnum() else "_" for c in (info.get("thang_dot") or "thang_nay")).strip("_").lower()
    while "__" in thang_slug:
        thang_slug = thang_slug.replace("__", "_")
    duyet_json_out = (output_dir / f"ket_qua_duyet_khbd_{thang_slug or 'dot_nay'}.json").resolve()
    prev_ref_line = (
        f"BẮT BUỘC ĐỌC FILE JSON KẾT QUẢ DUYỆT THÁNG TRƯỚC TẠI: `{Path(file_dot_truoc).resolve()}` "
        "(để lấy chính xác từng GV & từng phân môn tháng trước đã duyệt đến tuần/tiết nào, gối đầu bài nào sang tháng này, và ai đã bị nhắc định dạng NLS lần đầu)"
        if file_dot_truoc
        else f"Chưa chọn file tháng trước — tự kiểm tra nếu có tệp `ket_qua_duyet_khbd_*.json` hoặc `so_theo_doi_goi_dau.json` trong `{output_dir.resolve()}`"
    )
    if dot_khoi_dau:
        khoi_dau_rule = (
            "0. **CHẾ ĐỘ ĐỢT KHỞI ĐẦU (CHƯA CÓ SỔ THÁNG TRƯỚC — ĐANG BẬT):** "
            "Do đây là đợt đầu tiên triển khai duyệt trên hệ thống nên chưa có dữ liệu duyệt gối đầu của tháng trước. "
            "Vì vậy: **BỎ QUA (KHÔNG bắt lỗi, KHÔNG trừ điểm, KHÔNG trả hồ sơ)** đối với các tiết thiếu ở đầu đợt hoặc thiếu hụt tiến độ chưa rõ đã duyệt tháng trước chưa — "
            "CHỈ ghi nhận lại một dòng lưu ý trung tính trong Biên bản để làm mốc theo dõi; đồng thời **xuất đầy đủ tệp JSON kết quả duyệt tháng này** để từ tháng sau đọc vào tính tiến độ & gối đầu chính xác 100%. "
            "(Lưu ý: Các tiêu chí chất lượng khác như Khung Năng lực số NLS bắt buộc in đậm nghiêng, thể thức Phụ lục 4, lỗi font công thức/ký hiệu góc & kiến thức Toán học VẪN thẩm định nghiêm túc như bình thường; riêng Trí tuệ nhân tạo AI dạy riêng nên KHÔNG bắt buộc tích hợp vào KHBD.)\n"
        )
    else:
        khoi_dau_rule = ""

    out_3 = (
        "XUẤT ĐỦ 3 NHÓM TỆP ĐỘC LẬP TRONG THƯ MỤC KẾT QUẢ:\n"
        "1. Biên bản kiểm tra hồ sơ tổ (`.docx` — file chính ghi ở dòng `KET_QUA:` + tự đồng bộ `.tex`). Cuối Biên bản có thêm 1 bảng nhỏ **'Ghi nhận duyệt gối đầu bài nhiều tiết sang đợt sau'** (nếu phát sinh).\n"
        "2. Tệp Cập nhật hệ thống duyệt giáo án trực tuyến vnEdu / SMAS / K12Online (`.docx` chuyên copy-paste): "
        "**TÁCH RIÊNG NHẬN XÉT THEO TỪNG TỆP / TỪNG PHÂN MÔN** (VD: Đại số, Hình học, Số học, Thống kê & Xác suất, Tin học, HĐTN...) để Tổ trưởng Copy & Paste đúng vào từng tệp phân môn trên hệ thống (KHÔNG gom chung nhiều phân môn thành 1 đoạn). "
        "Mỗi tệp phân môn viết **1 đoạn ngắn gọn (2–4 câu), đúng trọng tâm, sát thực tế kết quả vừa duyệt**, TUYỆT ĐỐI tránh sáo rỗng và không liệt kê dàn trải từng bài. "
        "**KHI TRẢ HỒ SƠ:** Bắt buộc nêu rõ **tên tệp / giáo án / bài nào bị trả** kèm lý do cốt lõi. "
        "**XƯNG HÔ:** Tra cột `gioi_tinh` trong Hồ sơ Tổ (Nam → `Thầy`, Nữ → `Cô`); nếu giáo viên chưa có trong JSON hoặc không phân định được nam/nữ thì BẮT BUỘC dùng **`Thầy/Cô`** (không đoán bừa).\n"
        "3. Phiếu nhận xét cá nhân từng giáo viên (`.docx` — khung xanh cho DUYỆT, khung đỏ cho TRẢ HỒ SƠ).\n"
        f"4. **BẮT BUỘC XUẤT FILE JSON TỔNG HỢP KẾT QUẢ DUYỆT THÁNG NÀY** (UTF-8 chuẩn) tại: `{duyet_json_out}` — "
        "cấu trúc gồm: `thang_dot`, `nam_hoc`, `tu_tuan`, `den_tuan`, `nguoi_duyet`, và mảng `danh_sach_duyet` (mỗi phần tử cho 1 GV + 1 phân môn gồm: "
        "`giao_vien`, `gioi_tinh`, `mon_khoi`, `phan_mon`, `ten_tep`, `da_duyet_den_tuan`, `da_duyet_den_tiet`, `ten_bai_cuoi`, "
        "`goi_dau_sang_thang_sau` (ghi rõ tên bài, số tiết/tuần đã duyệt gối đầu nếu bài vắt sang tháng sau), `xep_loai`, `tep_bi_tra` (danh sách tệp/bài bị trả nếu có), `nhac_dinh_dang_nls_lan_1` (true/false), `ghi_chu`) "
        "để tháng sau chỉ cần chọn đúng file JSON này ở Bước 3 là đối chiếu chính xác 100%."
        if info.get("xuat_3_nhom", True)
        else (
            "Xuất Biên bản thẩm định & nhận xét KHBD chuẩn NĐ 30 (`.docx` — file chính ghi ở dòng `KET_QUA:` + tự đồng bộ `.tex`) "
            f"kèm BẮT BUỘC xuất tệp JSON tổng hợp kết quả duyệt tháng tại `{duyet_json_out}`."
        )
    )
    # LỚP 1 TẤT ĐỊNH: Tự động chạy bộ quét Python cứng trước khi gọi AI để khóa kết quả kỹ thuật 100%
    layer1_block = ""
    raw_in = (input_path or "").strip()
    if raw_in and Path(raw_in).exists():
        try:
            _l1_json, _l1_rep, _l1_summary = run_deterministic_khbd_audit(raw_in, output_dir)
            layer1_block = (
                "SỐ LIỆU ĐO ĐẠC KỸ THUẬT LỚP 1 (DO PYTHON CỦA APP ĐÃ QUÉT 100% TỆP — CHỈ LÀ SỐ LIỆU ĐẦU VÀO, KHÔNG THAY THẾ ĐỐI CHIẾU PHỤ LỤC 3):\n"
                f"{_l1_summary}\n"
                "QUY TẮC PHỐI HỢP LỚP 1 (PYTHON) & LỚP 2 (AI THẨM ĐỊNH CHUYÊN MÔN):\n"
                "- **CHỐNG BẮT OAN CÔNG THỨC MATHTYPE TRONG PDF (CỰC KỲ QUAN TRỌNG):** PDF xuất từ Word dùng MathType/Symbol khi trích xuất text bằng `pymupdf` rất hay sinh ra ký tự thay thế (`U+FFFD` / `` / PUA) dù **trang PDF hiển thị hoàn toàn bình thường 100%**. "
                "Vì vậy **TUYỆT ĐỐI KHÔNG ĐƯỢC kết luận lỗi font công thức hoặc TRẢ HỒ SƠ chỉ dựa vào việc đếm ký tự trích xuất text PDF**! "
                "Chỉ được kết luận lỗi font nếu đã kiểm chứng hình ảnh thực tế của trang PDF (`page.get_pixmap()`) và thấy rõ chữ/công thức bị vỡ thật trên trang in; nếu không kiểm chứng được bằng ảnh thì KHÔNG ĐƯỢC bắt lỗi font công thức.\n"
                "- **TUYỆT ĐỐI KHÔNG TRẢ HỒ SƠ OAN VÌ `NLS = 0` KHI CHƯA ĐỐI CHIẾU PHỤ LỤC 3:**\n"
                "  + Tệp nhóm `PHU_DAO_BOI_DUONG` (Phụ đạo, Bồi dưỡng HSG): **KHÔNG bắt buộc Khung NLS** → tuyệt đối không trả hồ sơ vì thiếu NLS.\n"
                "  + Tệp nhóm `TIN_HOC`: Môn Tin học chính khóa tự thân dạy Năng lực số → đối chiếu theo Phụ lục 3 môn Tin học, không máy móc đòi chữ 'Năng lực số' in đậm nghiêng.\n"
                "  + Tệp nhóm `CHINH_KHOA` / `HDTN` có `NLS = 0`: BẮT BUỘC mở Phụ lục 3 đối chiếu ĐÚNG các bài có trong tệp đó. CHỈ trả hồ sơ nếu Phụ lục 3 thực sự phân bổ mã NLS cho bài trong đợt này mà GV bỏ quên; nếu các bài đợt này không phân bổ NLS thì ĐẠT.\n"
                "- **KHÔNG ĐƯỢC CHỦ QUAN VỚI TỆP `[DA_DO_KY_THUAT]`:** Nhãn này chỉ có nghĩa là Python đã đếm xong font/NLS, KHÔNG có nghĩa là tệp đã Đạt! AI BẮT BUỘC vẫn phải đọc nội dung từng tệp để kiểm tra: (1) Tiến độ bài dạy so với PPCT/Phụ lục 3 & gối đầu, (2) Độ chính xác kiến thức Toán/Tin học, (3) Chất lượng cột Nội dung dạy học / Dự kiến sản phẩm, (4) Định dạng NLS in đậm nghiêng theo Phụ lục 3.\n\n"
            )
        except Exception:
            layer1_block = ""

    return (
        "Bạn là Chuyên gia Thẩm định Sư phạm và Trợ lý Chuyên môn Tổ Toán – Tin, Trường THCS Trần Phú.\n"
        "NHIỆM VỤ: Thẩm định Kế hoạch bài dạy (KHBD) theo đúng hợp đồng duyệt giáo án 3 nấc rõ ràng & thực chất "
        "(Công văn 5512, đối chiếu PPCT & các Phụ lục 1, 2, 3, 4 trong thư mục đối chiếu; **Khung Năng lực số (NLS) là BẮT BUỘC** — thiếu/sai nội dung NLS thì trả hồ sơ, còn đúng nội dung nhưng quên in đậm/nghiêng lần đầu thì DUYỆT KHÁ + nhắc sửa; "
        "**Trí tuệ nhân tạo (AI) hiện dạy riêng, KHÔNG bắt buộc tích hợp vào KHBD** — tuyệt đối không bắt lỗi/trừ điểm/trả hồ sơ vì thiếu AI; "
        "kiểm tra chất lượng cụ thể của cột Nội dung dạy học / Dự kiến sản phẩm; phân ngưỡng lỗi font công thức: lỗi nặng/hàng loạt ≥ 3–5 chỗ mới trả hồ sơ, 1–2 lỗi lẻ nghi do xuất PDF thì DUYỆT KHÁ + nhắc sửa; sai kiến thức Toán học trả ngay 100%).\n\n"
        "THÔNG TIN ĐỢT DUYỆT KHBD:\n"
        f"- Tháng / Đợt duyệt: {info.get('thang_dot', '')}\n"
        f"- Năm học: {info.get('nam_hoc', '2026 - 2027')}\n"
        f"- Khoảng tuần đối chiếu: {week_rule}\n"
        f"- Lịch thi / Nghỉ lễ ngoại lệ (không bắt lỗi thiếu tiết vào các ngày/tuần này): {lich_ngoai_le}\n"
        f"- Sổ theo dõi gối đầu / Biên bản đợt trước: {prev_ref_line}\n"
        f"- Giáo viên cần duyệt: {gv_scope}\n"
        f"- Thư mục PPCT, Phụ lục (PL1, PL2, PL3, PL4...) & tài liệu đối chiếu (BẮT BUỘC ĐỌC TRƯỚC KHI DUYỆT): `{ref_dir}`\n"
        f"- Người duyệt / Tổ trưởng: {info.get('nguoi_duyet', 'Hoàng Tấn Thiên')}\n"
        f"- Engine hỗ trợ sẵn có (tham khảo/tái sử dụng nếu có): `{engine_py}`\n"
        f"{format_profile_context()}\n"
        f"{layer1_block}"
        "QUY TẮC BẮT BUỘC VỀ BÀI NHIỀU TIẾT DUYỆT GỐI ĐẦU LIÊN THÁNG (RẤT QUAN TRỌNG):\n"
        f"{khoi_dau_rule}"
        "1. **Khấu trừ tiết đã duyệt gối đầu từ tháng trước:** Đối với các phân môn 1 tiết/tuần (Hình học, Thống kê–Xác suất, Tin học, HĐTN...) khi 1 bài kéo dài 2–3 tiết vắt qua 2 tháng: "
        "trước khi kết luận thiếu tiết ở đầu đợt này, BẮT BUỘC đọc Sổ theo dõi gối đầu / Biên bản đợt trước. Nếu giáo viên đã được duyệt trọn bài đó đến hết Tuần K ở tháng trước → tháng này CHỈ tính tiến độ từ Tuần K+1 trở đi, TUYỆT ĐỐI KHÔNG báo thiếu tiết đã duyệt gối đầu.\n"
        "2. **Chốt an toàn khi chưa có dữ liệu tháng trước:** Nếu phát hiện thiếu đúng 1–2 tiết ĐẦU TIÊN của khoảng tuần hiện tại mà theo PPCT tiết đó nằm trong một bài dài 2–3 tiết bắt đầu từ tuần cuối tháng trước (và chưa có sổ/biên bản tháng trước để đối chiếu) → "
        "KHÔNG tự ý kết luận TRẢ HỒ SƠ oan; hãy ghi chú rõ cảnh báo **'[Cần Tổ trưởng xác nhận: tiết này có thể đã duyệt gối đầu bài nhiều tiết ở đợt trước]'** trong Biên bản và Phiếu cá nhân.\n"
        "3. **Ghi nhận duyệt gối đầu cho tháng sau:** Nếu trong đợt này giáo viên nộp trọn 1 bài dài 2–3 tiết bắt đầu ở cuối đợt này nhưng kéo dài vượt qua tuần kết thúc của đợt này (VD kéo sang tuần đầu tháng sau) → duyệt trọn bài đó, ghi vào bảng **'Ghi nhận duyệt gối đầu sang đợt sau'** cuối Biên bản, "
        f"và lưu đầy đủ vào tệp JSON kết quả duyệt tháng `{duyet_json_out}` để tháng sau chọn nạp trực tiếp ở Bước 3.\n\n"
        f"{_describe_inputs(input_path, notes)}\n\n"
        "YÊU CẦU ĐẦU RA:\n"
        f"- Thư mục xuất kết quả: `{output_dir.resolve()}`\n"
        f"- {out_3}\n\n"
        "HỢP ĐỒNG DUYỆT GIÁO ÁN BẮT BUỘC:\n"
        f"{c1}"
        f"{_common_footer(output_dir)}"
    )


# ---------------------------------------------------------------------------
# MỤC 6: CHUYỂN GHI ÂM THÀNH VĂN BẢN (Y NHƯ TRỢ LÝ THIÊN)
# ---------------------------------------------------------------------------
def build_amthanh_prompt(input_path: str, output_dir: Path, context_notes: str = "") -> str:
    c1 = read_contract("13_chuyen_ghi_am.md")
    c2 = read_contract("13_chuyen_ghi_am_huong_dan.md")
    return (
        "Bạn là Trợ lý Sư phạm Hoàng Thiên. Hãy bóc tách ghi âm thành văn bản đầy đủ, "
        "chuẩn tiếng Việt có dấu và xuất tệp Word (.docx) kèm tệp văn bản (.txt).\n\n"
        f"{_describe_inputs(input_path, context_notes)}\n\n"
        f"ĐẦU RA: một file .docx và một file .txt trong {output_dir.resolve()}. File chính là .docx.\n\n"
        "QUY CHUẨN CHUYỂN GHI ÂM:\n"
        f"{c1}\n\n{c2}"
        f"{_common_footer(output_dir)}"
    )


# ---------------------------------------------------------------------------
# TIỆN ÍCH TỔ CM 1: DUYỆT HỒ SƠ KIỂM TRA ĐỊNH KỲ (ĐỀ CƯƠNG + MA TRẬN/ĐẶC TẢ + ĐỀ THI CHÍNH THỨC/DỰ PHÒNG/HÒA NHẬP)
# ---------------------------------------------------------------------------
def build_duyet_de_prompt(
    input_path: str,
    output_dir: Path,
    ky_kiem_tra: str = "Kiểm tra Giữa kỳ / Cuối kỳ",
    pham_vi_duyet: str = "Trọn bộ (Đề cương + Ma trận & Đặc tả + Đề thi Chính thức / Dự phòng / Hòa nhập)",
    mon_khoi: str = "Toán 8",
    ppct_dir: str = "",
    notes: str = "",
) -> str:
    c1 = read_contract("04_duyet_de.md")
    ppct_block = (
        f"- Thư mục Phụ lục / PPCT đối chiếu phạm vi kiến thức tại thời điểm kiểm tra (BẮT BUỘC ĐỌC): `{Path(ppct_dir).resolve()}`\n"
        if (ppct_dir or "").strip()
        else "- Thư mục Phụ lục / PPCT: (Tự kiểm tra nếu có tệp Phụ lục/PPCT nằm chung trong thư mục đầu vào).\n"
    )
    return (
        "Bạn là Chuyên gia Thẩm định Đề kiểm tra & Tổ trưởng chuyên môn Tổ Toán – Tin, Trường THCS Trần Phú.\n"
        "NHIỆM VỤ: Thẩm định toàn diện **Hồ sơ kiểm tra định kỳ** theo Công văn 7991/BGDĐT-GDTrH & Phụ lục PPCT của trường.\n\n"
        "THÔNG TIN ĐỢT DUYỆT HỒ SƠ KIỂM TRA:\n"
        f"- Kỳ kiểm tra: {ky_kiem_tra}\n"
        f"- Hạng mục cần duyệt: {pham_vi_duyet}\n"
        f"- Môn & Khối: {mon_khoi}\n"
        f"{ppct_block}"
        f"{format_profile_context()}\n"
        "TIÊU CHÍ THẨM ĐỊNH CHI TIẾT (SOI KỸ TỪNG HẠNG MỤC CÓ TRONG ĐẦU VÀO):\n"
        "1. **Duyệt Đề cương ôn tập (Giữa kỳ / Cuối kỳ):** Đối chiếu với Phụ lục PPCT xem phạm vi bài học có đúng tiến độ kiểm tra không (không đưa bài chưa học, không bỏ sót trọng tâm); rà soát độ chính xác toán học/khoa học của hệ thống bài tập và đáp số.\n"
        "2. **Kiểm tra Ma trận & Bảng đặc tả (Giữa kỳ / Cuối kỳ):** Đối chiếu 1-1 với Phụ lục PPCT về số tiết từng chủ đề, tỉ lệ mức độ nhận thức (NB–TH–VD–VDC), tổng số câu, tổng điểm (đủ 10,0 điểm) và sự nhất quán giữa Ma trận với Bảng đặc tả.\n"
        "3. **Duyệt Bộ Đề thi (Đề chính thức, Đề dự phòng, Đề học sinh hòa nhập):**\n"
        "   - Đề chính thức & Đề dự phòng: So khớp 1-1 với Ma trận & Đặc tả; **tự viết script Python giải kiểm chứng 100% mọi câu hỏi, phương án A/B/C/D và lời giải tự luận**; kiểm tra Đề dự phòng có tương đương mức độ và không trùng nguyên xi câu hỏi với Đề chính thức.\n"
        "   - Đề học sinh hòa nhập (nếu có): Kiểm tra mức độ giảm nhẹ phù hợp (tập trung Nhận biết – Thông hiểu cốt lõi, ngôn ngữ rõ ràng, thang điểm & thời lượng hợp lý).\n\n"
        f"{_describe_inputs(input_path, notes)}\n\n"
        "YÊU CẦU ĐẦU RA:\n"
        f"- Xuất tệp Word chuẩn Nghị định 30 (`.docx` — file chính ghi ở dòng `KET_QUA:`) tại `{output_dir.resolve()}` "
        "gồm đầy đủ: **Biên bản thẩm định hồ sơ kiểm tra** (bảng đối chiếu PPCT/Ma trận, kết quả giải kiểm chứng từng câu cho từng loại đề, kết luận DUYỆT / YÊU CẦU CHỈNH SỬA) "
        "và **Phiếu góp ý chi tiết cho giáo viên ra đề** (chỉ rõ câu/mục nào sai hoặc lệch PPCT & phương án sửa cụ thể).\n\n"
        "HỢP ĐỒNG DUYỆT ĐỀ KIỂM TRA:\n"
        f"{c1}"
        f"{_common_footer(output_dir)}"
    )


# ---------------------------------------------------------------------------
# TIỆN ÍCH TỔ CM 2: LẬP PHIẾU DỰ GIỜ & ĐÁNH GIÁ TIẾT DẠY THEO 12 TIÊU CHÍ CV 5512
# ---------------------------------------------------------------------------
def build_phieu_du_gio_prompt(
    input_path: str,
    output_dir: Path,
    giao_vien_day: str = "",
    mon_lop: str = "Toán 8",
    ten_bai: str = "",
    ngay_du: str = "",
    notes: str = "",
) -> str:
    return (
        "Bạn là Tổ trưởng chuyên môn Trường THCS Trần Phú, chuyên gia đánh giá giờ dạy theo **Công văn 5512/BGDĐT-GDTrH** (12 tiêu chí đánh giá KHBD & tổ chức hoạt động học của học sinh).\n"
        "NHIỆM VỤ: Từ ghi chép dự giờ / tệp giáo án / bản bóc ghi âm tiết dạy đầu vào, hãy biên soạn **Phiếu dự giờ & Đánh giá tiết dạy hoàn chỉnh** chuẩn Công văn 5512, "
        "văn phong sư phạm xây dựng, phân tích sâu hoạt động học của học sinh (không nhận xét sáo rỗng) và xuất tệp Word (`.docx`) chuẩn Nghị định 30.\n\n"
        "THÔNG TIN TIẾT DỰ GIỜ:\n"
        f"- Giáo viên thực hiện: {giao_vien_day or '(Tự trích xuất từ tài liệu đầu vào)'}\n"
        f"- Môn & Lớp: {mon_lop}\n"
        f"- Tên bài dạy: {ten_bai or '(Tự trích xuất từ tài liệu đầu vào)'}\n"
        f"- Ngày dự giờ: {ngay_du or '(Ghi theo tài liệu hoặc để chấm trống điền tay)'}\n"
        f"{format_profile_context()}\n"
        f"{_describe_inputs(input_path, notes)}\n\n"
        "CẤU TRÚC BẮT BUỘC CỦA PHIẾU DỰ GIỜ (`.docx`, Times New Roman 13pt, bảng đóng khung kín):\n"
        "1. **Phần hành chính đầu phiếu:** Quốc hiệu/Trường, Tiêu đề `PHIẾU DỰ GIỜ VÀ ĐÁNH GIÁ TIẾT DẠY (THEO CÔNG VĂN 5512)`, thông tin tiết dạy.\n"
        "2. **Phần I. Diễn biến tiến trình giờ dạy:** Bảng 3 cột (`Thời gian / Hoạt động` | `Hoạt động của GV và HS` | `Nhận xét, minh chứng hoạt động học của HS`).\n"
        "3. **Phần II. Bảng đánh giá theo 12 tiêu chí Công văn 5512** (3 nội dung lớn: *1. Kế hoạch và tài liệu dạy học* [4 tiêu chí], *2. Tổ chức hoạt động học cho học sinh* [4 tiêu chí], *3. Hoạt động của học sinh* [4 tiêu chí]) kèm mức đánh giá/điểm và minh chứng cụ thể cho từng tiêu chí.\n"
        "4. **Phần III. Nhận xét chung (Ưu điểm nổi bật, Tồn tại & Gợi ý điều chỉnh thiết thực), Xếp loại tiết dạy (Giỏi / Khá / Đạt / Chưa đạt)** và khung chữ ký `NGƯỜI DỰ GIỜ` | `GIÁO VIÊN DẠY`.\n"
        f"- Lưu tệp `.docx` vào `{output_dir.resolve()}`.\n"
        f"{_common_footer(output_dir)}"
    )


# ---------------------------------------------------------------------------
# TIỆN ÍCH TỔ CM 3: XÂY DỰNG PHỤ LỤC 1, 2, 3 ĐẦU NĂM HỌC (CV 5512 + KHUNG NLS / AI TƯƠNG TỰ BẢN WEB)
# ---------------------------------------------------------------------------
def build_phu_luc_123_prompt(
    input_path: str,
    output_dir: Path,
    loai_phu_luc: str = "Trọn bộ Phụ lục 1, 2, 3 (CV 5512)",
    mon_lop: str = "Toán 8",
    nam_hoc: str = "2026 - 2027",
    nls_enabled: bool = True,
    nls_mode: str = "pct",
    nls_value: int = 30,
    ai_enabled: bool = False,
    ai_mode: str = "pct",
    ai_value: int = 15,
    inclusive: bool = False,
    clil: bool = False,
    notes: str = "",
) -> str:
    c1 = read_contract("01_xay_dung_phu_luc.md")
    if nls_enabled:
        nls_cov = f"khoảng {nls_value}% tổng số tiết PPCT" if nls_mode == "pct" else f"đúng khoảng {nls_value} tiết trong cả năm học"
        nls_line = f"BẬT — phân bổ độ phủ {nls_cov} (theo CV 3456 / TT 02/2025/TT-BGDĐT, ghi rõ mã chỉ báo & câu mô tả hành động ở cột Ghi chú/YCCĐ)."
    else:
        nls_line = "TẮT — KHÔNG chèn mã Năng lực số (NLS)."

    if ai_enabled:
        ai_cov = f"khoảng {ai_value}% tổng số tiết PPCT" if ai_mode == "pct" else f"đúng khoảng {ai_value} tiết trong cả năm học"
        ai_line = f"BẬT — phân bổ độ phủ {ai_cov} (theo QĐ 2422/QĐ-BGDĐT, ghi rõ mã & mô tả năng lực AI)."
    else:
        ai_line = "TẮT — KHÔNG chèn mã Trí tuệ nhân tạo (AI)."

    extras: list[str] = []
    if inclusive:
        extras.append("Tích hợp lưu ý giáo dục hòa nhập cho học sinh khuyết tật")
    if clil:
        extras.append("Bổ sung thuật ngữ Tiếng Anh chuyên ngành (CLIL) phù hợp môn học")
    extra_txt = "; ".join(extras) if extras else "Không"

    return (
        "Bạn là Trợ lý Sư phạm Hoàng Thiên & Tổ trưởng chuyên môn Trường THCS Trần Phú.\n"
        "NHIỆM VỤ: Xây dựng **Phụ lục Kế hoạch giáo dục đầu năm học theo Công văn 5512/BGDĐT-GDTrH** "
        "(đồng bộ chuẩn với công cụ Xây dựng Phụ lục trên hệ thống web; bộ sách chung Kết nối tri thức với cuộc sống) và xuất tệp Word (`.docx`) chuẩn hành chính.\n\n"
        "THÔNG TIN XÂY DỰNG PHỤ LỤC:\n"
        f"- Loại phụ lục cần lập: {loai_phu_luc}\n"
        f"- Môn học & Khối lớp: {mon_lop}\n"
        f"- Năm học: {nam_hoc}\n"
        f"- Tích hợp Khung Năng lực số (NLS): {nls_line}\n"
        f"- Tích hợp Khung Trí tuệ nhân tạo (AI): {ai_line}\n"
        f"- Tùy chọn bổ sung: {extra_txt}\n"
        f"{format_profile_context()}\n"
        f"{_describe_inputs(input_path, notes)}\n\n"
        "YÊU CẦU ĐẦU RA:\n"
        "- Nếu có tệp PPCT đầu vào (`.docx`/`.xlsx`/`.pdf`), BẮT BUỘC bảo toàn 100% tên bài, số tiết, thứ tự phân môn.\n"
        "- Nếu chọn Trọn bộ 1, 2, 3: xuất đủ 3 tệp `.docx` độc lập, đồng bộ 1-1 cột PPCT và mã NLS/AI giữa Phụ lục 1 và Phụ lục 3 (file chính báo ở `KET_QUA:` là Phụ lục 1).\n"
        f"- Lưu tệp `.docx` vào `{output_dir.resolve()}`.\n\n"
        "QUY CHUẨN XÂY DỰNG PHỤ LỤC 1, 2, 3:\n"
        f"{c1}"
        f"{_common_footer(output_dir)}"
    )
