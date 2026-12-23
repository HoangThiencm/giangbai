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
- [2026-12-23] [Văn bản NĐ 30 / Trợ lý Thiên]: Đường kẻ tiêu ngữ hay bị dùng ký tự `────`/underline hoặc kẻ dài hơn chữ `Độc lập - Tự do - Hạnh phúc`, và cỡ chữ trong bảng hay hạ xuống 11pt -> Bắt buộc dùng đường kẻ nét liền `w:pBdr` (`0.75pt`, `sz="6"`, đoạn rỗng `3pt`): ô trái 70 mm dùng `left=right=26 mm` (dài 18 mm = 1/3 dòng chữ), ô phải 95 mm dùng `left=right=22.8 mm` (dài 49 mm vừa khít hết dòng `Độc lập - Tự do - Hạnh phúc`); đồng nhất cỡ chữ **13pt** toàn văn bản kể cả trong bảng biểu.
- [2026-12-23] [Đầu ra Báo cáo / Trợ lý Thiên]: Xuất `.tex` và `.md` song song gây rối và lỗi khi dịch -> Đã bỏ chức năng xuất `.tex` khỏi menu `/thien`; các báo cáo/kế hoạch hành chính **chỉ xuất thuần Word `.docx`**, không tạo kèm `.md` hay `.tex`.
