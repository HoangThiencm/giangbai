<!-- Sinh tự động từ các file trong thư mục này, đừng sửa tay. -->
# Kho đoạn mẫu: 33 loại văn bản, 1.929 đoạn

Mỗi loại một file: người viết đi bài thế nào, cần hỏi những gì, khung câu, đoạn mẫu, chỗ AI hay lộ. Mở nhanh: `python3 scripts/kho.py "báo cáo thực tập"`.

## Cách dùng

1. Mở đúng một loại. Bài nhiều phần (luận văn, đồ án, báo cáo dài) thì viết phần nào mở loại của phần ấy.
2. Xem **Cần có trong tay** trước. Người dùng chưa cho thì hỏi gộp một lần, và vẫn viết luôn phần viết được; chỗ thiếu để `[cần bổ sung: …]`.
3. Đọc đoạn mẫu để học cách nối câu, chỗ nói kỹ, chỗ dừng. Không chép tên, số, tình tiết, câu mở bài. Khung câu là cách đi, mỗi trang dùng một hai khung là vừa.
   Mẫu có nhiều con số vì người viết có sẵn. Bài của người dùng không có số thì kể bằng việc nhìn thấy được, **đừng thêm số cho giống mẫu**. Câu "chưa kết luận được", "có thể cao hơn thực tế" cũng chỉ viết khi đúng là vậy.
4. **Câu chữ chỉ học từ đoạn ghi *(văn thật)*.** Đoạn không ghi là do AI soạn, chỉ để xem bố cục; bắt chước nó thì bài ra mang tật của AI. `kho.py` đã cất sẵn các đoạn này, cần xem thì thêm `--mau-ai`.
   Văn thật có câu dài, có chỗ chưa gọn. Học cách nghĩ, không bắt chước chỗ lủng củng. Quy định trong đó có thể đã hết hiệu lực.
5. **Kho riêng của người dùng đứng trên kho này** (`kho-rieng.md`, cách thêm: `ho-so-giong.md`).

## Theo loại văn bản

| Loại | Mã, cũng là tên file |
|---|---|
| Bài báo khoa học, tóm tắt hội nghị, báo cáo đề tài | `bai-bao-khoa-hoc` |
| Bài đăng mạng xã hội, tự sự, chia sẻ | `bai-dang` |
| Bài văn học sinh, văn mẫu cho giáo viên | `bai-van-hoc-sinh` |
| Báo cáo công tác: tháng, quý, năm, sơ kết, tổng kết | `bao-cao-cong-tac` |
| Báo cáo khảo sát, điều tra, thí nghiệm | `bao-cao-khao-sat` |
| Báo cáo sự cố, kiểm tra kỹ thuật, nhật ký ca | `bao-cao-su-co` |
| Báo cáo thực tập, báo cáo thử việc | `bao-cao-thuc-tap` |
| Biên bản: họp, kiểm tra, nghiệm thu | `bien-ban` |
| Công văn, thông báo, trả lời công dân | `cong-van-thong-bao` |
| Đề án, phương án, thuyết minh dự án, kế hoạch kinh doanh | `de-an-thuyet-minh` |
| Đồ án công nghệ thông tin, phần mềm | `do-an-cntt` |
| Đồ án kỹ thuật: điện, tự động hóa, cơ khí, xây dựng | `do-an-ky-thuat` |
| Đơn từ, thư xin việc, CV | `don-tu-cv` |
| Email, tin nhắn, báo cáo nội bộ, đề xuất | `email-noi-bo` |
| Giáo án, kế hoạch bài dạy, lời giảng | `giao-an` |
| Hướng dẫn sử dụng, quy trình, tài liệu đào tạo | `huong-dan-quy-trinh` |
| Bản kiểm điểm, nghị quyết chi bộ, tự nhận xét đánh giá | `kiem-diem-chi-bo` |
| Luận văn, luận án, khóa luận: kết luận, hạn chế, lời cảm ơn, tóm tắt | `luan-van-ket-luan` |
| Luận văn, luận án, khóa luận: phương pháp, kết quả, bàn luận | `luan-van-ket-qua` |
| Luận văn, luận án, khóa luận: phần mở đầu | `luan-van-mo-dau` |
| Luận văn, luận án, khóa luận: tổng quan và cơ sở lý thuyết | `luan-van-tong-quan` |
| Nhận xét học sinh, nhắn phụ huynh, họp phụ huynh | `nhan-xet-phu-huynh` |
| Bản tường trình, thư tư vấn luật, văn bản trình bày ý kiến | `phap-ly` |
| Phát biểu, tham luận, lời chào mừng | `phat-bieu` |
| Sáng kiến kinh nghiệm, báo cáo chuyên đề | `sang-kien` |
| Phân tích tài chính, thuyết minh số liệu, thư đòi nợ | `tai-chinh-ke-toan` |
| Thư khách hàng, chào hàng, xin lỗi, giới thiệu sản phẩm | `thu-khach` |
| Văn tiếng Anh các loại | `tieng-anh-mau` |
| Tiểu luận, bài thu hoạch | `tieu-luan-thu-hoach` |
| Tin, bài phản ánh, phóng sự, bình luận | `tin-bai-bao` |
| Tờ trình, kế hoạch, chỉ thị | `to-trinh-ke-hoach` |
| Tin tuyển dụng, thư từ chối ứng viên, đánh giá nhân viên | `tuyen-dung-nhan-su` |
| Tuyên truyền, cảnh báo, vận động, loa truyền thanh | `tuyen-truyen` |

