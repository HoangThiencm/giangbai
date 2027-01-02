# Đồ án kỹ thuật: điện, tự động hóa, cơ khí, xây dựng

- Mã: `do-an-ky-thuat` · Giọng: GD-09, KT-10
- Tìm theo: đồ án tốt nghiệp, đồ án môn học, thuyết minh đồ án, tính chọn thiết bị, tính toán thiết kế, lựa chọn phương án, chạy thử, điện, tự động hóa, PLC, cơ khí, xây dựng, kết cấu

## Người viết đi thế nào

- Bắt đầu từ đầu bài: tải gì, đặt ở đâu, làm việc lúc nào, cái gì có sẵn phải dùng lại.
- Tính ra số, rồi chọn cấp có bán trên thị trường, rồi kiểm tra lại ở điều kiện ngặt nhất. Chỗ quyết định tính kỹ, chỗ lặp lại đưa vào bảng.
- So phương án bằng đúng đòi hỏi của đầu bài. Phương án được chọn cũng có chỗ thua, và chỗ thua ấy được viết ra.
- Phần chạy thử kể cả lần không chạy: hiện tượng, nghi cái gì, kiểm tra ra sao.
- Lý thuyết chung chỉ lấy đủ cho phần tính.

## Cần có trong tay

Thông số tải, sơ đồ hoặc ảnh chỗ lắp, catalogue thiết bị đã chọn, số đo khi chạy thử, lần chạy nào hỏng và vì sao. Thiếu thông số thì để `[cần bổ sung: …]`, không tự điền.

## Khung câu

- Nếu chỉ xét … thì … là đủ. Tuy nhiên …, vì vậy chọn …
- Kết quả tính là …; loại này không có sẵn nên chọn …
- Đổi lại, phương án này không …
- Lần chạy thử đầu tiên …; kiểm tra thấy …

## Đoạn mẫu

### Đặt bài toán

Trạm bơm khu tưới hiện có hai động cơ 37 kW khởi động kiểu sao – tam giác. Khi đóng điện, điện áp trong nhà trạm sụt rõ, đèn tối đi, và từ đầu năm 2025 đến nay đã hai lần rơ le thấp áp của tủ bên cạnh tác động nhầm. Công nhân vận hành đang xử lý bằng cách báo cho nhau qua điện thoại, máy này chạy ổn định mới đóng máy kia. Cách làm này chấp nhận được vào mùa mưa, nhưng những tháng nắng hai máy phải chạy gần như cùng lúc nên không còn phù hợp. Đồ án giải quyết bài toán khởi động cho một máy trước, do tủ điện hiện chỉ còn đủ chỗ lắp thêm một bộ.

*Để ý: người đọc thấy trạm bơm đang khổ vì cái gì trước khi thấy tên thiết bị.*

### Nguyên lý làm việc

Khi nhấn nút chạy, công tắc tơ K1 đóng, bộ khởi động mềm tăng dần điện áp đặt vào động cơ trong khoảng 8 giây. Khi điện áp đạt định mức, bộ khởi động xuất tín hiệu đóng công tắc tơ nối tắt K2, dòng điện đi thẳng qua K2 nên các thyristor không phải mang dòng trong thời gian máy chạy dài hạn. Khi nhấn nút dừng, K2 mở trước, bộ khởi động giảm điện áp từ từ rồi mới cắt K1, nhờ vậy nước trong đường ống không bị dội ngược đột ngột. Nút dừng khẩn tác động trực tiếp vào K1, không đi qua bộ khởi động.

*Để ý: phần lớn đồ án là những đoạn tả như thế này. Nói theo thứ tự thiết bị làm việc, không khen.*

### Tính chọn cáp

Dòng định mức của động cơ được tính theo công thức I = P/(√3·U·cosφ·η). Với P = 37 kW, U = 380 V, cosφ = 0,86 và η = 0,92, ta có I ≈ 71 A. Nếu chỉ xét dòng này, cáp Cu/XLPE 16 mm² đi riêng trong không khí chịu được khoảng 100 A là đủ. Tuy nhiên tuyến cáp đi chung thang với bốn sợi khác và nhiệt độ trong nhà trạm mùa hè lên tới 45 °C, nhân hai hệ số hiệu chỉnh 0,87 và 0,79 thì khả năng tải của cáp chỉ còn khoảng 69 A, thấp hơn dòng định mức. Vì vậy đồ án chọn cáp 25 mm². Sụt áp trên 40 m cáp vào khoảng 1%, không phải điều kiện quyết định.

*Để ý: điều kiện đi cáp mới là chỗ làm đổi kết quả, nên được viết dài hơn công thức.*

### So sánh, chọn phương án

Để giảm dòng khởi động có thể dùng bộ khởi động mềm hoặc biến tần. Biến tần cho phép điều chỉnh lưu lượng và thuận tiện nếu sau này cần giữ ổn định áp suất đường ống, nhưng giá cao gần gấp ba lần và tủ hiện có không còn chỗ lắp bộ lọc. Trong khi đó bơm ở trạm này chỉ có hai chế độ chạy và dừng, cả năm không có lúc nào cần giảm tốc độ. Do đó đồ án chọn bộ khởi động mềm. Đổi lại, nếu xã mở thêm khu tưới trên cao và cần giữ áp thì thiết bị này không đáp ứng được, khi đó phải thay thiết bị khác.

### Chạy thử không như tính toán

Theo tính toán, với dòng giới hạn bằng 3 lần định mức, động cơ lên đủ tốc độ trong khoảng 8 giây. Lần chạy thử đầu tiên, sau 15 giây máy vẫn chưa đạt tốc độ và bộ khởi động báo quá thời gian. Nhóm nâng dòng giới hạn lên 3,5 lần nhưng kết quả không thay đổi. Kiểm tra đường ống thấy van một chiều bị kẹt hở, nước trong ống đẩy chảy ngược làm bánh công tác quay ngược từ trước khi đóng điện. Sau khi thay van, mức 3 lần là đủ và máy lên tốc độ trong 7 giây. Các thông số ở phụ lục 2 được ghi ở lần chạy sau khi thay van.

*Để ý: lần thử hỏng, phỏng đoán sai rồi mới tới nguyên nhân. Có thật mới kể.*

### Xây dựng: chọn phương án móng

Kết quả khoan ở ba vị trí không giống nhau. Hố khoan 1 và 3 gặp lớp sét dẻo cứng từ độ sâu 1,8 m, riêng hố khoan 2 ở góc giáp ao phải qua 3,2 m bùn. Nếu tính theo hai hố khoan tốt thì móng băng đủ khả năng chịu lực và có chi phí thấp nhất, nhưng góc giáp ao lại là nơi đặt cột trục C, cột có tải trọng lớn nhất của công trình, nên không thể lấy giá trị trung bình cho cả khu đất. Em chọn móng băng cho phần phía trước, ép cọc cho sáu cột phía giáp ao; so với ép cọc toàn bộ, phương án này giảm khoảng 18% chi phí phần móng. Hai phần móng có độ lún khác nhau nên em bố trí khe lún tại trục B, phần kiểm tra lún được trình bày ở mục 4.3.

## AI hay lộ ở đây

- Hai trang "PLC là gì, lịch sử phát triển". Cắt tới mức phần tính cần.
- Bảng ưu nhược điểm ba gạch mỗi bên, phương án chọn thắng mọi mặt.
- Số tính ra đẹp, không có bước chọn cấp có bán, không nhắc nhiệt độ, chiều dài, cách lắp.
- Thông số thiết bị nhớ mang máng. Phải lấy từ catalogue hoặc nhãn máy.
