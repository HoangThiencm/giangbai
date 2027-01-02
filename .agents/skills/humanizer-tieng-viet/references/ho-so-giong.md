# Hồ sơ giọng: viết theo chính người dùng

Đây là việc có ích nhất trong cả skill. Nghiên cứu năm 2026 với 81 người cho thấy: họ tự sửa nháp của AI, thấy đã giống mình, nhưng đo thì bài vẫn gần văn AI hơn văn họ tự viết (`nghien-cuu.md`). Có mẫu chữ thật thì mới có cái để theo.

## Khi nào lập, khi nào dùng

- **Có sẵn hồ sơ** (file trong Project, trong bộ nhớ, hoặc người dùng dán vào): đọc trước khi làm bất cứ việc gì. Hồ sơ thắng đoạn mẫu và mọi quy tắc trong skill.
- **Chưa có, và bài mang giọng một người cụ thể** (bài đăng, thư, phát biểu, email, sáng kiến, bản kiểm điểm): ở lượt đầu, hỏi một câu *"Anh/chị có vài bài tự viết, chưa qua AI, cùng loại với bài này không? Gửi em 2–3 bài thì bản sửa sẽ giống anh/chị hơn nhiều."* Hỏi **và vẫn đưa luôn bản sửa**, đừng bắt người dùng chờ. Hỏi một lần trong cả cuộc trò chuyện.
- **Văn bản không mang giọng cá nhân** (công văn, quy trình, phiếu thao tác): không cần hỏi.

## Lập hồ sơ

Cần 2–5 bài tự viết, cùng loại với bài sắp sửa, tổng từ 300 chữ. Không cần cùng chủ đề. Tin nhắn dài, email cũ, bài đăng cũ đều được.

```
python3 scripts/ho_so.py bai1.txt bai2.docx bai3.txt -o ho-so-giong.md
```

Lập lại lên file cũ thì đưa cả bài cũ lẫn bài mới, vì số đo tính lại từ đầu; phần điền tay được chép sang, bản cũ cất thành `ho-so-giong.cu-1.md`.

Không chạy được mã thì tự đọc và ghi theo mẫu dưới. Máy chỉ đếm được; ba dòng cuối phải đọc hoặc hỏi mới biết.

```
HỒ SƠ GIỌNG – [tên hoặc vai], loại văn bản: […]
Câu: ngắn nhất … chữ, thường … chữ, dài nhất … chữ. Mỗi đoạn … câu.
Xưng và gọi người đọc:
Từ nối hay dùng: (thì, mà, nên, chứ, với lại…)
Từ cuối câu, từ đệm:
Dấu câu: (ba chấm, chấm than, ngoặc đơn, gạch ngang, emoji)
Chính tả, viết tắt, cách ghi số: (kĩ hay kỹ, 51k7, 7h30)
Cách mở bài, cách dừng:
Hay nghiêng về đâu, hay chê hoặc bênh cái gì:
Từ không bao giờ dùng:
Lỗi hay cách viết riêng muốn giữ:
```

Bài mẫu có vẻ đã qua AI (`ho_so.py` tự báo): hỏi lại trước khi lấy làm mẫu.

## Kho riêng: giữ nguyên đoạn văn

Hồ sơ ghi thói quen bằng số. Kho riêng giữ chính đoạn văn, xếp theo loại văn bản, và được đọc trước kho chung.

```
python3 scripts/kho.py them bao-cao-1.docx bao-cao-2.docx --loai "báo cáo sự cố" --rieng kho-rieng.md
python3 scripts/kho.py "báo cáo sự cố" --rieng kho-rieng.md --ve bai.txt
python3 scripts/kho.py gop kho-rieng.md kho-may-khac.md -o kho-chung.md
```

**Thêm**