## Văn thật theo môi trường

Ngoài đoạn mẫu trong file của từng loại, thư mục `them/` có 1.780 đoạn người ta viết thật, đoạn nào cũng ghi nơi nó ra đời.

- Chạy được mã: `python3 scripts/kho.py "báo cáo sự cố" --ve "nhà máy nhiệt điện"`. Sau `--ve` là tên nơi, gọi như ngoài đời cũng được, hoặc vài chữ về việc đang viết, hoặc file bài đang viết. Không ghi `--ve` thì mỗi giọng của loại ấy một đoạn.
- Không chạy được mã: trong `them/`, mở file mang mã loại ở tên, tìm dòng `Môi trường: nhà máy`, đọc chừng năm đoạn gần việc nhất, đoạn mang mã giọng của loại ấy (dòng **Giọng** đầu file loại) đọc trước. Đừng đọc cả file.
- Đúng loại mà không có đúng nơi thì lấy đoạn cùng loại ở nơi gần nhất, rồi đổi từ ngữ theo nơi của người dùng.

| Môi trường | Số đoạn | Nằm nhiều nhất ở |
|---|---|---|
| đại học, nghiên cứu | 213 | `do-an-cntt` 27, `luan-van-ket-qua` 27, `luan-van-mo-dau` 24, `bai-bao-khoa-hoc` 21, `do-an-ky-thuat` 20, `luan-van-ket-luan` 14 |
| công nghệ thông tin | 210 | `email-noi-bo` 82, `bai-dang` 32, `bao-cao-su-co` 25, `tieng-anh-mau` 14, `huong-dan-quy-trinh` 13, `thu-khach` 8 |
| trường học | 128 | `giao-an` 19, `nhan-xet-phu-huynh` 18, `huong-dan-quy-trinh` 14, `bao-cao-khao-sat` 13, `kiem-diem-chi-bo` 11, `sang-kien` 11 |
| nông nghiệp, nông thôn | 97 | `bao-cao-cong-tac` 23, `huong-dan-quy-trinh` 17, `bao-cao-khao-sat` 14, `de-an-thuyet-minh` 8, `tin-bai-bao` 6, `bien-ban` 5 |
| điện lực, năng lượng | 89 | `huong-dan-quy-trinh` 21, `bien-ban` 17, `bao-cao-cong-tac` 9, `do-an-ky-thuat` 9, `de-an-thuyet-minh` 8, `bao-cao-khao-sat` 6 |
| cộng đồng mạng | 82 | `bai-dang` 26, `email-noi-bo` 26, `tieng-anh-mau` 21, `tieu-luan-thu-hoach` 8, `bao-cao-thuc-tap` 1 |
| bệnh viện, y tế | 80 | `huong-dan-quy-trinh` 17, `to-trinh-ke-hoach` 15, `bao-cao-khao-sat` 12, `bao-cao-cong-tac` 6, `cong-van-thong-bao` 5, `bien-ban` 4 |
| gia đình, đời sống | 71 | `bai-dang` 44, `huong-dan-quy-trinh` 10, `don-tu-cv` 9, `phat-bieu` 5, `bao-cao-khao-sat` 1, `bao-cao-thuc-tap` 1 |
| doanh nghiệp, thương mại | 70 | `tai-chinh-ke-toan` 17, `bao-cao-cong-tac` 8, `luan-van-tong-quan` 8, `bien-ban` 7, `bao-cao-thuc-tap` 6, `to-trinh-ke-hoach` 6 |
| thuế, hải quan | 63 | `thu-khach` 34, `huong-dan-quy-trinh` 6, `cong-van-thong-bao` 5, `don-tu-cv` 5, `phap-ly` 5, `tai-chinh-ke-toan` 4 |
| xây dựng, nhà đất | 58 | `huong-dan-quy-trinh` 12, `bien-ban` 8, `cong-van-thong-bao` 8, `bao-cao-cong-tac` 7, `to-trinh-ke-hoach` 6, `bao-cao-khao-sat` 5 |
| xã, phường, thôn | 57 | `bao-cao-khao-sat` 12, `phap-ly` 11, `huong-dan-quy-trinh` 8, `phat-bieu` 8, `kiem-diem-chi-bo` 4, `tuyen-dung-nhan-su` 4 |
| nhà máy, an toàn lao động | 56 | `bao-cao-su-co` 16, `bao-cao-khao-sat` 14, `cong-van-thong-bao` 5, `huong-dan-quy-trinh` 5, `bien-ban` 4, `de-an-thuyet-minh` 4 |
| cơ quan nhà nước | 55 | `kiem-diem-chi-bo` 14, `tieng-anh-mau` 9, `tuyen-dung-nhan-su` 7, `bien-ban` 6, `bao-cao-cong-tac` 4, `to-trinh-ke-hoach` 4 |
| giao thông, vận tải | 55 | `tieng-anh-mau` 18, `bao-cao-su-co` 7, `bien-ban` 7, `huong-dan-quy-trinh` 6, `cong-van-thong-bao` 4, `de-an-thuyet-minh` 4 |
| lao động, bảo hiểm | 52 | `thu-khach` 10, `bao-cao-khao-sat` 7, `cong-van-thong-bao` 7, `huong-dan-quy-trinh` 7, `tuyen-dung-nhan-su` 5, `kiem-diem-chi-bo` 3 |
| văn hóa, du lịch, thể thao | 48 | `bai-dang` 13, `de-an-thuyet-minh` 7, `bao-cao-cong-tac` 5, `to-trinh-ke-hoach` 5, `bao-cao-khao-sat` 4, `tin-bai-bao` 4 |
| môi trường, thiên tai | 47 | `bao-cao-khao-sat` 12, `bao-cao-su-co` 12, `de-an-thuyet-minh` 6, `cong-van-thong-bao` 3, `huong-dan-quy-trinh` 3, `bao-cao-cong-tac` 2 |
| ngân hàng, tài chính | 45 | `tai-chinh-ke-toan` 17, `cong-van-thong-bao` 7, `huong-dan-quy-trinh` 5, `bao-cao-cong-tac` 4, `luan-van-tong-quan` 2, `phap-ly` 2 |
| tòa án, tư pháp | 43 | `phap-ly` 26, `bao-cao-cong-tac` 4, `bien-ban` 2, `cong-van-thong-bao` 2, `tuyen-dung-nhan-su` 2, `bao-cao-khao-sat` 1 |
| công an, quân đội, chữa cháy | 38 | `bao-cao-su-co` 10, `huong-dan-quy-trinh` 8, `bao-cao-khao-sat` 6, `bao-cao-cong-tac` 3, `phap-ly` 2, `tin-bai-bao` 2 |
| báo chí, xuất bản | 34 | `bao-cao-khao-sat` 8, `cong-van-thong-bao` 4, `de-an-thuyet-minh` 4, `bai-bao-khoa-hoc` 3, `tieng-anh-mau` 3, `to-trinh-ke-hoach` 3 |
| công đoàn, đoàn thể | 33 | `bao-cao-cong-tac` 12, `tuyen-truyen` 7, `cong-van-thong-bao` 4, `bao-cao-khao-sat` 3, `huong-dan-quy-trinh` 2, `kiem-diem-chi-bo` 1 |
| chi bộ, Đảng | 31 | `kiem-diem-chi-bo` 15, `bao-cao-cong-tac` 6, `huong-dan-quy-trinh` 4, `bao-cao-khao-sat` 2, `cong-van-thong-bao` 2, `phat-bieu` 1 |
| văn học | 25 | `bai-van-hoc-sinh` 25 |

