# QUY CHUẨN SOẠN THẢO BÁO CÁO VÀ VĂN BẢN HÀNH CHÍNH (TẠO BÁO CÁO)

Áp dụng cho mọi tác vụ soạn thảo báo cáo, kế hoạch, biên bản họp tổ, tờ trình, quyết định hành chính trong Trợ lý Hoàng Thiên. Tham chiếu trực tiếp từ chuẩn `taobaocao.html` và hợp đồng biên bản tại `TROLYTHIEN/8_TAO_BAO_CAO/Dau_vao/08_bien_ban_hop_to.md`.

## 1. Nguồn dữ liệu đầu vào & Kết quả
- **Đầu vào:** Tự động đọc dữ liệu trong thư mục `TROLYTHIEN/8_TAO_BAO_CAO/Dau_vao/` (và thư mục con theo ngày):
  + Tệp văn bản căn cứ pháp lý, chỉ đạo cấp trên (PDF, Word, TXT, ảnh).
  + Tệp số liệu thực tế, định hướng công tác tới, hoặc dự thảo nội dung.
  + Tệp hợp đồng biên bản: `TROLYTHIEN/8_TAO_BAO_CAO/Dau_vao/08_bien_ban_hop_to.md`.
- **Kết quả:** **CHỈ xuất thuần file Word `.docx`** lưu vào thư mục theo ngày `TROLYTHIEN/8_TAO_BAO_CAO/Ket_qua/[DD.MM]/` (và đồng bộ ra `Ket_qua/`). **KHÔNG xuất kèm file `.md` và KHÔNG xuất file `.tex`** (để gọn gàng, tránh sinh file thừa).
- **Bảo vệ bản chỉnh tay:** Trước khi ghi đè file Word cũ, luôn kiểm tra timestamp; nếu Thầy đã tự chỉnh sửa trong Word, thực hiện cập nhật chọn lọc trực tiếp trên file để bảo lưu 100% chỉnh sửa của Thầy.

## 2. Nguyên tắc chu kỳ họp tổ & Đối chiếu liên hoàn
> ⚠️ **CHỈ ĐẠO CỦA NHÀ TRƯỜNG:** *"Triển khai ở tháng trước sẽ có đánh giá ở tháng sau."*

- **Không dùng từ "gối đầu":** Dùng thuật ngữ chuẩn mực *"Kế hoạch chuẩn bị các hoạt động chuyên môn tháng ..."* và cột bảng *"NHIỆM VỤ CHUẨN BỊ THÁNG ..."*.
- **Lần 1 trong tháng (Tuần 1 tháng N):** Tổng kết công tác tháng N−1 (bao gồm **kết quả duyệt KHBD tháng N−1** đã thực hiện ngày 25–28 tháng trước) + **Bảng đánh giá, xếp loại thi đua tháng N−1** (đủ 10/10 thành viên) + triển khai văn bản mới và nhiệm vụ trọng tâm tháng N (chưa lập bảng phân công toàn tháng N+1).
- **Lần 2 trong tháng (Tuần 3 tháng N):** Đánh giá tiến độ nửa đầu tháng N, nhắc lịch nộp KHBD (20–24) và Tổ trưởng duyệt KHBD (25–28) + **Bảng kế hoạch chuẩn bị các hoạt động chuyên môn tháng N+1** (NCBH, bài học STEM, đề kiểm tra...). **KHÔNG** xếp loại thi đua và **KHÔNG** chốt kết quả duyệt KHBD tháng N ở Lần 2 (chuyển sang đánh giá trọn vẹn ở Lần 1 tháng N+1).

