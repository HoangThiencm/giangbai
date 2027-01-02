## luan-van-ket-qua

### Không gian quá lớn nên không thử hết được · CN-05 (văn thật)

Số lượng siêu tham số trong một hệ thống FL là quá lớn. Do đó, sau khi giới hạn không gian tìm kiếm thì số phép thử còn lại cũng khó có thể thực hiện vét cạn. Hệ thống FL trình bày trong khoá luận cũng không nằm ngoại lệ.

*Nguồn: Báo cáo sinh viên trong dự án fl-ml trên GitHub, 2022; MIT. Môi trường: đại học, nghiên cứu.*

### Hai đường tiến gần nhau là dấu hiệu tốt · GD-09 (văn thật)

Sau khi quan sát đồ thị thấy đường màu đỏ (Training Score) và đường màu xanh (Cross-Validation Score) có xu hướng chạm nhau khi dữ liệu tăng lên. Hay nói cách khác, tuy độ chính xác trên tập huấn luyện càng giảm nhưng độ chính xác trên tập kiểm thử lại tăng. Đây là dấu hiệu tốt, chứng tỏ không bị vấn đề overfitting hoặc underfitting.

*Nguồn: Báo cáo sinh viên trong dự án report-project-latex trên GitHub, 2018; MIT. Môi trường: đại học, nghiên cứu.*

### Người dùng mới thì thử theo cách nào · CN-05 (văn thật)

Đối với người dùng mới, nghiên cứu giả định họ là những người vừa tham gia vào hệ thống. Do đó, hệ thống không thể biết được nên sử dụng trọng số nào để làm việc với phân phối dữ liệu của họ. Chính vì vậy, nghiên cứu đề xuất thực hiện ensemble test trên loại người dùng này.

*Nguồn: Báo cáo sinh viên trong dự án fl-ml trên GitHub, 2022; MIT. Môi trường: đại học, nghiên cứu.*

### Trung bình lớn hơn trung vị, phân phối bị lệch · GD-09 (văn thật)

Nhận xét: Chi phí trung bình của chi phí y tế lớn hơn rất nhiều so với Giá trị trung vị của chi phí y tế dẫn đến phân phối bị lệch sang một phía (sang trái), hình dạng phân phối này không gần phân phối chuẩn, ta có thể dùng Numpy log để tính và vẽ lại biểu đồ. Hàm log và f(x) đồng biến nên sẽ không mất tính tổng quát khi xem xét phân phối của dữ liệu hay đặc trưng.

*Nguồn: Báo cáo sinh viên trong dự án lab-01-regression trên GitHub, 2021; MIT. Môi trường: đại học, nghiên cứu.*

### Nhanh hơn hẳn nên không đưa vào hình so sánh · CN-05 (văn thật)

Về mặt thời gian thực hiện, STMB cũng thể hiện tốc độ vượt trội của mình so với các thuật toán được đánh giá là thời gian thực thi thấp như Page Rank hay High-Degree. Do thời gian thực hiện của thuật toán Greedy với dữ liệu thu thập được trung bình hơn 400(s) lâu hơn rất nhiều so với các thuật toán khác nên chúng tôi không đưa ra trong hình.

*Nguồn: Báo cáo sinh viên trong dự án VIFOTEC-2018 trên GitHub, 2018; MIT. Môi trường: đại học, nghiên cứu.*

### Vì sao lấy trung bình trọng số · CN-05 (văn thật)

Sau khi khảo sát cả hai phương pháp tổng hợp tham số của máy chủ, nghiên cứu chỉ ra rằng, việc lấy trung bình trọng số giúp hệ thống có khả năng chịu được việc mất cập nhật, nhưng không đảm bảo việc hội tụ. Trái lại, việc lấy trung bình đạo hàm giúp hệ thống đảm bảo sự hội tụ nhưng tiêu tốn nhiều chi phí truyền tin hơn. Để phù hợp hơn với giới hạn về chi phí giao tiếp và lưu trữ, khoá luận này tổng hợp trọng số toàn cục bằng phương pháp lấy trung bình trọng số.

*Nguồn: Báo cáo sinh viên trong dự án fl-ml trên GitHub, 2022; MIT. Môi trường: đại học, nghiên cứu.*

### Dữ liệu lệch nên chỉ số từng máy giảm mạnh · CN-05 (văn thật)

Kịch bản dữ liệu Non-IID sử dụng trong khoá luận cấu hình mỗi máy khách chỉ chứa các dữ liệu thuộc đúng hai phân lớp. Khi mô hình phân loại các mẫu dữ liệu thuộc về các phân lớp khác với hai phân lớp thực sự, việc tính trung bình cộng các giá trị precision, recall, F1-score cho từng máy khách bị giảm đi rất nhiều lần.

