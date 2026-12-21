# -*- coding: utf-8 -*-
"""
Tạo Kế hoạch Bồi dưỡng thường xuyên Cá nhân năm học 2026-2027
cho Thầy Hoàng Tấn Thiên - Tổ trưởng Tổ Toán - Tin học.
Bám sát 100% cấu trúc, bảng biểu và văn phong mẫu của Thầy Phó Hiệu trưởng (Nguyễn Ngọc Nam),
kết hợp bổ sung Thuận lợi/Khó khăn sau sáp nhập Cơ sở 1 & Cơ sở 2.
Chuẩn Nghị định 30/2020/NĐ-CP, Times New Roman 13pt, Header/Footer xanh dương #5B9BD5.
"""

import os
import sys
from pathlib import Path
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

sys.path.append(os.path.dirname(__file__))
from base_bdtx_helper import (
    create_base_document, setup_native_header_footer,
    format_table_borders_closed, set_table_no_borders,
    remove_all_tables_first_line_indent, add_p, add_heading_1,
    add_heading_2, add_can_cu, COLOR_BLACK, COLOR_RED
)


def set_cell_shading(cell, fill_hex="F2F2F2"):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def build_ke_hoach_ca_nhan():
    doc = create_base_document()
    setup_native_header_footer(
        doc,
        header_right_text="Giáo viên: Hoàng Tấn Thiên",
        footer_left_text="Kế hoạch BDTX Cá nhân – Tổ Toán - Tin"
    )

    # 1. Quốc hiệu & Cơ quan ban hành (Bám sát Table 0 mẫu PHT)
    tbl_top = doc.add_table(rows=2, cols=2)
    tbl_top.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl_top.autofit = False
    set_table_no_borders(tbl_top)

    c00, c01 = tbl_top.rows[0].cells
    c10, c11 = tbl_top.rows[1].cells
    c00.width = c10.width = Inches(2.9)
    c01.width = c11.width = Inches(3.9)

    p00 = c00.paragraphs[0]
    p00.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p00.paragraph_format.line_spacing = 1.15
    p00.paragraph_format.space_before = Pt(0)
    p00.paragraph_format.space_after = Pt(0)
    r = p00.add_run("TRƯỜNG THCS TRẦN PHÚ\n")
    r.font.name = "Times New Roman"; r.font.size = Pt(12); r.bold = False
    r = p00.add_run("TỔ TOÁN – TIN HỌC\n")
    r.font.name = "Times New Roman"; r.font.size = Pt(12); r.bold = True
    r = p00.add_run("━━━━━━━━━━━━")
    r.font.name = "Times New Roman"; r.font.size = Pt(9)

    p01 = c01.paragraphs[0]
    p01.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p01.paragraph_format.line_spacing = 1.15
    p01.paragraph_format.space_before = Pt(0)
    p01.paragraph_format.space_after = Pt(0)
    r = p01.add_run("CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM\n")
    r.font.name = "Times New Roman"; r.font.size = Pt(11.5); r.bold = True
    r = p01.add_run("Độc lập – Tự do – Hạnh phúc\n")
    r.font.name = "Times New Roman"; r.font.size = Pt(12); r.bold = True
    r = p01.add_run("━━━━━━━━━━━━━━━━━━")
    r.font.name = "Times New Roman"; r.font.size = Pt(9)

    p11 = c11.paragraphs[0]
    p11.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p11.paragraph_format.space_before = Pt(2)
    p11.paragraph_format.space_after = Pt(0)
    r = p11.add_run("Xuân Đông, ngày 30 tháng 11 năm 2026")
    r.font.name = "Times New Roman"; r.font.size = Pt(12); r.italic = True

    # 2. Tiêu đề văn bản (Bám sát mẫu PHT)
    add_p(doc, "KẾ HOẠCH", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=8, space_after=2, indent=False, size=14)
    add_p(doc, "Bồi dưỡng thường xuyên cá nhân năm học 2026 - 2027", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=0, space_after=2, indent=False, size=13)
    add_p(doc, "(Dành cho Giáo viên cơ sở giáo dục phổ thông)", italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=0, space_after=8, indent=False, size=12.5)

    # 3. Thông tin cá nhân (Bám sát mẫu PHT)
    add_p(doc, "- Họ và tên: Hoàng Tấn Thiên", space_before=1, space_after=1)
    add_p(doc, "- Ngày, tháng, năm sinh: 12/09/1987", space_before=1, space_after=1)
    add_p(doc, "- Chức vụ: Tổ trưởng Tổ chuyên môn Toán – Tin học", space_before=1, space_after=1)
    add_p(doc, "- Nhiệm vụ được phân công: Phụ trách công tác chuyên môn Tổ Toán – Tin học toàn trường (Cơ sở 1 và Cơ sở 2); trực tiếp giảng dạy môn Toán (khối 6, khối 9).", space_before=1, space_after=1)
    add_p(doc, "- Đơn vị công tác: Trường THCS Trần Phú, xã Xuân Đông, thành phố Đồng Nai.", space_before=1, space_after=6)

    # I. CĂN CỨ XÂY DỰNG KẾ HOẠCH
    add_heading_1(doc, "I. CĂN CỨ XÂY DỰNG KẾ HOẠCH")
    add_can_cu(doc, [
        "Căn cứ Thông tư số 17/2019/TT-BGDĐT ngày 01 tháng 11 năm 2019 của Bộ trưởng Bộ Giáo dục và Đào tạo về việc ban hành Chương trình bồi dưỡng thường xuyên giáo viên cơ sở giáo dục phổ thông;",
        "Căn cứ Thông tư số 19/2019/TT-BGDĐT ngày 12 tháng 11 năm 2019 của Bộ trưởng Bộ Giáo dục và Đào tạo về ban hành Quy chế bồi dưỡng thường xuyên cán bộ quản lý, giáo viên cơ sở giáo dục mầm non, cơ sở giáo dục phổ thông và giáo viên trung tâm giáo dục thường xuyên; Thông tư số 17/2022/TT-BGDĐT ngày 05 tháng 12 năm 2022 của Bộ trưởng Bộ Giáo dục và Đào tạo sửa đổi, bổ sung một số điều của Quy chế bồi dưỡng thường xuyên ban hành kèm theo Thông tư số 19/2019/TT-BGDĐT;",
        "Căn cứ Kế hoạch số 6931/KH-SGDĐT ngày 31 tháng 10 năm 2026 của Sở Giáo dục và Đào tạo thành phố Đồng Nai về việc Tổ chức bồi dưỡng thường xuyên cho cán bộ quản lý, giáo viên các cơ sở giáo dục mầm non, phổ thông, giáo dục nghề nghiệp - giáo dục thường xuyên và báo cáo kết quả bồi dưỡng thường xuyên trên hệ thống TEMIS năm học 2026 - 2027;",
        "Căn cứ Kế hoạch số 154/KH-THCS.TP ngày 25 tháng 11 năm 2026 của Trường THCS Trần Phú về việc Tổ chức bồi dưỡng thường xuyên cho cán bộ quản lý, giáo viên và báo cáo kết quả bồi dưỡng thường xuyên trên hệ thống TEMIS năm học 2026 - 2027;",
        "Căn cứ kết quả đánh giá Chuẩn nghề nghiệp giáo viên cơ sở giáo dục phổ thông năm học 2025 - 2026 và yêu cầu thực tiễn công tác giảng dạy, điều hành chuyên môn Tổ Toán – Tin học tại Trường THCS Trần Phú."
    ])

    # II. ĐẶC ĐIỂM TÌNH HÌNH (THUẬN LỢI, KHÓ KHĂN)
    add_heading_1(doc, "II. ĐẶC ĐIỂM TÌNH HÌNH")
    add_heading_2(doc, "1. Thuận lợi")
    add_p(doc, "- Luôn nhận được sự quan tâm, chỉ đạo sát sao của Chi bộ, Ban Giám hiệu nhà trường và sự phối hợp, đồng thuận cao của tập thể giáo viên trong Tổ chuyên môn Toán – Tin học.")
    add_p(doc, "- Sau khi sáp nhập Trường THCS Trần Phú (gồm Cơ sở 1 và Cơ sở 2), quy mô đội ngũ giáo viên bộ môn Toán – Tin học được mở rộng, tập hợp nhiều thầy cô giàu kinh nghiệm giảng dạy từ cả hai cơ sở; tạo điều kiện thuận lợi cho việc chia sẻ học liệu số, tổ chức sinh hoạt chuyên môn theo nghiên cứu bài học (NCBH) và hỗ trợ lẫn nhau trong công tác tự bồi dưỡng.")
    add_p(doc, "- Cơ sở vật chất, phòng máy Tin học và hạ tầng mạng Internet tại cả hai cơ sở từng bước được đầu tư đồng bộ, tạo điều kiện thuận lợi để tự học trên hệ thống TEMIS và ứng dụng công nghệ số, Trí tuệ nhân tạo (AI) trong giảng dạy.")
    add_p(doc, "- Bản thân được phân công giảng dạy đúng chuyên ngành đào tạo (ĐHSP Toán, Cử nhân Tin học), có tinh thần trách nhiệm cao và chủ động trong công tác tự học, tự bồi dưỡng.")

    add_heading_2(doc, "2. Khó khăn")
    add_p(doc, "- Sau sáp nhập, nhà trường tổ chức dạy học đồng thời tại hai điểm trường (Cơ sở 1 và Cơ sở 2) có khoảng cách địa lý nhất định, gây khó khăn trong việc di chuyển, sắp xếp lịch họp tổ, dự giờ, thao giảng và hỗ trợ trực tiếp hoạt động bồi dưỡng thường xuyên giữa hai cơ sở.")
    add_p(doc, "- Giai đoạn đầu sau sáp nhập vẫn còn sự khác biệt nhất định về nền nếp chuyên môn, mặt bằng chất lượng học sinh và điều kiện trang thiết bị giữa Cơ sở 1 và Cơ sở 2, đòi hỏi bản thân trên cương vị Tổ trưởng chuyên môn phải dành nhiều thời gian hơn để thống nhất quy chế, đồng bộ hồ sơ chuyên môn (KHBD chuẩn 5512, tích hợp NLS và AI) và gắn kết đội ngũ.")
    add_p(doc, "- Khối lượng công việc lớn do kiêm nhiệm Tổ trưởng chuyên môn và trực tiếp giảng dạy hai khối 6 và 9 (đặc biệt là khối 9 ôn thi tuyển sinh vào lớp 10 THPT) nên quỹ thời gian tự nghiên cứu chuyên sâu ngoài giờ lên lớp chịu nhiều áp lực.")

    # III. MỤC TIÊU BỒI DƯỠNG (Bám sát 3 ý mẫu PHT)
    add_heading_1(doc, "III. MỤC TIÊU BỒI DƯỠNG")
    add_p(doc, "1. Cập nhật kịp thời các chủ trương, chính sách mới của ngành Giáo dục trong năm học 2026 - 2027; nâng cao phẩm chất đạo đức nhà giáo và năng lực ngoại ngữ phục vụ tra cứu học liệu, chuyển đổi số và triển khai Chương trình Giáo dục phổ thông 2018 ở giai đoạn chiều sâu.")
    add_p(doc, "2. Nâng cao năng lực tự phát triển chuyên môn, kỹ năng xây dựng kế hoạch dạy học và giáo dục theo hướng phát triển phẩm chất, năng lực học sinh; đẩy mạnh ứng dụng công nghệ thông tin, Trí tuệ nhân tạo (AI) trong dạy học môn Toán và điều hành hiệu quả hoạt động chuyên môn Tổ Toán – Tin học tại cả hai cơ sở (Cơ sở 1 và Cơ sở 2).")
    add_p(doc, "3. Phát triển năng lực tự học, tự bồi dưỡng, đáp ứng đầy đủ các tiêu chuẩn, tiêu chí của Chuẩn nghề nghiệp giáo viên cơ sở giáo dục phổ thông; phát huy vai trò nòng cốt của Tổ trưởng chuyên môn trong việc hướng dẫn, hỗ trợ giáo viên trong tổ thực hiện hiệu quả công tác bồi dưỡng thường xuyên tại chỗ.")

    # IV. NỘI DUNG, THỜI LƯỢNG VÀ HÌNH THỨC BỒI DƯỠNG (Bám sát Table 1 mẫu PHT)
    add_heading_1(doc, "IV. NỘI DUNG, THỜI LƯỢNG VÀ HÌNH THỨC BỒI DƯỠNG")
    add_p(doc, "Tổng thời lượng thực hiện trong năm học 2026 - 2027 là 120 tiết, phân bổ đều cho 03 chương trình bồi dưỡng theo quy định, cụ thể như sau:")

    tbl1 = doc.add_table(rows=5, cols=6)
    tbl1.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl1.autofit = False
    format_table_borders_closed(tbl1)

    headers1 = ["TT", "Chương trình bồi dưỡng", "Nội dung / Mô đun đăng ký", "Thời lượng", "Hình thức tổ chức", "Thời gian thực hiện"]
    widths1 = [Inches(0.4), Inches(1.4), Inches(2.2), Inches(0.85), Inches(1.05), Inches(0.9)]

    for i, text in enumerate(headers1):
        cell = tbl1.rows[0].cells[i]
        cell.width = widths1[i]
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(cell, "F2F2F2")
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(text)
        r.font.name = "Times New Roman"; r.font.size = Pt(11); r.bold = True

    rows_data1 = [
        [
            "1",
            "Chương trình bồi dưỡng 01\n(Cập nhật kiến thức, kỹ năng chuyên ngành đáp ứng nhiệm vụ năm học)",
            "Thực hiện theo các chuyên đề hướng dẫn của Bộ GD&ĐT và Sở GD&ĐT triển khai trên hệ thống TEMIS (hoặc quy đổi từ các lớp tập huấn chuyên môn do Bộ/Sở GD&ĐT cấp chứng nhận: chuyển đổi số, tích hợp NLS/AI, giáo dục STEM).",
            "40 tiết",
            "Tập trung, bán tập trung và học trực tuyến qua hệ thống TEMIS",
            "Tháng 11/2026 - Tháng 04/2027"
        ],
        [
            "2",
            "Chương trình bồi dưỡng 02\n(Phát triển giáo dục phổ thông của địa phương)",
            "Thực hiện theo quy định tại Mục 2.2b Kế hoạch số 6931/KH-SGDĐT cho giáo viên cấp THCS:\n- Mô đun GVPT 01: Nâng cao phẩm chất đạo đức nhà giáo trong bối cảnh hiện nay (8 tiết LT, 12 tiết TH = 20 tiết).\n- Mô đun GVPT 14: Nâng cao năng lực sử dụng ngoại ngữ hoặc tiếng dân tộc đối với giáo viên trong các cơ sở GDPT (8 tiết LT, 12 tiết TH = 20 tiết).",
            "40 tiết",
            "Tập trung kết hợp tự học qua hệ thống TEMIS và sinh hoạt chuyên đề tại tổ",
            "Tháng 12/2026 - Tháng 04/2027"
        ],
        [
            "3",
            "Chương trình bồi dưỡng 03\n(Phát triển năng lực nghề nghiệp theo vị trí việc làm - Tự chọn trên TEMIS)",
            "Đăng ký 02 mô đun tự chọn trên hệ thống TEMIS (tổng 80 tiết tự chọn để tích lũy đủ tối thiểu 40 tiết theo quy định):\n- Mô đun GVPT 03: Phát triển chuyên môn của bản thân (16 tiết lý thuyết, 24 tiết thực hành = 40 tiết).\n- Mô đun GVPT 04: Xây dựng kế hoạch dạy học và giáo dục theo hướng phát triển phẩm chất, năng lực học sinh (16 tiết lý thuyết, 24 tiết thực hành = 40 tiết).",
            "40 tiết\n(Quy đổi đủ định mức Chương trình 03)",
            "Tự học qua kho học liệu số trên hệ thống TEMIS kết hợp sinh hoạt chuyên môn",
            "Đăng ký trước 01/12/2026; hoàn thành trước 30/04/2027"
        ]
    ]

    for r_idx, r_data in enumerate(rows_data1, start=1):
        for c_idx, val in enumerate(r_data):
            cell = tbl1.rows[r_idx].cells[c_idx]
            cell.width = widths1[c_idx]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_idx in [0, 3, 5] else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.line_spacing = 1.15
            r = p.add_run(val)
            r.font.name = "Times New Roman"; r.font.size = Pt(10.5)
            if c_idx == 3:
                r.bold = True

    # Dòng tổng cộng (gộp cột 0, 1, 2)
    merged_cell = tbl1.rows[4].cells[0].merge(tbl1.rows[4].cells[2])
    merged_cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    p_tot = merged_cell.paragraphs[0]
    p_tot.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_tot = p_tot.add_run("TỔNG CỘNG THỜI LƯỢNG BỒI DƯỠNG BẮT BUỘC TRONG NĂM HỌC")
    r_tot.font.name = "Times New Roman"; r_tot.font.size = Pt(11); r_tot.bold = True

    c_tot_val = tbl1.rows[4].cells[3]
    c_tot_val.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    p_tv = c_tot_val.paragraphs[0]
    p_tv.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_tv = p_tv.add_run("120 tiết")
    r_tv.font.name = "Times New Roman"; r_tv.font.size = Pt(11); r_tv.bold = True

    # V. KẾ HOẠCH TRIỂN KHAI CHI TIẾT THEO THỜI GIAN (Bám sát Table 2 mẫu PHT)
    add_heading_1(doc, "V. KẾ HOẠCH TRIỂN KHAI CHI TIẾT THEO THỜI GIAN")

    tbl2 = doc.add_table(rows=6, cols=3)
    tbl2.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl2.autofit = False
    format_table_borders_closed(tbl2)

    headers2 = ["Thời gian", "Nội dung công việc cụ thể", "Sản phẩm / Minh chứng"]
    widths2 = [Inches(1.15), Inches(3.75), Inches(1.9)]

    for i, text in enumerate(headers2):
        cell = tbl2.rows[0].cells[i]
        cell.width = widths2[i]
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(cell, "F2F2F2")
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(text)
        r.font.name = "Times New Roman"; r.font.size = Pt(11); r.bold = True

    rows_data2 = [
        [
            "Tháng 11/2026",
            "- Nghiên cứu Kế hoạch số 6931/KH-SGDĐT và Kế hoạch số 154/KH-THCS.TP.\n- Rà soát nhu cầu bồi dưỡng, xây dựng Kế hoạch BDTX cá nhân nộp Chuyên môn nhà trường (hoàn thành trước ngày 04/12/2026).\n- Đăng nhập tài khoản cá nhân trên hệ thống TEMIS (https://temis.csdl.edu.vn) đăng ký nhu cầu bồi dưỡng gồm các mô đun GVPT 01, GVPT 14 (CT02) và GVPT 03, GVPT 04 (CT03) (hoàn thành trước ngày 01/12/2026).",
            "- Bản Kế hoạch BDTX cá nhân.\n- Dữ liệu đăng ký các mô đun GVPT 01, GVPT 03, GVPT 04, GVPT 14 trên hệ thống TEMIS."
        ],
        [
            "Tháng 12/2026",
            "- Hoàn thành việc nhập kết quả tự đánh giá và tải minh chứng Chuẩn nghề nghiệp giáo viên năm học 2025 - 2026 lên hệ thống TEMIS (hoàn thành trước ngày 15/12/2026).\n- Bắt đầu nghiên cứu tài liệu lý thuyết và tự học các mô đun GVPT 01, GVPT 14, GVPT 03, GVPT 04 trên kho học liệu số TEMIS.",
            "- Hồ sơ đánh giá Chuẩn nghề nghiệp được cập nhật đầy đủ trên TEMIS."
        ],
        [
            "Tháng 01 - 02/2027",
            "- Tham gia đầy đủ các lớp tập huấn, bồi dưỡng tập trung/trực tuyến của Chương trình 01 và Chương trình 02 do Sở GD&ĐT hoặc Nhà trường tổ chức.\n- Vận dụng kiến thức các mô đun GVPT 03, GVPT 04 vào việc đổi mới phương pháp dạy học môn Toán, xây dựng KHBD chuẩn 5512 tích hợp NLS/AI, tổ chức sinh hoạt chuyên môn theo NCBH và điều phối hiệu quả hoạt động chuyên môn Tổ Toán – Tin học tại cả Cơ sở 1 và Cơ sở 2.",
            "- Giấy chứng nhận/xác nhận tham gia tập huấn (nếu có).\n- KHBD chuẩn 5512, học liệu số, biên bản sinh hoạt chuyên môn theo NCBH."
        ],
        [
            "Tháng 03 - 04/2027",
            "- Hoàn thành toàn bộ nội dung tự học (lý thuyết và thực hành) các mô đun đã đăng ký trên hệ thống TEMIS.\n- Thực hiện đầy đủ các bài kiểm tra trắc nghiệm trực tuyến, bài tập nghiên cứu và viết bài thu hoạch cuối khóa cho từng chương trình bồi dưỡng.",
            "- Kết quả hoàn thành khóa học trên hệ thống TEMIS.\n- Bài thu hoạch, bài tập nghiên cứu đạt từ 5,0 điểm trở lên."
        ],
        [
            "Tháng 05/2027",
            "- Tổng hợp hồ sơ, minh chứng BDTX cá nhân nộp về Tổ chuyên môn và Hội đồng đánh giá nhà trường.\n- Thực hiện tự đánh giá, xếp loại kết quả BDTX năm học 2026 - 2027 và hoàn thiện báo cáo trên hệ thống TEMIS.",
            "- Phiếu đánh giá, xếp loại kết quả BDTX cá nhân.\n- Kết quả công nhận hoàn thành kế hoạch BDTX năm học 2026 - 2027."
        ]
    ]

    for r_idx, r_data in enumerate(rows_data2, start=1):
        for c_idx, val in enumerate(r_data):
            cell = tbl2.rows[r_idx].cells[c_idx]
            cell.width = widths2[c_idx]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_idx == 0 else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.line_spacing = 1.15
            r = p.add_run(val)
            r.font.name = "Times New Roman"; r.font.size = Pt(10.5)
            if c_idx == 0:
                r.bold = True

    # VI. GIẢI PHÁP THỰC HIỆN (Bám sát 3 giải pháp mẫu PHT)
    add_heading_1(doc, "VI. GIẢI PHÁP THỰC HIỆN")
    add_p(doc, "1. Chủ động tự học và thực hành: Sắp xếp thời gian làm việc khoa học để đảm bảo tiến độ tự học trên hệ thống TEMIS; gắn nội dung học tập lý thuyết với việc giải quyết các bài toán thực tiễn trong giảng dạy môn Toán và điều hành chuyên môn Tổ Toán – Tin học tại Trường THCS Trần Phú (đồng bộ hồ sơ chuyên môn hai cơ sở, xây dựng KHBD chuẩn 5512 tích hợp NLS/AI, đổi mới kiểm tra đánh giá, đẩy mạnh chuyển đổi số).")
    add_p(doc, "2. Kết hợp bồi dưỡng cá nhân với sinh hoạt tổ chuyên môn: Chia sẻ kinh nghiệm, tài liệu và hướng dẫn các giáo viên trong Tổ Toán – Tin học (ở cả Cơ sở 1 và Cơ sở 2) cùng khai thác kho học liệu số trên TEMIS, kết hợp tổ chức sinh hoạt chuyên môn trực tiếp và trực tuyến nhằm khắc phục khoảng cách địa lý sau sáp nhập, tạo phong trào tự học, tự bồi dưỡng thực chất, hiệu quả.")
    add_p(doc, "3. Nghiêm túc chấp hành quy chế: Tham gia đầy đủ các buổi bồi dưỡng tập trung do cấp trên triệu tập; hoàn thành đúng hạn các bài kiểm tra, bài thu hoạch và lưu trữ minh chứng khoa học phục vụ công tác đánh giá, xếp loại cuối năm.")

    add_p(doc, "", indent=False, space_before=4, space_after=4)

    # Khung chữ ký (Bám sát Table 3 mẫu PHT: Bùi Ngọc Nam | Hoàng Tấn Thiên)
    tbl_sig = doc.add_table(rows=1, cols=2)
    tbl_sig.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl_sig.autofit = False
    set_table_no_borders(tbl_sig)

    sc_l, sc_r = tbl_sig.rows[0].cells
    sc_l.width = Inches(3.4)
    sc_r.width = Inches(3.4)

    sp_l = sc_l.paragraphs[0]
    sp_l.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sp_l.paragraph_format.line_spacing = 1.15
    r = sp_l.add_run("XÁC NHẬN CỦA HIỆU TRƯỞNG\n\n\n\n\n\n")
    r.font.name = "Times New Roman"; r.font.size = Pt(12); r.bold = True
    r = sp_l.add_run("Bùi Ngọc Nam")
    r.font.name = "Times New Roman"; r.font.size = Pt(12); r.bold = True

    sp_r = sc_r.paragraphs[0]
    sp_r.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sp_r.paragraph_format.line_spacing = 1.15
    r = sp_r.add_run("NGƯỜI LẬP KẾ HOẠCH\n\n\n\n\n\n")
    r.font.name = "Times New Roman"; r.font.size = Pt(12); r.bold = True
    r = sp_r.add_run("Hoàng Tấn Thiên")
    r.font.name = "Times New Roman"; r.font.size = Pt(12); r.bold = True

    remove_all_tables_first_line_indent(doc)

    out_dir = Path("TROLYTHIEN/8_TAO_BAO_CAO/Ket_qua/30.11")
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "Ke_Hoach_BDTX_Ca_Nhan_Hoang_Tan_Thien_2026_2027.docx"
    doc.save(str(out_path))
    print(f"Đã xuất thành công (theo mẫu PHT): {out_path}")


if __name__ == "__main__":
    build_ke_hoach_ca_nhan()
