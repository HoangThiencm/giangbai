# HƯỚNG DẪN SỬ DỤNG — KHAI THỊ (NHÁNH 16)

## Thư mục làm việc
- **Kho ngữ liệu (`TROLYTHIEN/16_KHAI_THI/Dau_vao/`):** Lưu toàn bộ bản chuẩn `.md` của Thanh Quy, các bài khai thị đã biên tập và văn bản tác bạch đạo tràng.
- **Kết quả (`TROLYTHIEN/16_KHAI_THI/Ket_qua/[DD.MM]/`):** Lưu bài khai thị đã biên tập dạng `.docx` và ảnh thẻ trích dẫn.

## 3 tình huống sử dụng phổ biến
1. **Biên tập bài khai thị mới từ ghi âm:** Gửi file `.docx`/`.pdf` bản bóc tách ghi âm → Trợ lý Thiên tự sửa lỗi ASR, trau chuốt câu chữ, xuất `.docx` sạch (không dính header/footer trường học) và lưu thêm bản `.md` vào `Dau_vao/` để làm ngữ liệu lâu dài.
2. **Rút trích tạo ảnh thẻ khai thị:** Yêu cầu chọn đoạn hay từ kho ngữ liệu (hoặc dán đoạn chỉ định) + chọn tôn ảnh (`thai_at`, `hu_khong`, `a_di_da`) → gọi `python -m TROLYTHIEN.engine.khai_thi_kqt_engine` xuất ảnh ngay.
3. **Soạn bài khai thị / tác bạch mới:** Trợ lý Thiên tự đọc toàn bộ `TROLYTHIEN/16_KHAI_THI/Dau_vao/*.md` để viết đúng tôn chỉ, đúng danh xưng và đúng mạch tư tưởng của Đạo tràng Kim Quang Thừa.