*Nguồn: Báo cáo sinh viên trong dự án fl-ml trên GitHub, 2022; MIT. Môi trường: đại học, nghiên cứu.*

### Một bước huấn luyện đã bắt kịp dữ liệu mới · CN-05 (văn thật)

Việc hội tụ này càng đặc biệt hơn khi mô hình toàn cục thể hiện sự thích ứng với tập dữ liệu mới rất nhanh bằng cách thi triển một bước huấn luyện trên 20% dữ liệu kiểm tra tại máy khách. Điều này đã chứng minh được khả năng thích ứng nhanh trên tập dữ liệu mới của các thuật toán ML.

*Nguồn: Báo cáo sinh viên trong dự án fl-ml trên GitHub, 2022; MIT. Môi trường: đại học, nghiên cứu.*

### Chia năm mươi máy khách thành hai loại người dùng · CN-05 (văn thật)

Trong quá trình kiểm thử, dữ liệu kiểm tra chứa trong 50 máy khách được cấu hình để tạo ra hai loại người dùng: người dùng cục bộ và người dùng mới. Dữ liệu của người dùng cục bộ được chia như đã trình bày ở trên. Đối với người dùng mới, dữ liệu của họ được chia lại từ 25% dữ liệu tập kiểm tra sao cho phân phối của những người dùng này khác hoàn toàn với các phân phối đã tồn tại trước đó trong hệ thống.

*Nguồn: Báo cáo sinh viên trong dự án fl-ml trên GitHub, 2022; MIT. Môi trường: đại học, nghiên cứu.*

### Nhà đông con chi ít cho y tế, vì sao · GD-09 (văn thật)

Chi phí y tế cá nhân ở người có 5 đứa trẻ ở mọi khu vực là thấp nhất. Điều này có nghĩa là ở đất nước này, khi có nhiều trẻ em/ người phụ thuộc người ta thường phải chi tiêu chặt chẽ hơn, tầng lớp người này có thể là người thu nhập trung bình khá, trung bình, nghèo do đó điều kiện không cho phép họ chi quá nhiều vào Y tế.

*Nguồn: Báo cáo sinh viên trong dự án lab-01-regression trên GitHub, 2021; MIT. Môi trường: đại học, nghiên cứu.*

### Vì sao mô hình giảm hiệu suất · CN-05 (văn thật)

Về mặt lý thuyết, hiện tượng giảm hiệu suất trên dữ liệu Non-IID là do mô hình toàn cục không được huấn luyện trên một phân phối đều nên ước lượng đạo hàm trên từng batch dữ liệu không đại diện được cho đạo hàm trên toàn bộ dữ liệu. Trong quá trình kiểm thử, khi đứng trước một phân phối dữ liệu lạ, mô hình toàn cục không thể nào nắm bắt được đặc trưng dữ liệu một cách hiệu quả dẫn đến việc phân lớp không chính xác. Một cách dễ hiểu, dữ liệu kiểm thử trên các máy khách có tính cá nhân hóa cao và rất khác với những gì mô hình đã được huấn luyện trước đó nên mô hình hoạt động không tốt.

*Nguồn: Báo cáo sinh viên trong dự án fl-ml trên GitHub, 2022; MIT. Môi trường: đại học, nghiên cứu.*

### Dùng hai bộ dữ liệu để đánh giá · CN-05 (văn thật)

Khoá luận sử dụng hai tập dữ liệu MNIST và CIFAR-10 để đánh giá thuật toán đề xuất và các thuật toán được khảo sát. Bằng các đặc tính của hệ thống Horizontal FL và dữ liệu Non-IID, mỗi máy khách được cấu hình để chỉ chứa 2/10 phân lớp dữ liệu, số lượng nhãn giữa các lớp và số lượng dữ liệu giữa các máy khách là không đồng đều. Thống kê dữ liệu Non-IID được trình bày trong Bảng.

*Nguồn: Báo cáo sinh viên trong dự án fl-ml trên GitHub, 2022; MIT. Môi trường: đại học, nghiên cứu.*

### Người dùng cũ thì dùng lớp riêng của họ · CN-05 (văn thật)

Đối với người dùng cục bộ, nghiên cứu cho rằng loại người dùng này đã tồn tại đủ lâu trong hệ thống để có thể xây dựng được một lớp cá nhân hóa cho chính nó. Khi làm việc với loại dữ liệu trên máy khách của họ, hệ thống biết chính xác nên sử dụng bộ trọng số nào là phù hợp nhất.

*Nguồn: Báo cáo sinh viên trong dự án fl-ml trên GitHub, 2022; MIT. Môi trường: đại học, nghiên cứu.*

### Thêm giới tính vào biểu đồ chi phí · GD-09 (văn thật)

