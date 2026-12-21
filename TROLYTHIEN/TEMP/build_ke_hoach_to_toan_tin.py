# -*- coding: utf-8 -*-
"""
Tạo Kế hoạch Bồi dưỡng thường xuyên Tổ Toán - Tin học năm học 2026-2027
Trường THCS Trần Phú - Tổ trưởng: Hoàng Tấn Thiên.
Bám sát 100% cấu trúc, bảng biểu và văn phong mẫu của Thầy Phó Hiệu trưởng (Nguyễn Ngọc Nam),
kết hợp bổ sung Thuận lợi/Khó khăn sau sáp nhập Cơ sở 1 & Cơ sở 2 và danh sách 09 GV trong tổ.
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


def build_ke_hoach_to_toan_tin():
    doc = create_base_document()
    setup_native_header_footer(
        doc,
        header_right_text="Tổ Toán – Tin học",
        footer_left_text="Kế hoạch BDTX Tổ Toán – Tin"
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

    p10 = c10.paragraphs[0]
    p10.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p10.paragraph_format.space_before = Pt(2)
    p10.paragraph_format.space_after = Pt(0)
    r = p10.add_run("Số:      /KH-TO.TT")
    r.font.name = "Times New Roman"; r.font.size = Pt(11.5); r.italic = True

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
    add_p(doc, "Bồi dưỡng thường xuyên Tổ Toán – Tin học năm học 2026 - 2027", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=0, space_after=2, indent=False, size=13)
    add_p(doc, "(và báo cáo kết quả bồi dưỡng thường xuyên trên hệ thống TEMIS)", italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=0, space_after=8, indent=False, size=12.5)

    # 3. Thông tin chung của Tổ
    add_p(doc, "- Tên tổ chuyên môn: Tổ Toán – Tin học", space_before=1, space_after=1)
    add_p(doc, "- Tổ trưởng phụ trách: Hoàng Tấn Thiên", space_before=1, space_after=1)
    add_p(doc, "- Tổng số giáo viên tham gia BDTX: 09 giáo viên (100% đạt chuẩn trình độ Đại học trở lên; giảng dạy tại cả Cơ sở 1 và Cơ sở 2).", space_before=1, space_after=1)
    add_p(doc, "- Đơn vị công tác: Trường THCS Trần Phú, xã Xuân Đông, thành phố Đồng Nai.", space_before=1, space_after=6)

    # I. CĂN CỨ XÂY DỰNG KẾ HOẠCH
    add_heading_1(doc, "I. CĂN CỨ XÂY DỰNG KẾ HOẠCH")
    add_can_cu(doc, [
        "Căn cứ Thông tư số 17/2019/TT-BGDĐT ngày 01 tháng 11 năm 2019 của Bộ trưởng Bộ Giáo dục và Đào tạo về việc ban hành Chương trình bồi dưỡng thường xuyên giáo viên cơ sở giáo dục phổ thông;",
        "Căn cứ Thông tư số 19/2019/TT-BGDĐT ngày 12 tháng 11 năm 2019 của Bộ trưởng Bộ Giáo dục và Đào tạo về ban hành Quy chế bồi dưỡng thường xuyên cán bộ quản lý, giáo viên cơ sở giáo dục mầm non, cơ sở giáo dục phổ thông và giáo viên trung tâm giáo dục thường xuyên; Thông tư số 17/2022/TT-BGDĐT ngày 05 tháng 12 năm 2022 của Bộ trưởng Bộ Giáo dục và Đào tạo sửa đổi, bổ sung một số điều của Quy chế bồi dưỡng thường xuyên ban hành kèm theo Thông tư số 19/2019/TT-BGDĐT;",
        "Căn cứ Kế hoạch số 6931/KH-SGDĐT ngày 31 tháng 10 năm 2026 của Sở Giáo dục và Đào tạo thành phố Đồng Nai về việc Tổ chức bồi dưỡng thường xuyên cho cán bộ quản lý, giáo viên các cơ sở giáo dục mầm non, phổ thông, giáo dục nghề nghiệp - giáo dục thường xuyên và báo cáo kết quả bồi dưỡng thường xuyên trên hệ thống TEMIS năm học 2026 - 2027;",
        "Căn cứ Kế hoạch số 154/KH-THCS.TP ngày 25 tháng 11 năm 2026 của Trường THCS Trần Phú về việc Tổ chức bồi dưỡng thường xuyên cho cán bộ quản lý, giáo viên và báo cáo kết quả bồi dưỡng thường xuyên trên hệ thống TEMIS năm học 2026 - 2027;",
        "Căn cứ kết quả đánh giá Chuẩn nghề nghiệp giáo viên năm học 2025 - 2026 và yêu cầu thực tiễn công tác giảng dạy, sinh hoạt chuyên môn của Tổ Toán – Tin học tại Trường THCS Trần Phú."
    ])

    # II. ĐẶC ĐIỂM TÌNH HÌNH ĐỘI NGŨ CỦA TỔ (THUẬN LỢI, KHÓ KHĂN)
    add_heading_1(doc, "II. ĐẶC ĐIỂM TÌNH HÌNH ĐỘI NGŨ TỔ TOÁN – TIN HỌC")
    add_p(doc, "1. Danh sách đội ngũ giáo viên Tổ Toán – Tin học tham gia BDTX năm học 2026 - 2027 (09 giáo viên):", bold=True)

    tbl_ds = doc.add_table(rows=10, cols=5)
    tbl_ds.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl_ds.autofit = False
    format_table_borders_closed(tbl_ds)
    headers_ds = ["STT", "Họ và tên giáo viên", "Môn giảng dạy / Phân công", "Trình độ chuyên môn", "Chức vụ / Nhiệm vụ"]
    widths_ds = [Inches(0.45), Inches(1.75), Inches(2.1), Inches(1.3), Inches(1.2)]

    for i, text in enumerate(headers_ds):
        cell = tbl_ds.rows[0].cells[i]
        cell.width = widths_ds[i]
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(cell, "F2F2F2")
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(text)
        r.font.name = "Times New Roman"; r.font.size = Pt(11); r.bold = True

    data_ds = [
        ["1", "Hoàng Tấn Thiên", "Toán 6, Toán 9", "ĐHSP Toán – CN Tin", "Tổ trưởng chuyên môn"],
        ["2", "Hồ Đăng Danh", "Toán 6, Toán 9", "ĐHSP Toán", "Giáo viên"],
        ["3", "Dương Quang Tùng", "Tin học 6, 7, 8, 9", "ĐHSP Tin học", "GV – Hỗ trợ CNTT"],
        ["4", "Hoàng Xuân Ánh", "Toán 7, HĐTN 6", "ĐHSP Toán", "Giáo viên"],
        ["5", "Lê Thị Bình", "Toán 7, Toán 8, HĐTN 7", "ĐHSP Toán", "GV – Thư ký tổ"],
        ["6", "Nguyễn Thị Thảo", "Toán 6, Toán 7", "ĐHSP Toán", "Giáo viên"],
        ["7", "Nguyễn Văn Tính", "HĐTN 6, HĐTN 7", "ĐHSP Toán", "Giáo viên"],
        ["8", "Trần Long Hải", "Toán 8", "ĐHSP Toán", "Giáo viên"],
        ["9", "Trần Sáng", "Toán 6, Toán 9, Phụ đạo 8, 9", "ĐHSP Toán", "Giáo viên"]
    ]

    for r_idx, r_data in enumerate(data_ds, start=1):
        for c_idx, val in enumerate(r_data):
            cell = tbl_ds.rows[r_idx].cells[c_idx]
            cell.width = widths_ds[c_idx]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_idx in [0, 3, 4] else WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(val)
            r.font.name = "Times New Roman"; r.font.size = Pt(10.5)

    add_heading_2(doc, "2. Thuận lợi")
    add_p(doc, "- Tập thể Tổ Toán – Tin học luôn nhận được sự quan tâm chỉ đạo sát sao của Chi bộ, Ban Giám hiệu nhà trường; nội bộ tổ đoàn kết, thống nhất, 100% giáo viên đạt chuẩn trình độ đào tạo và có ý thức tự học, tự bồi dưỡng cao.")
    add_p(doc, "- Sau khi sáp nhập Trường THCS Trần Phú (gồm Cơ sở 1 và Cơ sở 2), quy mô đội ngũ giáo viên bộ môn Toán – Tin học được mở rộng, quy tụ nhiều giáo viên giàu kinh nghiệm giảng dạy từ cả hai cơ sở; tạo nguồn lực phong phú để tổ chức sinh hoạt chuyên môn theo nghiên cứu bài học (NCBH), xây dựng kho học liệu dùng chung và hỗ trợ đồng nghiệp nâng cao tay nghề.")
    add_p(doc, "- Cơ sở vật chất, phòng máy Tin học và hạ tầng mạng Internet tại cả Cơ sở 1 và Cơ sở 2 từng bước được đầu tư đồng bộ, đáp ứng tốt nhu cầu khai thác kho học liệu số trên hệ thống TEMIS và ứng dụng Trí tuệ nhân tạo (AI) vào giảng dạy.")

    add_heading_2(doc, "3. Khó khăn")
    add_p(doc, "- Do đặc thù sau sáp nhập, nhà trường tổ chức giảng dạy đồng thời tại hai điểm trường (Cơ sở 1 và Cơ sở 2) có khoảng cách địa lý nhất định, gây khó khăn trong việc di chuyển của giáo viên dạy liên cơ sở, cũng như việc sắp xếp lịch họp tổ, dự giờ, thao giảng và tổ chức các buổi bồi dưỡng tập trung của toàn tổ.")
    add_p(doc, "- Trong giai đoạn đầu sau sáp nhập, vẫn còn sự khác biệt nhất định về điều kiện trang thiết bị dạy học, mặt bằng chất lượng học sinh và thói quen trình bày hồ sơ chuyên môn giữa Cơ sở 1 và Cơ sở 2; đòi hỏi tổ phải tăng cường hướng dẫn, kiểm tra, đối soát để đồng bộ hóa 100% Kế hoạch bài dạy (chuẩn 5512, tích hợp NLS và AI) và quy trình cập nhật minh chứng trên hệ thống TEMIS.")
    add_p(doc, "- Một số giáo viên đảm nhận khối lượng tiết dạy lớn, kiêm nhiệm nhiều phân môn nên quỹ thời gian dành cho việc tự nghiên cứu chuyên sâu các mô đun bồi dưỡng thường xuyên còn gặp nhiều áp lực.")

    # III. MỤC TIÊU BỒI DƯỠNG (Bám sát 3 ý mẫu PHT)
    add_heading_1(doc, "III. MỤC TIÊU BỒI DƯỠNG")
    add_p(doc, "1. Đảm bảo 100% giáo viên Tổ Toán – Tin học cập nhật kịp thời các chủ trương, chính sách mới của ngành Giáo dục năm học 2026 - 2027, nâng cao phẩm chất đạo đức nhà giáo và năng lực ngoại ngữ đáp ứng yêu cầu đổi mới Chương trình Giáo dục phổ thông 2018 ở giai đoạn chiều sâu.")
    add_p(doc, "2. Nâng cao năng lực xây dựng kế hoạch dạy học và giáo dục theo hướng phát triển phẩm chất, năng lực học sinh; chuẩn hóa hồ sơ chuyên môn (KHBD chuẩn 5512 tích hợp NLS và AI), đổi mới kiểm tra đánh giá và đẩy mạnh ứng dụng CNTT, giáo dục STEM đồng bộ tại cả Cơ sở 1 và Cơ sở 2.")
    add_p(doc, "3. Phát triển năng lực tự học, tự bồi dưỡng của 100% thành viên trong tổ; hoàn thành đầy đủ 120 tiết BDTX/giáo viên, hoàn thành 100% việc đăng ký nhu cầu, cập nhật minh chứng Chuẩn nghề nghiệp và báo cáo kết quả trên hệ thống TEMIS đúng thời hạn quy định.")

    # IV. NỘI DUNG, THỜI LƯỢNG VÀ HÌNH THỨC BỒI DƯỠNG (Bám sát Table 1 mẫu PHT)
    add_heading_1(doc, "IV. NỘI DUNG, THỜI LƯỢNG VÀ HÌNH THỨC BỒI DƯỠNG")
    add_p(doc, "Tổng thời lượng thực hiện trong năm học 2026 - 2027 là 120 tiết/giáo viên, phân bổ đều cho 03 chương trình bồi dưỡng theo quy định, cụ thể như sau:")

    tbl1 = doc.add_table(rows=5, cols=6)
    tbl1.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl1.autofit = False
    format_table_borders_closed(tbl1)

    headers1 = ["TT", "Chương trình bồi dưỡng", "Nội dung / Mô đun triển khai trong Tổ", "Thời lượng", "Hình thức tổ chức", "Thời gian thực hiện"]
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
            "Thực hiện theo các chuyên đề hướng dẫn của Bộ GD&ĐT và Sở GD&ĐT triển khai trên hệ thống TEMIS (tập huấn chuyển đổi số, tích hợp NLS/AI vào KHBD Toán – Tin học, giáo dục STEM, đổi mới kiểm tra đánh giá theo GDPT 2018).",
            "40 tiết",
            "Tập trung, bán tập trung và học trực tuyến qua hệ thống TEMIS",
            "Tháng 11/2026 - Tháng 04/2027"
        ],
        [
            "2",
            "Chương trình bồi dưỡng 02\n(Phát triển giáo dục phổ thông của địa phương)",
            "100% giáo viên trong tổ thực hiện bắt buộc theo Mục 2.2b Kế hoạch số 6931/KH-SGDĐT:\n- Mô đun GVPT 01: Nâng cao phẩm chất đạo đức nhà giáo trong bối cảnh hiện nay (20 tiết).\n- Mô đun GVPT 14: Nâng cao năng lực sử dụng ngoại ngữ hoặc tiếng dân tộc đối với giáo viên trong các cơ sở GDPT (20 tiết).",
            "40 tiết",
            "Tập trung kết hợp tự học trên TEMIS và sinh hoạt chuyên đề tại tổ",
            "Tháng 12/2026 - Tháng 04/2027"
        ],
        [
            "3",
            "Chương trình bồi dưỡng 03\n(Phát triển năng lực nghề nghiệp theo vị trí việc làm - Tự chọn trên TEMIS)",
            "Mỗi giáo viên tự chọn đăng ký trên TEMIS tối thiểu 40 tiết từ các mô đun định hướng phù hợp đặc thù Toán – Tin:\n- GVPT 03: Phát triển chuyên môn của bản thân (40 tiết).\n- GVPT 04: Xây dựng kế hoạch dạy học và giáo dục phát triển PC, NL học sinh (40 tiết).\n- GVPT 05: Sử dụng PPDH và GD phát triển PC, NL học sinh (40 tiết).\n- GVPT 06: Kiểm tra, đánh giá học sinh theo hướng phát triển PC, NL (40 tiết).\n- GVPT 15: Ứng dụng CNTT, thiết bị công nghệ trong dạy học (40 tiết).",
            "40 tiết\n(Quy đổi đủ định mức Chương trình 03)",
            "Tự học qua kho học liệu số trên hệ thống TEMIS kết hợp sinh hoạt chuyên môn tổ",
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

    merged_cell = tbl1.rows[4].cells[0].merge(tbl1.rows[4].cells[2])
    merged_cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    p_tot = merged_cell.paragraphs[0]
    p_tot.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_tot = p_tot.add_run("TỔNG CỘNG THỜI LƯỢNG BỒI DƯỠNG BẮT BUỘC / GIÁO VIÊN")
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

    headers2 = ["Thời gian", "Nội dung công việc cụ thể của Tổ chuyên môn", "Sản phẩm / Minh chứng"]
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
            "- Triển khai Kế hoạch số 6931/KH-SGDĐT và Kế hoạch số 154/KH-THCS.TP tới 100% giáo viên trong tổ.\n- Đôn đốc 09/09 giáo viên đăng ký nhu cầu bồi dưỡng Chương trình 02 và Chương trình 03 trên hệ thống TEMIS (hoàn thành trước ngày 01/12/2026).\n- Thu, rà soát Kế hoạch BDTX cá nhân của 09 giáo viên và nộp về Chuyên môn nhà trường cùng Kế hoạch Tổ (hoàn thành trước ngày 04/12/2026).",
            "- Kế hoạch BDTX Tổ Toán – Tin học.\n- 09/09 bản Kế hoạch BDTX cá nhân.\n- Dữ liệu đăng ký trên TEMIS đạt 100%."
        ],
        [
            "Tháng 12/2026",
            "- Hướng dẫn và kiểm tra 100% giáo viên trong tổ hoàn thành việc nhập kết quả tự đánh giá và tải minh chứng Chuẩn nghề nghiệp năm học 2025 - 2026 lên hệ thống TEMIS (trước ngày 15/12/2026).\n- Tổ chức triển khai tự học các mô đun GVPT 01, GVPT 14 và các mô đun tự chọn trên kho học liệu số TEMIS.",
            "- 09/09 hồ sơ đánh giá Chuẩn nghề nghiệp hoàn tất minh chứng trên TEMIS."
        ],
        [
            "Tháng 01 - 02/2027",
            "- Cử giáo viên tham gia đầy đủ các lớp tập huấn, bồi dưỡng của Chương trình 01 và Chương trình 02 do cấp trên tổ chức.\n- Tổ chức sinh hoạt chuyên môn theo NCBH và chuyên đề ứng dụng AI, công nghệ số trong dạy học Toán – Tin học liên thông giữa Cơ sở 1 và Cơ sở 2; đồng bộ hóa KHBD chuẩn 5512 tích hợp NLS/AI.",
            "- Biên bản sinh hoạt chuyên môn theo NCBH, bài báo cáo chuyên đề.\n- Kho học liệu số dùng chung toàn tổ."
        ],
        [
            "Tháng 03 - 04/2027",
            "- Kiểm tra tiến độ tự học (lý thuyết và thực hành) của 09/09 giáo viên trên hệ thống TEMIS.\n- Đôn đốc giáo viên hoàn thành đầy đủ các bài kiểm tra trắc nghiệm trực tuyến, bài tập nghiên cứu và bài thu hoạch cuối khóa cho từng chương trình bồi dưỡng (trước ngày 30/04/2027).",
            "- Kết quả hoàn thành khóa học của 09/09 GV trên TEMIS.\n- Bài thu hoạch đạt từ 5,0 điểm trở lên."
        ],
        [
            "Tháng 05/2027",
            "- Tổ chức họp tổ đánh giá, đối chiếu minh chứng và xếp loại kết quả BDTX năm học 2026 - 2027 của từng giáo viên.\n- Lập Biên bản tổng hợp kết quả đề nghị Hội đồng đánh giá nhà trường và Hiệu trưởng công nhận hoàn thành kế hoạch BDTX; hoàn thiện báo cáo TEMIS.",
            "- Biên bản đánh giá, xếp loại BDTX của Tổ.\n- 100% giáo viên được công nhận Hoàn thành / Hoàn thành tốt kế hoạch BDTX."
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

    # VI. GIẢI PHÁP VÀ TỔ CHỨC THỰC HIỆN (Bám sát phong cách mẫu PHT)
    add_heading_1(doc, "VI. GIẢI PHÁP VÀ TỔ CHỨC THỰC HIỆN")
    add_p(doc, "1. Đổi mới hình thức sinh hoạt và điều phối chuyên môn liên cơ sở: Kết hợp linh hoạt giữa sinh hoạt chuyên môn trực tiếp luân phiên tại Cơ sở 1, Cơ sở 2 với họp trực tuyến và trao đổi học liệu qua nhóm số của tổ nhằm khắc phục khó khăn về khoảng cách địa lý sau sáp nhập; gắn nội dung BDTX trực tiếp với việc giải quyết các nhiệm vụ trọng tâm (đồng bộ KHBD 5512 tích hợp NLS/AI, ra đề kiểm tra chuẩn GDPT 2018, tổ chức bài học STEM).")
    add_p(doc, "2. Phát huy vai trò nòng cốt và hỗ trợ kỹ thuật tại chỗ: Tổ trưởng (Thầy Hoàng Tấn Thiên) trực tiếp theo dõi, đôn đốc tiến độ; Thư ký tổ (Cô Lê Thị Bình) quản lý hồ sơ, tổng hợp báo cáo; giáo viên Tin học (Thầy Dương Quang Tùng) phụ trách hỗ trợ kỹ thuật đăng nhập, khai thác kho học liệu số và cập nhật minh chứng trên hệ thống TEMIS cho toàn thể thành viên trong tổ.")
    add_p(doc, "3. Nghiêm túc chấp hành quy chế và đánh giá thực chất: Yêu cầu 100% giáo viên trong tổ tham gia đầy đủ các buổi tập huấn, hoàn thành đúng hạn các mốc thời gian trên TEMIS; đánh giá kết quả BDTX khách quan, minh bạch gắn với chất lượng giờ dạy thực tế và lưu trữ đầy đủ minh chứng theo quy định.")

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
    r = sp_r.add_run("TỔ TRƯỞNG CHUYÊN MÔN\n\n\n\n\n\n")
    r.font.name = "Times New Roman"; r.font.size = Pt(12); r.bold = True
    r = sp_r.add_run("Hoàng Tấn Thiên")
    r.font.name = "Times New Roman"; r.font.size = Pt(12); r.bold = True

    remove_all_tables_first_line_indent(doc)

    out_dir = Path("TROLYTHIEN/8_TAO_BAO_CAO/Ket_qua/30.11")
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "Ke_Hoach_BDTX_To_Toan_Tin_2026_2027.docx"
    doc.save(str(out_path))
    print(f"Đã xuất thành công (theo mẫu PHT): {out_path}")


if __name__ == "__main__":
    build_ke_hoach_to_toan_tin()