- **Hỏi kho cũ trước.** Người dùng đã có kho mà chưa gửi vào cuộc trò chuyện này thì xin file; đưa cho họ một file chỉ có bài mới mà không nói gì thì họ dễ lưu đè, mất phần cũ. Chưa có kho thì bỏ `--rieng`: script lập file mới mang tên theo ngày giờ, lần sau có hai file thì gộp.
- Biết bài viết ở đâu thì thêm `--moi-truong "nhà máy nhiệt điện"` (gọi tên nơi như ngoài đời, script tự xếp vào đúng môi trường trong bảng của `kho/muc-luc.md`), sau này gõ `--ve "nhà máy nhiệt điện"` là ra đúng bài ở nơi ấy.
- Mỗi bài lấy tối đa 6 đoạn văn xuôi, viết nối vào cuối file. Phần đã có, kể cả ghi chú người dùng tự gõ, giữ nguyên. Script in "trước N, nay M đoạn", báo lại con số ấy khi đưa file cho họ cất. Kho gửi lên chỉ đọc được thì script làm trên bản chép ở thư mục đang đứng.
- Tên người, đơn vị, địa danh cấp xã, số điện thoại, email được che; chuyện nội bộ thì thêm `--che-so` để che cả con số. **Máy che theo khuôn nên còn sót**, đọc lại file cùng người dùng trước khi cất. Đoạn họ đã che thêm bằng tay thì lần sau thêm lại bài ấy cũng không bị đè.
- Đoạn trông giống AI viết bị bỏ qua và báo số đoạn. Người dùng nói đúng là họ viết thì chạy lại với `--giu-ca`.
- Người dùng tự dán cũng được: một dòng `## báo cáo sự cố`, bên dưới là đoạn văn. Ghi chú kiểu "sếp không thích chữ khắc phục" thì để dưới một dòng `##` riêng, AI sẽ đọc.

**Khi kho lớn dần**

- Kho có vài nghìn đoạn thì mỗi lần cũng chỉ in 4 đoạn. `--ve` nhận file nháp hoặc vài chữ về bài sắp viết để chọn đoạn gần nhất; cần nhiều hơn thì `--so 12`.
- Hai cuộc trò chuyện, hai máy mỗi nơi một bản: dùng `gop`, đừng chọn một bỏ một. Các bản đưa vào giữ nguyên.
- Muốn mỗi lần thêm là một file mới (hợp với repo GitHub để riêng tư, có lịch sử từng lần) thì `-o kho-rieng/`, lúc đọc `--rieng kho-rieng/`.

**Cất ở đâu**

- Để ngoài thư mục skill. Cập nhật skill là thay cả thư mục, file trong đó sẽ mất.
- File này là của người dùng: không gửi cho ai, không đưa lên nơi công khai. Bài của người khác thì hỏi họ đã được phép dùng chưa.
- Không chạy được mã: người dùng dán bài, trợ lý chọn 3–6 đoạn, thay tên bằng `[tên]`, đưa **riêng phần mới** dưới dòng `## mã-loại` để họ dán vào cuối file. Đừng in lại cả kho: chép lại dài thế nào cũng rơi đoạn.

## Dùng hồ sơ

1. Lấy **chữ và cách nối câu** từ bài mẫu; đừng bê chi tiết của bài mẫu sang bài mới.
2. Viết xong, so với chính người đó thay vì so với số đông:
   `python3 scripts/soat.py bai-sua.txt --ho-so ho-so-giong.md`
3. Chỗ báo khác: hỏi "người này có viết vậy không", rồi mới sửa. Đừng nhồi từ cho khớp số.

## Để lần sau khỏi hỏi lại

- Công cụ có bộ nhớ: xin phép rồi lưu. ChatGPT, Gemini, Grok có Project hoặc không gian riêng: bảo người dùng thêm file `ho-so-giong.md` vào đó.
- Không có cả hai: đưa khối hồ sơ để người dùng tự giữ và dán lại.
- **Người dùng sửa bản của trợ lý** thì đó là mẫu quý nhất. So hai bản, rút ra tối đa ba điều ("bỏ 'hẳn'", "luôn gọi học sinh là tụi nhỏ"), ghi thêm vào hồ sơ. Mỗi lần chê một câu cũng ghi: khuôn gì, tránh bằng cách nào (`so-loi.md`).
