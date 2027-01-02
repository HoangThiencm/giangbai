# Sổ lỗi lặp

Những khuôn trợ lý hay rơi vào **khi đang cố sửa giọng AI**. `soat.py` tự dò phần lớn; phần còn lại dò bằng mắt sau khi viết. Sổ này để mở: gặp khuôn mới thì thêm.

**Nguyên tắc.** Mỗi cách chữa dùng một lần trong bài. Câu ngắn, câu hỏi, câu đảo, từ khẩu ngữ: lần đầu là linh hoạt, lần thứ ba thành khung mới. Hình dạng câu do nội dung quyết định.

## Khi thấy một lỗi lặp, hoặc người dùng chỉ vào một câu

1. **Gọi tên khuôn**, đừng chỉ sửa câu đó.
2. **Tìm mọi chỗ cùng khuôn**, kể cả chỗ người dùng chưa chỉ.
3. **Sửa từng chỗ theo nội dung của nó:** chỗ nhập vào câu sau, chỗ bỏ hẳn, chỗ đổi thứ tự.
4. **Dò lại** xem cách sửa có đẻ ra khuôn khác không. Tối đa 3 vòng.
5. **Ghi lại** để lần sau không mắc: áp dụng ngay cho các bài sau trong cuộc trò chuyện; có bộ nhớ hoặc Project thì xin phép ghi vào hồ sơ giọng (`ho-so-giong.md`); không có thì đưa người dùng dòng ghi để dán lại. Skill đã cài không tự sửa được file của nó, nên đừng nói "đã học" khi chưa lưu ở đâu.

Mẫu ghi: `Khuôn: … | Ví dụ: "…" | Tránh bằng: …`

## Các khuôn đã gặp

| Khuôn | Ví dụ | Hướng xử lý |
|---|---|---|
| **Câu nhãn mở đoạn** (I13) | "Cái được là thời gian." / "Kinh phí thì hạn hẹp." / "Cản gần nhất là 58,5." | Vào thẳng chuyện, để đề mục nằm lẫn trong câu có thông tin. |
| **Câu chuyển ý cụt** | "Nên mình chờ." / "Vậy là đủ." | Nhập vào câu nói chờ cái gì, đủ cho việc gì. |
| **Tách câu cho dễ đọc** | Một câu dài chẻ thành ba câu ngang nhau | Giữ câu dài khi các ý dính nhau; nối bằng vì, nên, mà (`noi-y.md`). |
| **Cắt cụt cho hết dấu hiệu** | Bài 300 chữ còn 90 | Giữ 75–120% độ dài. Bản gốc rỗng thì nói với người dùng là rỗng. |
| **Thân mật ngoài vỏ** (I9) | "thì khỏi", "đợi đã" rải đều; mà, rồi, hẳn dày đặc | Hỏi thái độ thật của người viết. Từ nào bỏ đi mà ý vẫn liền thì bỏ. |
| **Câu đầu dễ hiểu lầm** (E5) | "Facebook chửi thầy B vì…" | Điền dòng "Người lạ đọc câu đầu sẽ hiểu: …" bằng đúng chữ trong câu. Viết rõ ai trách ai, vì sao; chữ nặng đổi đi hoặc để sau, trong ngoặc kép. |
| **Nhận xét "nghe rất người"** | "đọc đến đây em phải dừng lại" ở bài của mọi học sinh | Câu hay trong skill là để học cách, chép lại thì thành sáo mới. Tìm phản ứng riêng của bài này. |
| **Kết bằng câu hỏi hai lựa chọn** | "Anh chị chọn A hay B?" ở mọi bài | Bản gốc có thì giữ một lần; soạn mới thì không bắt buộc. |
| **Mở bài nào cũng bằng mốc giờ** | "Sáng nay…", "Lúc 2h sáng nay…" ba bài liền | So với các bài trước (`soat.py … --truoc`) rồi chọn cửa vào khác. |
| **Chuỗi liệt kê ở mọi đoạn** | Đoạn nào cũng năm sáu số nối bằng dấu phẩy | Cho một phần số liệu làm lý do của câu khác. |
| **Bịa cho cụ thể** | Thêm "lần kiểm tra tháng trước", "hai em ngồi cuối" vào bài của người khác | Để `[cần bổ sung: …]`. Đây là lỗi nặng nhất: bài nghe thật hơn mà nói sai. |