## 3. Thể thức văn bản chuẩn Nghị định 30/2020/NĐ-CP & Hướng dẫn 05-HD/VPTW
- **Phông chữ & Cỡ chữ:** `Times New Roman`, cỡ chữ **đồng nhất 13pt** toàn văn bản (bao gồm cả trong bảng biểu khi soạn văn bản hành chính/kế hoạch theo yêu cầu nhà trường; nếu bảng quá nhiều cột mới giảm nhẹ khi được đồng ý).
- **Đường kẻ ngang Quốc hiệu – Tiêu ngữ & Cơ quan ban hành (TUYỆT ĐỐI KHÔNG dùng underline hay ký tự gạch `─`, `_`):** Dùng đường kẻ nét liền `w:pBdr` (`single`, `sz="6"`, đoạn rỗng `line_spacing = 3pt` đặt căn giữa):
  + Bên cơ quan ban hành (`UBND XÃ XUÂN ĐÔNG` / `TRƯỜNG THCS TRẦN PHÚ`, `Số: .../KH-THCS.TP`): kẻ dài bằng **1/3 độ dài dòng chữ** (`~18 mm`, với ô rộng `70 mm` dùng `left_indent = 26 mm`, `right_indent = 26 mm`).
  + Bên Quốc hiệu – Tiêu ngữ (`CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM` / `Độc lập - Tự do - Hạnh phúc`): kẻ **vừa khít đúng bằng độ dài dòng `Độc lập - Tự do - Hạnh phúc`** (`~49 mm`, với ô rộng `95 mm` dùng `left_indent = 22.8 mm`, `right_indent = 22.8 mm`).
  + Dưới trích yếu văn bản: kẻ dài bằng **1/3 chiều ngang vùng in** (`55 mm / 165 mm`).
- **Thụt đầu dòng đoạn văn:** Bắt buộc **1,27 cm (0.5 inch)** cho các đoạn văn, điều, khoản, điểm và từng dòng Căn cứ ban hành.
- **Quy tắc in đậm:** **CHỈ IN ĐẬM CÁC ĐỀ MỤC** (`I.`, `II.`, `1.`, `2.`, tiêu đề cột bảng). Tuyệt đối không in đậm tùy tiện tên người, môn học hay cụm từ trong thân câu.
- **Căn lề & Dãn dòng:** Căn đều hai bên (`JUSTIFY`), dãn dòng **1.2 dòng**, `space_before = 2pt`, `space_after = 2pt`. Định lề trang A4: Trên 20mm, Dưới 20mm, Trái 30mm, Phải 15mm. Dấu nháy kép cong `“...”`.
- **Bảng biểu:**
  + **TUYỆT ĐỐI KHÔNG DÙNG `first_line_indent` TRONG BẢNG:** 100% đoạn văn trong mọi ô của mọi bảng bắt buộc `first_line_indent = 0`.
  + Bảng dữ liệu đóng khung kín 4 cạnh viền ngoài và các đường kẻ trong (`single`, 0.5pt, màu đen), tiêu đề cột nền xám `#F2F2F2`, có `cantSplit` và `tblHeader`.
- **Văn bản của Đảng (Hướng dẫn số 05-HD/VPTW năm 2026):** Góc phải `ĐẢNG CỘNG SẢN VIỆT NAM` (in hoa, đậm, 13–14pt), dòng dưới địa danh ngày tháng nghiêng; góc trái cấp ủy cấp trên / cơ quan ban hành có gạch ngang dưới.

## 4. Quy tắc bắt buộc về cơ quan hành chính (Mô hình chính quyền 2 cấp)
- 🔴 **TUYỆT ĐỐI CẤM:** Không nhắc đến các cơ quan cấp huyện đã bãi bỏ: *"Phòng Giáo dục và Đào tạo"*, *"Phòng GD&ĐT"*, *"UBND huyện"*, *"HĐND huyện"*, *"Huyện ủy"*, *"Ban thanh tra nhân dân"*, *"Công đoàn cơ sở"*, *"Liên đoàn Lao động"*.
- **Cơ quan ban hành hiện hành:** Chỉ sử dụng `TRƯỜNG THCS TRẦN PHÚ / TỔ TOÁN – TIN HỌC` hoặc UBND xã Xuân Đông. (Văn bản lịch sử trích dẫn giữ nguyên tên gốc nếu cần).

## 5. Hai chức năng đặc thù Tổ Toán – Tin học (Trường THCS Trần Phú)

