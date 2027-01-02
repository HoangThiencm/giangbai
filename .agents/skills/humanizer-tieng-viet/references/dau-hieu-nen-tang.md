# Dấu hiệu theo nền tảng AI và dấu vết kỹ thuật

Đọc khi Chấm, Truy nguồn, hoặc khi bài có dấu hiệu rõ của một nền tảng. Nhóm H `soat.py` tự tìm. File này có hai nhóm:

- **Nhóm H – Dấu vết kỹ thuật (mạnh nhất):** thứ người viết thật gần như không bao giờ để lại. Thấy một lần là biết văn bản đi qua công cụ AI và chưa được rà.
- **Nhóm G – Thói quen theo nền tảng:** mỗi nhà làm AI có "tật" riêng. Dùng để sửa cho trúng và, ở chế độ **Truy nguồn**, để đoán nghiêng về nền tảng nào.

## Cảnh báo bắt buộc khi đoán nền tảng

- Đây là **xu hướng**, không phải dấu vân tay. Mỗi đời mô hình đổi thói quen; người dùng có thể ra lệnh cho AI đổi giọng; văn bản có thể đã qua nhiều công cụ hoặc đã được người sửa.
- Không bao giờ kết luận chắc chắn "bài này do ChatGPT viết" hay "người này dùng AI". Chỉ nói "**nghiêng về** kiểu văn của …, độ tin cậy thấp/vừa/cao", kèm các dấu hiệu làm căn cứ.
- Không dùng kết quả để buộc tội học sinh, nhân viên hay bất kỳ ai. Nếu người dùng định làm vậy, nói thẳng điều này.

---

## H. Dấu vết kỹ thuật (mạnh, sửa ngay)

### H1. Chỗ trống chưa điền
"[Tên của bạn]", "[Chèn số liệu]", "[Tên công ty]", "Kính gửi: [Người nhận]", "XX/XX/2026", "Ông/Bà ……".
Sửa: điền bằng thông tin người dùng cho, hoặc đổi thành `[cần bổ sung: …]` và báo người dùng. Không tự bịa.

### H2. Ký hiệu định dạng còn sót
Dấu `**` hai bên chữ, `##` đầu dòng, `---`, bảng kẻ bằng `|`, gạch đầu dòng `*` khi văn bản đã dán sang Word, Zalo, email.
Sửa: chuyển thành định dạng thật của nơi dùng (in đậm thật, đề mục Word) hoặc bỏ.

### H3. Dấu trích nguồn của công cụ
`[1]`, `[2][3]` không có danh mục nguồn; `【4†source】`; `citeturn0search1`; `:contentReference[oaicite:0]`; "(Nguồn: …)" trỏ tới trang không tồn tại.
Sửa: xóa ký hiệu; nếu cần nguồn thì ghi nguồn thật mà người dùng xác nhận.

### H4. Lời trợ lý lọt vào văn bản
"Dưới đây là bản …", "Bạn có thể điều chỉnh cho phù hợp", "Hy vọng mẫu này hữu ích", "Bạn có muốn mình viết thêm phần … không?", "Lưu ý: đây chỉ là mẫu tham khảo".
Sửa: xóa sạch khỏi thành phẩm.

### H5. Lời tự nhận là AI, mốc kiến thức
"Là một mô hình ngôn ngữ…", "Theo dữ liệu đến năm 2024…", "Tôi không thể truy cập thông tin thời gian thực".
Sửa: xóa; nếu câu chứa thông tin cần cập nhật thì đánh dấu `[cần kiểm tra số liệu mới]`.

### H6. Rác của mô hình suy luận và mô hình đa ngôn ngữ
Thẻ `<think>…</think>`, đoạn "Okay, the user wants…" bằng tiếng Anh ở đầu bài, chữ Hán hoặc chữ Nga lẫn giữa câu tiếng Việt (ví dụ "nâng cao 效率"), câu bị cắt ngang giữa chừng.
Sửa: xóa hoặc dịch đúng nghĩa; báo người dùng nếu mất ý.

### H7. Ngày tháng, tên chức danh, địa giới lỗi thời
Văn bản hành chính năm 2026 mà vẫn ghi "UBND huyện", "huyện …", "cấp huyện" như đang hoạt động (cấp huyện đã kết thúc hoạt động từ 01/7/2025); dẫn văn bản đã bị thay thế (ví dụ dẫn Hướng dẫn 36-HD/VPTW cho văn bản Đảng ban hành sau 27/5/2026); tên tỉnh cũ trước sắp xếp.
Sửa: không tự đổi tên địa danh hay căn cứ pháp lý. Đánh dấu `[cần kiểm tra: …]` và nói rõ vì sao. AI hay sinh lỗi này vì dữ liệu huấn luyện cũ.