Sau khi phân tích tổng chi phí theo từng vùng ở mục trên, chúng ta áp thêm một đặc trưng biểu đồ phân tích - giới tính. Biểu đồ này vẫn thể hiện tổng chi phí y thế theo 4 vùng dân cư, mỗi vùng gồm hai cột nam - nữ.

*Nguồn: Báo cáo sinh viên trong dự án lab-01-regression trên GitHub, 2021; MIT. Môi trường: đại học, nghiên cứu.*

### Chính xác 74% và chạy thật còn chậm · GD-09 (văn thật)

Sử dụng thuật toán KMeans vẫn chưa mang lại độ chính xác cao, chỉ ở mức 74%. Kèm theo đó, tập dữ liệu NSL-KDD đã cũ và khó có thể nhận biết được các hình thức tấn công mới. Khả năng hoạt động thực tế khi máy chủ dự đoán dùng Python vẫn còn khá chậm.

*Nguồn: Báo cáo sinh viên trong dự án ids-machine-learning trên GitHub, 2018; MIT. Môi trường: đại học, nghiên cứu.*

### Cần bao nhiêu bộ nhớ và ổ cứng · GD-09 (văn thật)

Về dung lượng đĩa cứng cần thiết, bọn em cần lưu các tập dữ liệu, các kết quả tính toán liên quan và các file sinh ra trong quá trình huấn luyện. Do đó, chỉ cần khoảng 20GB. Tóm lại, cấu hình ước lượng của bọn em bao gồm 81.875 VRAM GPU, 25 core CPU và 20GB ổ cứng lưu trữ.

*Nguồn: Báo cáo sinh viên trong dự án fl-ml trên GitHub, 2022; MIT. Môi trường: đại học, nghiên cứu.*

### Bài đăng sáng sớm được tương tác nhiều · GD-09 (văn thật)

Trái ngược với xu hướng đăng bài, các bài đăng vào khoảng 4 đến 10 giờ sáng nhìn chung được độc giả tương tác đáng kể. Những post buổi chiều và tối thì ít dần và thấp nhất là khuya tới sáng sớm 3 giờ.

*Nguồn: Báo cáo sinh viên trong dự án RedditVNAnalysisReport trên GitHub, 2019; MIT. Môi trường: đại học, nghiên cứu.*

### Đường vân dính vào nhau vì cảm biến kém · GD-09 (văn thật)

Ta thấy được do chất lượng cảm biến hoặc quá trình đo khiến cho việc các đường vân quá gần nhau như nhập lại thành mảng lớn không rõ ràng. Ảnh có quá nhiều nhiễu khiến cho việc trích xuất thông tin gặp khó khăn.

*Nguồn: Báo cáo sinh viên trong dự án Authentication-System-Using-Fingerprint trên GitHub, 2022; Apache-2.0. Môi trường: đại học, nghiên cứu.*

### Viện phí tăng dần theo tuổi · GD-09 (văn thật)

Chi phí y tế sẽ tăng dần đều theo số tuổi của người bệnh dù có hút thuốc hay không. => số tiền viện phí tăng thêm cần bỏ ra khi khám phụ thuộc vào tuổi, hút thuốc sẽ tăng thêm số tiền cố định thay vì tỉ lệ tăng dần.

*Nguồn: Báo cáo sinh viên trong dự án lab-01-regression trên GitHub, 2021; MIT. Môi trường: đại học, nghiên cứu.*

### Chia giọng nói thành từng đoạn ngắn · GD-09 (văn thật)

Lưu ý: Theo bài báo, nhóm chia tín hiệu giọng nói thành các phần 200ms với 10ms chồng lên nhau. Đối với mỗi đoạn, SincNet thực hiện dự đoán trên bộ dữ liệu người nói. Để tính toán tỷ lệ lỗi phân loại này, nhóm lấy trung bình các dự đoán và đối với mỗi câu, nhóm chọn người nói có xác suất trung bình cao nhất.

*Nguồn: Báo cáo sinh viên trong dự án hcmus-recognition-presentation trên GitHub, 2021; MIT. Môi trường: đại học, nghiên cứu.*

### Chia hai loại máy thì sát thực tế hơn · GD-09 (văn thật)

Trong quá trình kiểm thử, việc phân chia client thành 2 đối tượng như thuật toán LG-FedAvg đi sát với thực tế và mang lại hiệu suất cao hơn so với cách kiểm thử của thuật toán FedPer. Do đó, nhóm quyết định sử dụng các huấn luyện của thuật toán FedPer và cách kiểm thử của thuật toán LG-FedAvg trong việc xây dựng thuật toán đề xuất.

*Nguồn: Báo cáo sinh viên trong dự án fl-ml trên GitHub, 2022; MIT. Môi trường: đại học, nghiên cứu.*
