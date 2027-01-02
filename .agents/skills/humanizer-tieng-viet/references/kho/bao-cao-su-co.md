# Báo cáo sự cố, kiểm tra kỹ thuật, nhật ký ca

- Mã: `bao-cao-su-co` · Giọng: KT-01, KT-02, KT-05, KT-08, KT-09
- Tìm theo: báo cáo sự cố, diễn biến sự cố, phân tích nguyên nhân, nguyên nhân gốc, biên bản kiểm tra thiết bị, đo cách điện, nhật ký vận hành, sổ giao ca, bàn giao ca, báo cáo kỹ thuật, hư hỏng, bảo trì, sửa chữa

## Người viết đi thế nào

- Thời điểm, thiết bị, trạng thái ngay trước sự cố, hậu quả: dừng bao lâu, mất gì.
- Diễn biến theo giờ, chỉ ghi điều đã thấy và đã làm.
- Kiểm tra: đo cái gì, ra bao nhiêu, bình thường là bao nhiêu.
- Nguyên nhân đi bằng loại trừ. Chắc tới đâu nói tới đó, phần chưa kết luận được thì nói thiếu cái gì để kết luận.
- Kiến nghị có việc, có hạn, có ngưỡng để biết khi nào phải làm tiếp.
- Câu ngắn, không cần chủ ngữ khi ai làm đã rõ. Đó là lối viết của người trực, giữ nguyên.

## Cần có trong tay

Giờ của từng sự việc, tín hiệu trên màn hình, số đo trước và sau, ai đến hiện trường, đã thay gì. Số nào không có thì ghi `[cần bổ sung: …]`.

## Khung câu

- … giờ … ngày …, … dừng, phòng điều khiển có tín hiệu …
- Trước khi dừng, … dao động từ … đến …, bình thường là …
- Trị số … vẫn trên mức cho phép nhưng giảm mạnh so với lần đo tháng …
- … hay không chưa kết luận được, vì chưa có …
- Đề nghị đo lại sau …, nếu … dưới … thì …

## Đoạn mẫu

### Diễn biến sự cố · KT-01

02 giờ 14 ngày 8/3, băng tải C3 dừng, phòng điều khiển có tín hiệu quá tải động cơ. Lúc đó băng đang chở khoảng 70% tải; khoảng 10 phút trước khi dừng, dòng động cơ dao động từ 82 đến 97 A, bình thường là 78 A. Trực ca ra hiện trường lúc 02 giờ 20, thấy than ùn ở phễu đổ, tang đuôi bám bùn dày khoảng 3 cm. Dọn xong, chạy không tải lúc 03 giờ 05, dòng 41 A, không có tiếng lạ. 03 giờ 30 cấp than trở lại. Thời gian dừng 76 phút, tổ máy không phải giảm tải vì bun-ke còn đủ than.

*Để ý: chưa một chữ nào về nguyên nhân. Phần này chỉ ghi điều thấy và làm.*

### Phân tích nguyên nhân · KT-01, KT-09

Từ ngày 3 đến ngày 17/6, biến tần quạt A dừng năm lần vì quá nhiệt, cả năm lần đều trong khoảng 12 giờ đến 15 giờ, lúc nhiệt độ phòng trên 38 °C. Ban đêm, cùng mức tải 70–75%, máy chạy bình thường, nên tổ loại trừ nguyên nhân quá tải. Đo chênh áp qua lưới lọc được 180 Pa, trong khi lưới sạch chỉ khoảng 60 Pa; vệ sinh lưới xong, nhiệt độ cell giảm 7 °C ở cùng điều kiện. Như vậy lưới bít là nguyên nhân chính. Quạt làm mát có yếu đi hay không thì chưa kết luận được, vì tổ chưa có thiết bị đo lưu lượng. Đề nghị vệ sinh lưới hai tuần một lần trong mùa nóng và mượn thiết bị đo của phân xưởng Nhiệt trong tháng 7.

*Để ý: loại trừ quá tải bằng một chứng cớ (ban đêm cùng tải vẫn chạy), không bằng nhận định.*

### Biên bản kiểm tra thiết bị · KT-05

Đo cách điện cuộn dây ngày 12/3 bằng mê gôm 1.000 V, nhiệt độ 31 °C: pha A và B trên 500 MΩ, pha C 38 MΩ. Trị số pha C vẫn trên mức cho phép vận hành nhưng giảm mạnh so với lần đo tháng 9 (420 MΩ), hai pha kia không đổi. Sấy 8 giờ rồi đo lại, pha C lên 260 MΩ, như vậy phần lớn là do ẩm; ẩm vào nhiều khả năng qua hộp đấu dây, gioăng nắp hộp đã chai. Đã thay gioăng. Đề nghị đo lại sau một tháng, nếu pha C xuống dưới 100 MΩ thì đưa động cơ ra kiểm tra đầu cốt trước mùa mưa.

### Sổ giao ca · KT-02

Ca 3 ngày 11/3: tổ máy mang 520 MW, ổn định. Bơm dầu bôi trơn số 2 vẫn rò nhẹ ở phớt, khoảng 30 giọt một phút, chưa tăng so với hôm qua, ca sau để ý giúp. Quạt làm mát tủ điều khiển số 4 đã thay lúc 23 giờ, chạy êm. Cảm biến mức bình ngưng có hai lần nhảy số rồi tự về, nghi lỏng đầu dây, chưa siết vì đang vận hành; đã báo tổ C&I sáng mai xem. Chìa khóa phòng ắc quy anh Dũng đang giữ.

## AI hay lộ ở đây

- "Sự cố không chỉ ảnh hưởng tới sản xuất mà còn tiềm ẩn nguy cơ…". Thay bằng số phút dừng, số tiền, thiết bị hỏng.
- Chốt một nguyên nhân duy nhất khi số đo chưa đủ.
- Kiến nghị "tăng cường kiểm tra, bảo dưỡng định kỳ". Kiểm tra cái gì, bao lâu một lần, tới mức nào thì thay?
- Làm tròn, làm đẹp số đo. Số đo giữ đúng như trong sổ.
