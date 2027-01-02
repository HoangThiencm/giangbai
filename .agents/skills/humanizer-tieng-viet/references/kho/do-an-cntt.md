# Đồ án công nghệ thông tin, phần mềm

- Mã: `do-an-cntt` · Giọng: GD-09, CN-10
- Tìm theo: đồ án CNTT, đồ án công nghệ thông tin, đồ án phần mềm, website, ứng dụng, khảo sát hiện trạng, phân tích yêu cầu, thiết kế hệ thống, lựa chọn công nghệ, kiểm thử, trí tuệ nhân tạo, học máy

## Người viết đi thế nào

- Khảo sát: ai đang làm việc này, làm bằng gì, mất bao lâu, hay sai ở đâu. Yêu cầu rút ra từ đó.
- Một, hai chức năng khó được kể kỹ, có tình huống cụ thể. Thêm, sửa, xóa thì để trong bảng.
- Chọn công nghệ theo bài toán và theo sức mình, nói cả nhược điểm đã gặp khi làm.
- Kiểm thử có số lượt, số người dùng thử, lỗi gặp nhiều nhất, lỗi chưa sửa.
- Phần chưa xong nói đang tới đâu: chạy được trên máy cá nhân, chưa đưa vào bản nộp vì cái gì.

## Cần có trong tay

Người dùng thật là ai, hiện họ làm bằng sổ hay Excel. Một tình huống làm thiết kế ban đầu phải sửa. Số liệu chạy thử. Chức năng nào chưa xong.

## Khung câu

- Hiện nay … đang quản lý bằng …; mỗi khi … phải …
- Em đối chiếu … thì có … trường hợp …
- Lý do thứ hai là bản thân em chưa có kinh nghiệm …, trong khi … có sẵn …
- Ban đầu em thiết kế …. Khi chạy thử có trường hợp …, vì vậy …
- … đã chạy được trên máy cá nhân nhưng chưa đưa vào bản nộp, vì …

## Đoạn mẫu

### Khảo sát hiện trạng

Hiện nay thư viện trường theo dõi mượn trả bằng sổ giấy và một file Excel. Cô thủ thư ghi sổ trong ngày, cuối buổi mới nhập lại vào máy, những hôm đông học sinh việc nhập lại thường bị dồn sang hôm sau, vì vậy khi có người hỏi sách còn hay hết, cô vẫn phải lật sổ chứ không dùng file. Em đối chiếu ba tháng gần nhất: 41 lượt mượn có trong sổ nhưng không có trong file. Nhắc học sinh trả sách cũng khó, do sổ xếp theo ngày mượn nên muốn biết một em đang giữ mấy cuốn phải dò từ đầu. Từ kết quả khảo sát, em xác định hai chức năng cần làm trước là tra cứu tình trạng sách và tra cứu theo người mượn.

*Để ý: yêu cầu của phần mềm mọc ra từ hai việc cô thủ thư đang vướng.*

### Lựa chọn công nghệ

Để xây dựng ứng dụng di động, em lựa chọn Flutter. Lý do thứ nhất là cùng một mã nguồn chạy được trên cả Android và iOS. Lý do thứ hai là bản thân em chưa có kinh nghiệm làm ứng dụng di động, trong khi Flutter có sẵn nhiều thành phần giao diện nên em không phải tự thiết kế từ đầu. Nhược điểm em gặp phải là dung lượng file cài đặt lớn, bản đầu tiên 48 MB, trong khi nhiều học sinh dùng điện thoại còn rất ít bộ nhớ. Sau khi bỏ hai bộ font không dùng đến và tách file cài đặt theo loại chip, dung lượng còn 17 MB.

*Để ý: hai lý do không cân nhau, một của bài toán, một của người làm.*

### Mô tả cách hệ thống chạy

Khi học sinh mượn sách, thủ thư quét mã trên thẻ học sinh, sau đó quét mã trên sách. Hệ thống kiểm tra học sinh có đang giữ sách quá hạn hay không: nếu có thì hiện tên cuốn sách và ngày phải trả để thủ thư nhắc, nếu không thì lưu phiếu mượn với hạn trả là 14 ngày. Phiếu mượn được lưu trên máy của thư viện trước, khi có mạng mới gửi lên máy chủ, vì mạng ở đây hay mất vào giờ ra chơi, đúng lúc đông người mượn nhất. Thủ thư có thể sửa hạn trả cho từng phiếu, chẳng hạn khi cho mượn qua kỳ nghỉ.

*Để ý: tả bằng việc người dùng làm, lý do kỹ thuật (lưu trên máy trước) nói ngay tại chỗ.*

### Một chức năng phải thiết kế lại

Chức năng trả sách ban đầu em thiết kế khá đơn giản, chỉ đổi trạng thái của phiếu mượn. Tuy nhiên khi chạy thử có trường hợp học sinh làm mất sách, sau đó mua cuốn khác để đền, và nếu sửa trực tiếp mã sách trong phiếu mượn thì lịch sử của cuốn cũ sẽ bị mất, đến khi kiểm kê không biết cuốn đó mất từ khi nào. Vì vậy em tách riêng bảng đền sách. Phiếu mượn cũ được đóng lại với lý do "mất", còn cuốn mới nhập kho với mã khác. Cách này khiến cô thủ thư phải làm thêm một bước nhưng số liệu kiểm kê cuối năm khớp với thực tế.

### Chạy thử

Hệ thống được chạy thử tại thư viện từ ngày 3/3 đến 21/3 với 186 lượt mượn. Lỗi gặp nhiều nhất không phải ở phần mềm mà ở khâu quét mã, do mã vạch in bằng máy in thường, dán lâu bị mờ nên phải quét ba, bốn lần. Em đã thêm ô nhập tay sáu số cuối để thay thế. Một số lỗi hiển thị trên trình duyệt cũ em ghi nhận nhưng chưa sửa, vì máy của thư viện không dùng trình duyệt này.

### Hạn chế

Phần giao diện do em tự thiết kế nên chưa được đẹp, một số màn hình còn phải bấm nhiều bước. Chức năng gửi tin nhắc đã chạy được trên máy cá nhân nhưng chưa đưa vào bản nộp, vì mỗi tin nhắn mất phí và nhà trường chưa quyết định có chi khoản này hay không. Hệ thống cũng mới thử với nhiều nhất là bốn người dùng cùng lúc, do đó em chưa đánh giá được khi cả trường sử dụng thì có bị chậm không.

*Để ý: hạn chế nào cũng có nguyên nhân, và không hứa sẽ hoàn thiện hết.*

## AI hay lộ ở đây

- Chương 1 mở bằng "Trong thời đại công nghệ 4.0…".
- Công nghệ nào cũng "mạnh mẽ, linh hoạt, cộng đồng lớn". Sinh viên cũng hay chép phần này từ trang chủ, nên càng phải thay bằng lý do của mình.
- Kể thêm, sửa, xóa của từng bảng bằng lời.
- Kiểm thử toàn "Đạt". Không ai tin một phần mềm chưa hỏng lần nào.
- Tự nghĩ ra số người dùng thử, tốc độ, phần trăm chính xác.