## Không thấy loại của mình: chọn theo việc văn bản phải làm

| Văn bản phải làm việc gì | Mở |
|---|---|
| Kể lại chuyện đã xảy ra cho người không có mặt | `bao-cao-su-co`, `phap-ly`, `bien-ban` |
| Báo con số và giải thích chỗ lệch | `bao-cao-cong-tac`, `tai-chinh-ke-toan` |
| Xin người khác quyết một việc | `to-trinh-ke-hoach`, `email-noi-bo` |
| Chứng minh vì sao phải làm, vì sao chọn cách này | `de-an-thuyet-minh`, `do-an-ky-thuat` |
| Trình bày điều mình tìm ra | `luan-van-ket-qua`, `bao-cao-khao-sat`, `bai-bao-khoa-hoc` |
| Giải nghĩa điều khó cho người mới | `luan-van-tong-quan`, `huong-dan-quy-trinh` |
| Dặn người khác làm đúng | `huong-dan-quy-trinh`, `tuyen-truyen` |
| Từ chối, xin lỗi, nhắc nợ, báo tin không vui | `thu-khach`, `tai-chinh-ke-toan`, `tuyen-dung-nhan-su` |
| Nhận xét một người | `nhan-xet-phu-huynh`, `tuyen-dung-nhan-su` |
| Nói về mình, nhận phần chưa tốt | `kiem-diem-chi-bo`, `bao-cao-thuc-tap`, `don-tu-cv` |
| Nói trước đám đông | `phat-bieu` |
| Kể chuyện, nêu ý kiến | `bai-dang`, `tin-bai-bao`, `bai-van-hoc-sinh` |

