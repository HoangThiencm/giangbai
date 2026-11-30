# -*- coding: utf-8 -*-
p = r'TROLYTHIEN\TEMP\build_chuyen_de_supham.py'
s = open(p, encoding='utf-8').read()

repls = [
    (' (assets/index.html)', ''),
    (' (1_phong_thi_nghiem_doi_xung.html)', ''),
    (' (2_tro_choi_phan_hoa_doi_xung.html)', ''),
    (' (3_ban_ve_guong_stem.html)', ''),
    (' (4_phuc_dung_ban_ve_ai.html)', ''),
    (' (Bai_Giang_Tuong_Tac_Tinh_Doi_Xung_Toan6.html)', ''),
    (' trong 4_phuc_dung_ban_ve_ai.html)', ')'),
    (' trên 3_ban_ve_guong_stem.html', ''),
    ('Mô phỏng 1_phong_thi_nghiem_doi_xung.html', 'Phòng thí nghiệm Gấp 3D & Quay 180°'),
    ('2_tro_choi_phan_hoa + 4_phuc_dung (20 bài)', 'Đấu trường 2 chế độ + Phục dựng 20 bài'),
    ('3_ban_ve_guong_stem.html + Bài giảng All-in-One 5 tab + QR nội bộ rutgon.html.', 'Bàn vẽ Gương STEM + Bài giảng All-in-One 5 tab + Hệ thống mã QR nội bộ.'),
    ('trong công cụ "\n        "4_phuc_dung_ban_ve_ai.html (và bản canvas_phuc_dung_doi_xung_toan6.html chạy trên Gemini Canvas).', 'trong công cụ "\n        "Phục dựng Bản vẽ Đối xứng (kèm phiên bản chạy trực tiếp trên Gemini Canvas không cần khóa API).'),
    (' (rutgon.html)', ''),
    (' + Mã QR rutgon.html.', ' + Mã QR tự luyện.'),
    (' (lưu trong thư mục ChuyenDe_Toan6_CoBinh_HoanThien)', ' (triển khai trực tuyến tại https://www.hoangthiencm.id.vn/doixung6/)'),
    ('"1", "Bai_Giang_Tuong_Tac_Tinh_Doi_Xung_Toan6.html"', '"1", "Bài giảng tương tác All-in-One (5 tab)"'),
    ('"2", "assets/index.html"', '"2", "Cổng tổng hợp Hệ sinh thái 04 Web App"'),
    ('"3", "assets/1_phong_thi_nghiem_doi_xung.html"', '"3", "Phòng Thí Nghiệm Gấp 3D & Quay 180°"'),
    ('"4", "assets/2_tro_choi_phan_hoa_doi_xung.html"', '"4", "Đấu Trường Thao Tác Đối Xứng (2 chế độ)"'),
    ('"5", "assets/4_phuc_dung_ban_ve_ai.html &\\ncanvas_phuc_dung_doi_xung_toan6.html"', '"5", "Phục Dựng Bản Vẽ Đối Xứng (20 bài trục & tâm ĐX)"'),
    ('"6", "assets/3_ban_ve_guong_stem.html"', '"6", "Bàn Vẽ Gương Đối Xứng STEM (6 chế độ)"'),
    ('"Tên tệp học liệu"', '"Tên học liệu mô phỏng"'),
    ('tôi nhận thấy', 'nhóm tác giả nhận thấy'),
    ('tôi lựa chọn nghiên cứu', 'nhóm tác giả lựa chọn nghiên cứu'),
    ('tôi chủ yếu dùng', 'chúng tôi chủ yếu dùng'),
    ('tôi thiết kế một mạch sư phạm', 'nhóm tác giả thiết kế một mạch sư phạm'),
    ('tôi thống nhất dùng', 'chúng tôi thống nhất dùng'),
    ('tôi mời một em', 'giáo viên mời một em'),
    ('Tôi đặt câu hỏi:', 'Giáo viên đặt câu hỏi:'),
    ('tôi giữ nguyên Hình bình hành', 'giáo viên giữ nguyên Hình bình hành'),
    ('Tôi sử dụng 02 trò chơi', 'Nhóm tác giả sử dụng 02 trò chơi'),
    ('tôi áp dụng luật', 'giáo viên áp dụng luật'),
    ('tôi giao nhiệm vụ', 'giáo viên giao nhiệm vụ'),
    ('tôi tích hợp trọn bộ', 'nhóm tác giả tích hợp trọn bộ'),
    ('Triển khai đồng bộ 04 giải pháp trong học kì II năm học 2025 – 2026', 'Trên cơ sở dữ liệu thực nghiệm đối chứng năm học 2025 – 2026 làm nền tảng và tiếp tục hoàn thiện, mở rộng áp dụng đồng bộ 04 giải pháp trong năm học 2026 – 2027'),
    ('năm học 2025 – 2026 trên 112 học sinh', 'năm học 2025 – 2026 trên 112 học sinh (làm cơ sở thực tiễn xây dựng và nâng cấp chuyên đề năm học 2026 – 2027)'),
    ('format_run(ps.add_run("TÁC GIẢ\\n"), size=13, bold=True)\n    format_run(ps.add_run("(Ký và ghi rõ họ tên)\\n\\n\\n\\n"), size=11.5, italic=True)\n    format_run(ps.add_run("Lê Thị Bình"), size=13, bold=True)', 'format_run(ps.add_run("NHÓM TÁC GIẢ\\n"), size=13, bold=True)\n    format_run(ps.add_run("(Ký và ghi rõ họ tên)\\n\\n\\n"), size=11.5, italic=True)\n    format_run(ps.add_run("1. Hoàng Tấn Thiên\\n2. Trần Sáng\\n3. Lê Thị Bình"), size=13, bold=True)'),
]
for a, b in repls:
    s = s.replace(a, b)
open(p, 'w', encoding='utf-8').write(s)
print('Patched OK')