---

## G. Thói quen theo nền tảng (vừa; dùng để sửa và để đoán)

Mỗi mục: dấu hiệu tiếng Việt thường gặp → cách sửa chính.

### G1. ChatGPT (OpenAI)
- Mở bằng lời khen hoặc đồng ý: "Chắc chắn rồi!", "Câu hỏi rất hay!", "Tuyệt vời!", "Dưới đây là…".
- Kết bằng lời mời làm tiếp: "Nếu bạn muốn, mình có thể…", "Bạn có muốn mình … không?".
- Xưng "mình – bạn" ngay cả khi viết văn bản công việc.
- Đề mục kèm emoji (📌 ✅ 👉 💡 🔥), gạch đầu dòng dày, in đậm nhãn đầu dòng.
- Phép phủ định song song dùng rất nhiều: "không chỉ… mà còn", "không phải X mà là Y" (A1).
- Dấu gạch ngang dài (—) dày đặc, rõ nhất khi viết tiếng Anh.
- Khối "Tóm lại:", "Gợi ý:", "Mẹo nhỏ:", "Lưu ý:" ở cuối.
- Tiếng Anh: *leverage, robust, enhance, underscore, crucial*; đuôi *, highlighting…*.
Sửa: bỏ lời mở và lời mời (H4/E1), bỏ emoji đề mục, viết lại A1; bài tiếng Anh thì thay bớt gạch dài.

### G2. Gemini (Google) và Google AI Overview
- Mở bằng một câu trả lời ngắn in đậm, rồi lập tức chuyển sang danh sách hoặc bảng.
- Rất nhiều bảng và danh sách đánh số; văn bản trông như tài liệu tra cứu.
- Giọng trang trọng, nặng định nghĩa: "X là một…", "Về cơ bản, …".
- Tính từ nhấn mạnh: "cực kỳ", "vô cùng", "hết sức quan trọng" (C2).
- Lời khuyến cáo chung: "Bạn nên tham khảo ý kiến chuyên gia", "Lưu ý quan trọng".
- AI Overview: đoạn tóm tắt dày, nhiều mệnh đề nối bằng dấu chấm phẩy, có ký hiệu liên kết nguồn.
Sửa: chuyển bảng/danh sách thành văn khi nội dung có mạch (D2), bỏ khuyến cáo chung, cắt tính từ nhấn.

### G3. Grok (xAI)
- Giọng "nói thẳng", hơi khiêu khích: "Nói thẳng nhé:", "Không vòng vo:", "Thành thật mà nói?" (A4).
- Đùa, mỉa, dùng tiếng lóng mạng và emoji 😏🚀💀 ngay cả trong nội dung nghiêm túc.
- Nhận định cực đoan để gây chú ý, "hot take", so sánh phóng đại.
- Ưa câu cụt kịch tính và câu kết kiểu "Đó là sự thật." (A2).
Sửa: hạ giọng theo bối cảnh, bỏ emoji và tiếng lóng trong văn bản công việc, giữ nhận định nhưng đưa căn cứ.

### G4. Claude (Anthropic)
- Rào đón và kể lại suy nghĩ: "Cần lưu ý rằng", "Nói vậy thì", "Thực ra", "Tùy thuộc vào…", "Có một vài điều cần cân nhắc".
- Đưa nhiều phương án, cân nhắc hai mặt kể cả khi người đọc chỉ cần một kết luận (F3).
- Câu dài, nhiều dấu phẩy, ngoặc đơn chú thích.
- Kết bằng một câu hỏi lại người dùng.
- Câu nhãn ngắn mở đoạn, câu chuyển ý cụt (I13); khi được nhờ "bớt giọng AI" thì hay cắt cụt bài.
- Đời mới: từ ngữ khá sạch, gần như không có dấu hiệu nhóm A, C; lộ ở khung bài (nhóm I trong `sua-sau.md`): đoạn cùng khuôn, câu chốt gọn cuối đoạn, hai vế cân nhau, ví dụ không của ai.
Sửa: dùng Sửa sâu, không vá từng từ; chốt kết luận trước, cắt rào đón thừa (B5), bỏ câu hỏi cuối trong văn bản thành phẩm.

### G5. Microsoft Copilot
- Giọng văn phòng, khuôn mẫu Office: "Kính gửi Quý vị", "Trân trọng cảm ơn sự quan tâm".
- Trích nguồn kiểu số [1] [2] kèm danh sách liên kết (H3).
- Gợi ý câu hỏi tiếp theo ở cuối.
Sửa: bỏ dấu trích, cá nhân hóa lời chào theo người nhận thật.

