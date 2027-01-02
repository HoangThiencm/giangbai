# Nghiên cứu về giọng văn AI: điều dùng được cho việc sửa bài

Đọc khi người dùng hỏi căn cứ, hoặc khi sửa nhiều lần mà bài vẫn nghe như máy. Phần lớn nghiên cứu làm trên tiếng Anh; chỗ nào đã đo lại trên tiếng Việt thì xem `so-lieu-doi-chieu.md`.

| Nghiên cứu | Điều tìm thấy | Rút ra khi sửa |
|---|---|---|
| Reinhart và cộng sự, Đại học Carnegie Mellon, PNAS 2025 ([arXiv 2410.16107](https://arxiv.org/abs/2410.16107)) | Mô hình đã huấn luyện theo chỉ dẫn giữ lối viết nặng danh từ, dày thông tin, kể cả khi được bảo viết thân mật. | Ra lệnh "viết tự nhiên" không đủ. Phải bớt thông tin và đổi danh từ hóa về động từ. |
| "Catch Me If You Can?", EMNLP Findings 2025 ([arXiv 2509.14543](https://arxiv.org/abs/2509.14543)), hơn 400 tác giả | Có bài mẫu của tác giả thì bắt chước tốt hơn hẳn không có; thêm nhiều mẫu nữa chỉ lợi ít. Cho mô hình viết tiếp từ **đoạn mở đầu thật** của tác giả làm bài giống người viết hơn; khớp độ dài cũng giúp. Chọn mẫu theo *cùng chủ đề* lại kém đi. Blog, diễn đàn khó nhất. | Xin 2–5 bài mẫu là đủ. Xin một câu mở đầu do chính họ gõ. Viết dài bằng bài họ hay viết. |
| Baumler, Daumé và cộng sự, 2026 ([arXiv 2604.24444](https://arxiv.org/abs/2604.24444)), 81 người | Người thật sửa bản nháp của AI: họ thấy đã giống mình, nhưng đo thì vẫn gần văn AI hơn văn tự viết, và các bài giống nhau hơn. | Nháp của người, máy dọn thì tốt hơn nháp của máy, người dọn. Vì vậy hồ sơ giọng đứng ở bước 1 (`ho-so-giong.md`). |
| FAIDSet, 2025 ([arXiv 2505.14271](https://arxiv.org/abs/2505.14271)), khóa luận tiếng Việt và tiếng Anh | Có riêng nhóm "người viết, AI sửa". Skill dùng bộ này để đo vết AI để lại khi sửa bài người (`so-lieu-doi-chieu.md`). | Sửa xong phải soi lại bản của chính mình: đuôi phẩy, "đồng thời", "này", mất chữ "thì". |
| "Beyond AI Language", 2026 ([arXiv 2608.06589](https://arxiv.org/abs/2608.06589)) | Mỗi mô hình có thói quen riêng, và thói quen đổi theo đời mô hình. | Danh sách từ cấm sẽ lỗi thời. Đo lại định kỳ; dựa vào khung bài và vào chữ của người dùng. |

**Về ngữ pháp:** cách nhìn câu tiếng Việt theo đề – thuyết trong `noi-y.md` dựa vào Cao Xuân Hạo, *Tiếng Việt – Sơ thảo ngữ pháp chức năng* (1991). Phần số liệu đi kèm là đo riêng cho skill này.

**Chưa đủ căn cứ, đừng dựa vào:** các danh sách "từ của Claude" trên mạng, tuyên bố một dấu câu (gạch ngang dài) đủ để nhận ra AI, bảng so sánh do công ty bán công cụ "humanizer" công bố.

## Kết luận chung

Từ ngữ sửa được bằng quy tắc. Khung bài sửa được một phần. Còn **người viết đang nghĩ gì, đứng về phía nào, hôm trước đã nói gì** thì chỉ người viết mới có. Bài thiếu ba thứ đó sẽ luôn nghe như máy, dù mọi phép đo đều đạt.