### 5.1. Biên bản họp tổ Toán – Tin:
- **I. Triển khai văn bản:** Đọc toàn bộ văn bản đầu vào; **mỗi văn bản bắt buộc trình bày đủ 02 ý:** `- Nội dung trọng tâm:` và `- Phân công thực hiện trong tổ:`.
- **II. Đánh giá công tác giai đoạn:** Đối chiếu kết quả các nhiệm vụ đã triển khai trước đó (NCBH, STEM & nộp sản phẩm về phòng trưng bày STEM, đề kiểm tra, KTNB, duyệt KHBD, tiết dạy thư viện, ngày giờ công, bảng dạy thay, VioEdu...) và **bắt buộc đánh giá hoạt động 02 Câu lạc bộ của Tổ** (CLB Toán học – STEM & CLB Tin học không chuyên, triển khai từ 01/10/2026 trên Zalo hằng tuần + chiều Thứ Năm sau 16h30).
- **III. Công tác tới:** Bám sát định hướng Tổ trưởng và kế hoạch nhà trường (phụ đạo không thu tiền, bồi dưỡng HSG môn Toán theo 03 mảng — **không có thi HSG môn Tin học nên không phân công Thầy Dương Quang Tùng phụ trách HSG Tin học**, đề cương/ma trận, dạy AI, chuyên đề Cụm, TEMIS/CSDL ngành, **duy trì hoạt động và lưu minh chứng 02 Câu lạc bộ Toán học – STEM và Tin học không chuyên**...). Lần 2 kèm Bảng kế hoạch chuẩn bị tháng tới.
- **IV. Trao đổi, thảo luận thuần túy về chuyên môn (BẮT BUỘC):** Không dàn trải đủ 4 khối một cách hình thức; mỗi buổi chỉ chọn **01 đến 02 khối thực sự có vấn đề học thuật, phương pháp trình bày, ký hiệu hoặc cách chấm điểm dễ gây tranh luận, bàn cãi nhất** gắn với bài học ở Phụ lục 3 giai đoạn đó $\rightarrow$ mổ xẻ sâu, ghi rõ ý kiến phân tích/tranh luận của giáo viên và **kết luận thống nhất chung toàn tổ**.
- **V. Xếp loại thi đua tháng trước** *(chỉ thực hiện ở Phiên họp Lần 1 đầu tháng sau)* & **Kết luận, biểu quyết:** Cuối biên bản **chỉ cần chữ ký của Thư ký và Chủ trì (Tổ trưởng)**, không lập bảng chữ ký các thành viên khác của tổ.

### 5.2. Kế hoạch & Báo cáo hoạt động tổ theo tháng (Form THCS Trần Phú):
- **I. Đánh giá công tác qua:** 1. Chủ nhiệm; 2. Ngày giờ công (kèm bảng dạy thay); 3. Hoạt động tổ chuyên môn; 4. Công tác khác.
- **II. Kế hoạch trọng tâm trong thời gian tới:** 1. Chủ nhiệm; 2. Ngày giờ công; 3. Hoạt động tổ chuyên môn; 4. Công tác khác.
- **III. Đánh giá thi đua trong tháng:** Bảng 7 cột đóng khung kín 4 cạnh, `first_line_indent = 0`, đủ 10/10 thành viên.
- **IV. Đề xuất, kiến nghị trong thời gian tới** & **Chữ ký** (Ban giám hiệu – Tổ trưởng Hoàng Tấn Thiên).

## 6. Quy tắc in đỏ bắt buộc cho nội dung chưa chắc chắn
- 🔴 **BẮT BUỘC:** Mọi nội dung, số liệu còn thiếu (`...`), phân công dự kiến, lý do dạy thay hoặc mốc thời gian chưa chốt **PHẢI IN CHỮ MÀU ĐỎ** (`RGBColor(220, 20, 20)`) trong file Word `.docx` (và `[CHỮ ĐỎ: ...]` trong Markdown) để Tổ trưởng rà soát nhanh.

## 7. Công cụ trực tuyến liên kết
- **Gemini Canvas Tạo báo cáo:** [https://gemini.google.com/app/7bc03567b9f738fb?hl=vi](https://gemini.google.com/app/7bc03567b9f738fb?hl=vi)
- **Công cụ web nội bộ:** [backupcode viettailieu/taobaocao.html](file:///c:/Users/HoangThien/Documents/GitHub/giangbai/backupcode%20viettailieu/taobaocao.html)