### G6. DeepSeek, Qwen và các mô hình gốc Trung Quốc
- Từ Hán Việt dày và cấu trúc dịch từ tiếng Trung: "tiến hành", "triển khai thực hiện", "nâng cao hiệu suất", "ở phương diện", "tầng diện", "hệ thống hóa", "toàn diện hóa".
- Khung "Thứ nhất… Thứ hai… Thứ ba… Tổng kết lại…" dài và đều.
- Có thể lẫn chữ Hán, thẻ `<think>` (H6).
- Giọng tuyên truyền chung chung, nhiều khẩu hiệu.
Sửa: thay từ Hán Việt kêu (C12), bỏ khung đánh số khi không cần, xóa rác H6.

### G7. Meta AI, các chatbot trong ứng dụng nhắn tin
- Ngắn, hồ hởi, nhiều chấm than và emoji, lời chúc "Chúc bạn một ngày tốt lành! 😊".
Sửa: bỏ lời chúc và emoji khi văn bản không phải tin nhắn thân mật.

### G8. Perplexity và các công cụ tìm kiếm AI
- Mở bằng "Theo các nguồn tin…", chú thích số liên tục, đoạn "Tóm tắt" và "Các điểm chính".
- Ghép câu từ nhiều nguồn, giọng không thống nhất giữa các đoạn.
Sửa: bỏ dấu trích, viết lại thành một giọng, giữ nguồn thật nếu người đọc cần.

### G9. Văn dịch máy (Google Dịch, AI dịch từ tiếng Anh)
- Trật tự câu tiếng Anh: "Điều này là quan trọng để…", "Nó là cần thiết rằng…".
- Bị động "được" và "bởi" thừa (B7); "một cách" + tính từ (C3); "cho phép bạn…", "Bằng cách…" (K8).
- Đại từ "nó" chỉ đồ vật, tổ chức; "bạn" dịch từ "you" trong văn bản hành chính.
- "Của" chồng nhiều tầng: "kết quả của việc thực hiện của kế hoạch".
- Số nhiều thừa: "các những", "tất cả các".
- Giữ hoa kiểu tiếng Anh, đơn vị và ngày tháng kiểu Mỹ (12/10/2026 nghĩa là 10 tháng 12).
Sửa: viết lại theo trật tự đề – thuyết (`noi-y.md`), bỏ "nó"/"bạn" sai vai, gỡ "của" chồng, kiểm tra ngày tháng. Bảng câu dịch cứng và cách nói thường: `dich.md`.

### G10. Văn "content SEO" (nhiều công cụ viết bài tự động)
- Lặp từ khóa ở mọi đoạn ("dịch vụ sửa biến tần uy tín tại Thanh Hóa").
- Đề mục dạng câu hỏi: "X là gì?", "Tại sao nên chọn X?", "Lợi ích của X".
- Kết bằng kêu gọi liên hệ, hotline.
Sửa: giảm lặp từ khóa, đề mục nói thẳng nội dung, kết bằng thông tin hữu ích.

---

## Bảng đoán nghiêng (chế độ Truy nguồn)

| Thấy nhiều | Nghiêng về |
|---|---|
| Lời khen mở đầu + lời mời cuối + emoji đề mục + "mình–bạn" | ChatGPT |
| Câu đầu in đậm + bảng/danh sách dày + khuyến cáo chung + "cực kỳ" | Gemini / AI Overview |
| Giọng khiêu khích, tiếng lóng, emoji mỉa, hot take | Grok |
| Rào đón dày, nhiều phương án, câu dài nhiều phẩy, câu hỏi cuối | Claude |
| Trích nguồn số [1], gợi ý câu hỏi tiếp | Copilot / Perplexity |
| Hán Việt dày, "Thứ nhất… Tổng kết lại", lẫn chữ Hán, `<think>` | DeepSeek / Qwen |
| Trật tự câu tiếng Anh, "nó", "được… bởi", ngày kiểu Mỹ | Dịch máy |
| Lặp từ khóa, đề mục hỏi đáp, hotline | Công cụ content SEO |

Độ tin cậy:
- **Thấp:** 1–2 dấu hiệu của một nhóm.
- **Vừa:** từ 3 dấu hiệu của cùng một nhóm, không mâu thuẫn với nhóm khác.
- **Cao:** có dấu vết kỹ thuật đặc trưng (ví dụ `oaicite`, `<think>`, chữ Hán lẫn) cùng nhiều thói quen của một nhóm.

Mẫu kết luận: *"Nghiêng về kiểu văn ChatGPT, độ tin cậy vừa: có lời mở 'Chắc chắn rồi!', 4 đề mục gắn emoji, 3 lần 'không chỉ… mà còn', kết bằng 'Nếu bạn muốn, mình có thể…'. Đây là suy đoán theo thói quen viết, không chứng minh ai đã dùng công cụ nào."*