## Nguồn

- **1.805 đoạn văn thật**, viết trước khi có ChatGPT (30/11/2022), đoạn nào cũng ghi nguồn. Chép nguyên văn, chỉ che tên riêng và sửa lỗi gõ thấy rõ. Hơn nửa là văn bản và tin thời sự của cơ quan nhà nước, tổ chức Đảng, đoàn thể, loại không thuộc đối tượng bảo hộ quyền tác giả (Điều 15 Luật Sở hữu trí tuệ, Điều 8 Nghị định 17/2023/NĐ-CP). Phần còn lại lấy từ nguồn mở: thảo luận, báo cáo, blog trên GitHub, học liệu VOER, Wikibooks, trang thảo luận Wikipedia, Stack Exchange, arXiv, báo cáo của cơ quan liên bang Hoa Kỳ, tác phẩm hết hạn bảo hộ. Giấy phép của từng đoạn ghi ở dòng nguồn; dùng lại đoạn CC BY-SA thì giữ nguyên giấy phép ấy.
- **124 đoạn còn lại do AI soạn** theo cách đi bài thấy được khi đọc văn người viết, rồi đối chiếu số đo (`so-lieu-doi-chieu.md`). Phần luận văn, đồ án, báo cáo có văn người viết để đối chiếu; email, giáo án, biên bản, nhận xét học sinh thì chưa có bộ nào để đo, soạn theo hiểu biết chung. Tên người, địa danh, con số trong đó đều giả.
- Văn có bản quyền mà tác giả chưa cho phép thì kho không chép: đa số luận văn, bài báo, bài đăng cá nhân, văn bản nội bộ công ty. Muốn AI học từ những bài ấy thì thêm bài của chính mình vào kho riêng.
