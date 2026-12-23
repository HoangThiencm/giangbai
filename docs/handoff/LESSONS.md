# LESSONS — Trí nhớ bài học & lỗi cần tránh

File lưu các quyết định quan trọng và bài học rút ra từ thực tế để các phiên sau (Antigravity IDE, Grok, ChatGPT, `agy` CLI) không lặp lại lỗi cũ.
**Nguyên tắc:** Ghi bài học mới vào đây (ngắn gọn 1–2 dòng/mục) thay vì nhồi thêm vào `AGENTS.md`.

## 1. Quy trình Code & Handoff
- Luôn giới hạn tối đa **2 vòng** sửa lỗi theo `VERIFY.md`; quá 2 vòng vẫn FAIL thì dừng báo User để tránh sửa loanh quanh.
- Mở đầu `IMPLEMENT.md` và `VERIFY.md` bằng 4 dòng bàn giao ngắn: *Đã làm gì · File đã sửa/tạo · Còn gì chưa xong · Bước tiếp theo cần kiểm tra gì trước.*

## 2. Trợ lý Sư phạm (`TROLYTHIEN`)
- Mọi công thức Toán/KHTN trong `.docx` bắt buộc dùng OMML (`m:oMath`), ký hiệu cung tròn dùng `m:acc` với `\u23DC` (cấm `⌒`), dấu ngoặc kép dùng `“` / `”` (cấm `"`).
- Bắt buộc chạy script kiểm định trực tiếp `word/document.xml` (Hard Gate) trước khi báo hoàn thành KHBD; không bao giờ giả vờ đã kiểm tra.

## 3. Nhật ký bài học mới
<!-- Thêm mục mới theo mẫu: - [YYYY-MM-DD] [Phạm vi]: Lỗi gặp phải -> Cách phòng tránh. -->
