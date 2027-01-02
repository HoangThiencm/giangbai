# Số liệu đối chiếu: văn người và văn AI tiếng Việt

Đo tháng 12/2026. Đọc khi phân vân một từ có phải giọng AI không, hoặc khi người dùng hỏi căn cứ.

| Bộ | Gồm | Nguồn |
|---|---|---|
| Báo | bài người viết và bài AI viết lại cùng nội dung (GPT-4o mini, Gemini 1.5 Flash, Llama, DeepSeek), mỗi bên 4.000–8.000 bài | ICCIES-2025-DetectAI/vietnamese_news_human_ai, CC BY 4.0 |
| Khóa luận | 5.181 đoạn người viết, 6.517 đoạn AI viết (GPT, Gemini, DeepSeek, Llama), 10.162 đoạn người viết rồi AI sửa | ngocminhta/FAIDSet, MIT |
| Báo 2026 | 2.080 bài người, 1.048 bài AI, không rõ mô hình; chỉ dùng để kiểm lại | kngann2201/vietnamese_news_ai_human |
| Diễn đàn | 8.000 bài Tinh tế, người viết xưng mình, em, tôi | another-symato/tinhte-raw |
| Hành chính | 5.447 chỉ thị, quyết định, công văn đã ban hành | th1nhng0/vietnamese-legal-documents, CC BY 4.0 |

**Giới hạn:** không có văn Claude và các mô hình cuối 2026, không có giáo án, email, tin nhắn. Đây là mốc tham khảo.

## Dấu hiệu lặp lại ở cả ba bộ

AI dùng gấp mấy lần người, tính theo số bài có mặt: báo / khóa luận / báo 2026.

| Dấu hiệu | Gấp |
|---|---|
| "vào ngày 12 tháng 3" (người viết "ngày 12/3") | trên 100 / 2 / trên 100 |
| "… này không chỉ…" | 51 / 43 / 10 |
| "nhấn mạnh rằng, nhấn mạnh sự, nhấn mạnh tầm…" | 39 / 28 / 24 |
| "cho thấy sự, cho thấy rằng" | 19 / 19 / 15 |
| "đòi hỏi sự" | 17 / 23 / 11 |
| "tầm quan trọng của" | 14 / 16 / 18 |
| "then chốt" | 13 / 90 / 6 |
| "không chỉ… mà còn" | 11 / 21 / 4 |
| "chỉ ra rằng" | 8 / 7 / 10 |
| đuôi ", góp phần / thể hiện / khẳng định…" | 7 / 12 / 3 |
| "đáng kể" | 7 / 8 / 4 |
| "trong việc" | 5 / 7 / 3 |
| "sâu sắc" | 5 / 10 / 3 |
| "đóng vai trò" | 4 / 9 / 2 |
| "trở thành một" | 4 / 7 / 6 |
| đuôi ", giúp / từ đó / nhằm…" | 3 / 4 / 2 |
| "một cách" + tính từ | 3 / 2 / 4 |

Đếm theo 1.000 chữ, "sự" gấp 2,9 lần ở báo và 2,4 lần ở khóa luận; "việc" gấp 2,2 và 3,0.

## Thứ người viết có mà AI bỏ

| Trên 1.000 chữ | Báo người | Báo AI | Khóa luận người | Khóa luận AI | Diễn đàn |
|---|---|---|---|---|---|
| "thì" | 1,64 | 0,23 | 0,76 | 0,03 | 10,24 |
| câu mở bằng đề rồi "thì" | 0,35 | 0,02 | 0,14 | 0,01 | 3,10 |
| "vì" | 1,46 | 0,75 | 0,84 | 0,10 | 2,17 |
| "vậy" | 0,75 | 0,35 | 0,57 | 0,06 | 1,82 |
| "nếu" | 1,00 | 0,53 | 0,51 | 0,10 | 1,88 |
| từ cuối câu (nhé, rồi, thôi, đấy…) | 0,57 | 0,13 | 0,05 | 0,01 | 3,83 |
| dấu ngoặc đơn | 4,15 | 1,00 | 8,17 | 1,30 | 6,51 |
| dấu hai chấm | 4,83 | 1,02 | 5,85 | 0,43 | 6,87 |

Từ người viết dùng nhiều hơn AI ở cả ba bộ: *vì thế, rồi, gì, thế nào, lắm, đấy, nào đó, xong, bất cứ, rất nhiều, kiểu, khá, hẳn, đâu*.

## AI sửa bài của người để lại vết gì

So đoạn khóa luận người viết với đoạn cùng loại đã nhờ AI sửa, trên 1.000 chữ (GPT / Gemini sửa):

| | Người viết | Sau khi AI sửa |
|---|---|---|
| đuôi ", giúp / góp phần / từ đó…" | 1,04 | 3,02 / 3,54 |
| "đồng thời" | 0,25 | 1,04 / 1,43 |
| "việc" | 3,72 | 7,15 / 6,43 |
| "này" | 4,43 | 6,47 / 7,14 |
| "được" | 8,77 | 11,86 / 12,13 |
| "cho phép" | 0,68 | 1,46 / 1,82 |
| "thì" | 0,76 | 0,14 / 0,14 |

Trợ lý sửa bài xong nên soi lại đúng bảy chỗ này ở bản của mình.

## Văn học thuật: người và AI đi bài khác nhau ở đâu

Tính trên 1.739 đoạn khóa luận, tóm tắt bài báo do người viết (đã bỏ các đoạn vỡ chữ khi trích từ PDF) và 5.834 đoạn AI viết, mỗi đoạn 50–260 chữ. Số là tỷ lệ đoạn có mặt.

| | Người | AI |
|---|---|---|
| Có con số | 52% | 17% |
| Có ngoặc đơn | 37% | 18% |
| Xưng em, tôi, chúng tôi, nhóm | 17% | 1% |
| Đưa ví dụ, nói rõ nghĩa ("ví dụ", "có nghĩa là", "cụ thể là") | 8% | 1% |
| "nâng cao" | 5% | 44% |
| "không chỉ… mà còn" | 2% | 37% |
| "góp phần" | 3% | 35% |
| "mở ra" (hướng đi, cơ hội) | 1% | 16% |
| "đóng vai trò" | 2% | 16% |
| Câu cuối nói lợi ích chung | 25% | 80% |

Trên 1.000 câu, số câu mở bằng "Nghiên cứu" là 18 ở người, 128 ở AI. Người mở câu bằng "Sau khi", "Vì vậy", "Từ đó", "Trong đó", "Hiện nay", "Ví dụ" nhiều hơn hẳn.

## Kho đoạn mẫu được kiểm thế nào

- Đoạn văn thật: so từng chữ với nguồn, khớp hết.
- Đoạn tự soạn: không trùng từ 8 chữ liền trở lên với các bộ văn người viết ở đầu trang, trừ lối nói cố định của tóm tắt bài báo ("đối tượng và phương pháp nghiên cứu cắt ngang").
- Hai bộ phân loại người – AI, một học từ khóa luận (đúng 98,5% trên phần để riêng), một học từ báo (97,8%), đều xếp mọi đoạn tự soạn về phía người viết. **Đây chỉ là mức sàn:** chúng học từ AI đời 2024–2025 và cho qua cả văn AI đã dọn từ sáo. Đọc bằng mắt vẫn là phép thử chính.

## Không được xác nhận: đừng tự động sửa

| Thứ hay bị coi là giọng AI | Thực tế |
|---|---|
| "rất" | Người dùng gấp 2,3–2,7 lần AI |
| "vô cùng", "hết sức", "cực kỳ" | Báo người viết dùng nhiều hơn AI |
| "chứ không" | Người dùng gấp 4 lần AI |
| Dấu hai chấm, ngoặc đơn, "…", chấm than | Người dùng nhiều hơn hẳn |
| Gạch ngang dài trong văn tiếng Việt | Báo người viết gấp gần 4 lần báo AI |
| "có thể nói", "tóm lại", "sở hữu", "được… bởi" | Ngang nhau |
| "đối với", "Với…" mở câu, "các", loại từ (cái, con, chiếc) | Ngang nhau |
| "em rất xúc động" | Ngang nhau; vẫn nên kể phản ứng cụ thể vì văn hay hơn |

Xóa sạch những thứ này làm bài **giống AI hơn**, vì văn AI vốn nhẵn.

## Nhịp câu

Hai dòng đầu chỉ tính bài từ 5 câu và 80 chữ.

| | Báo người | Báo AI | Khóa luận người | Khóa luận AI | Diễn đàn |
|---|---|---|---|---|---|
| Độ lệch độ dài câu, bài ở giữa | 0,48 | 0,29 | 0,38 | 0,17–0,23 | 0,55 |
| Mốc 1/10 thấp nhất | 0,31 | 0,20 | 0,22 | 0,10–0,15 | 0,36 |
| Câu từ 35 chữ trở lên | 30% | 41% | 43% | 26–49% | 16% |
| Câu dưới 7 chữ | 7% | 1% | 2% | dưới 1% | 14% |

Khác biệt nằm ở **độ lệch**, không ở độ ngắn. Chặt mọi câu xuống 10–20 chữ là đổi từ kiểu đều này sang kiểu đều khác. Trong 13.000 bài diễn đàn có từ ba đoạn trở lên, quá nửa không có đoạn nào mở bằng câu dưới 9 chữ.

## Mật độ số liệu

Số con số trên 100 chữ, bài từ 120 chữ trở lên: 95% bài diễn đàn dưới 8,7; 99% bài báo tài chính người viết (238 bài) dưới 8,2; 99% đoạn khóa luận dưới 12,5. Đơn vị (USD, đồng, phần trăm, %) lặp quá 4,5 lần trên 100 chữ thì gần như không gặp ở bài người viết. Bài nhận định do AI viết hay vượt cả hai mức; người trong nghề nêu đơn vị một lần rồi thôi.

Từ đệm, từ nối kiểu nói (mà, rồi, thì, hẳn, chứ, đâu, mấy, luôn, đấy, ấy) trên 1.000 chữ, mức mà 99% bài người viết nằm dưới: bài diễn đàn 84 (80–150 chữ), 73 (150–250), 63 (từ 250); bài báo 35; đoạn khóa luận 24 (80–150), 19 (từ 150). Một từ đệm như *hẳn, ngay, luôn, cứ* lặp ba lần trong một đoạn gặp ở 1% bài diễn đàn, 0,1% bài báo và khóa luận. Hai mức này chặn chiều ngược lại của giọng máy: bài được dặn "viết cho giống người" nên nêm quá tay.

Chặn từ nặng và nền tảng làm người (E5, I8): báo nhầm 0,2% bài báo, dưới 0,1% văn bản hành chính, 1,3% bài diễn đàn (phần lớn là "em ngu", "cho em hỏi ngu"), 1,1% đoạn khóa luận (gần hết do chữ vỡ khi trích từ PDF, như "ngu ồn"). Bắt sót thì nhiều: thử 19 câu hỏng mới viết, máy bắt 3/5 câu kiểu "Facebook chửi", 2/10 câu xúc phạm, 0/4 câu tối nghĩa. Vì vậy bước đọc lại và dòng "Người lạ đọc câu đầu sẽ hiểu" mới là phần chính, máy chỉ đỡ một phần.

## `soat.py` phân biệt tới đâu

Chạy trên phần dữ liệu không dùng để đặt mốc, mỗi bộ 569–1.500 bài. "Mã" gồm dấu hiệu mạnh, vừa và các chỗ lệch nhịp, khuôn. Cột cuối là công cụ của bản 3.7.1 trên cùng những bài ấy.

| Bộ | Từ 3 mã | Từ 4 mã | Bản 3.7.1 |
|---|---|---|---|
| Báo, người viết | 13% | 5% | 9% |
| Báo, AI viết lại | 87% | 75% | 73% |
| Báo 2026, người viết | 16% | 6% | 3% |
| Báo 2026, AI viết | 57% | 36% | 29% |
| Khóa luận, người viết | 6% | 2% | 5% |
| Khóa luận, GPT / Gemini / DeepSeek / Llama | 93 / 73 / 75 / 77% | 82 / 51 / 53 / 53% | 83 / 53 / 58 / 39% |
| Khóa luận người viết, GPT sửa / Gemini sửa | 13 / 8% | 4 / 2% | chưa đo |
| Diễn đàn, người viết | 6% | 3% | 4% |
| Văn bản hành chính thật (chạy với giọng HC) | 0% | 0% | 3% |

Đọc bảng theo hai chiều. Máy bỏ sót một phần tư báo AI đời 2025 và gần hai phần ba báo AI năm 2026. Bài người viết rồi nhờ AI sửa thì gần như không thấy: tỷ lệ báo động ngang với bài người viết nguyên vẹn.

## Từ hai miền và chính tả

Trong số bài có từ riêng của một miền, tỷ lệ bài lẫn cả hai miền là 8% ở báo người, 8% ở báo AI, 3% ở diễn đàn. Lẫn miền vì vậy không phải dấu hiệu AI, nhưng người viết ít khi lẫn nên vẫn đáng hỏi lại. "kĩ" có mặt ở 28% bài diễn đàn có dùng một trong hai cách viết kĩ/kỹ, ở báo AI chưa tới 1%.

## Dân trade Việt viết khác bài AI ở đâu

Quan sát bằng mắt khoảng 20 bài, không phải thống kê.

| Người thật | Bài AI cùng loại |
|---|---|
| Nói thẳng hướng: sẽ hồi về 43k2 rồi giảm tiếp | Hai kịch bản cân nhau: vượt A thì lên, mất B thì xuống |
| Nhắc lệnh đang giữ, nhắc nhận định hôm trước đúng hay trật | Bài nào cũng như bài đầu tiên |
| Giá viết tắt: 51k7, 28kxx, vùng 7x | Giá đủ số lẻ, đủ "USD" |
| Than, tiếc, khen nến đẹp, bảo người khác đứng ngoài | Trung tính từ đầu tới cuối |
| Thiếu phần này phần kia | Đủ bộ: bối cảnh, chỉ báo, vào lệnh, dừng lỗ, tỷ lệ, câu hỏi |

## Văn của chính skill lộ ở đâu (đo cho bản 4.5)

So 1.791 đoạn người viết trong kho với 124 đoạn AI soạn theo bản 4.4, tính trong từng loại văn bản rồi lấy trung bình, trên 100 chữ.

| Thói quen | Người | AI theo bản 4.4 |
|---|---|---|
| các, những | 1,67 | 0,54 |
| thực hiện, sử dụng, tiến hành, triển khai, bảo đảm | 0,62 | 0,08 |
| sự, việc | 0,79 | 0,39 |
| ngoặc đơn | 0,33 | 0,11 |
| chỗ, lúc, hôm, lần | 0,21 | 0,99 |
| chữ số | 2,2 | 4,8 |
| chữ trong một câu | 32 | 23 |

Con bot học các thói quen ấy bắt được hơn 8 phần 10 văn của bản 4.4, chỉ báo nhầm 5% văn người; bot học từ văn GPT, Gemini, DeepSeek, Llama thì gần như không bắt được. Trộn câu người với câu AI rồi chấm bằng bot đọc cả chữ: 0% chữ người thì bị báo 95%, một nửa 64%, khoảng 84% thì 20%, toàn chữ người 6%. Mức 85% của chế độ Viết cùng lấy từ đây.

Mức sàn và trần của K9, K10 lấy từ bài người viết ở diễn đàn, báo, khóa luận, văn bản hành chính: 98% bài có nhiều "và, các, những, của" hơn mức sàn, 99% có ít "chỗ, lúc, hôm, lần" hơn mức trần. Chạy lại trên 3.500 bài người viết, mỗi dấu hiệu báo nhầm khoảng 1%, nhiều nhất 3,4% ở một bộ.

**Bản 4.6** dạy thêm 1.418 đoạn người viết từ C4 tiếng Việt. Báo nhầm trên các trang bot chưa thấy: hành chính 5/600, chính luận 13/600, khoa học và giáo dục 15/600, báo chí 18/600, sinh hoạt 32/600, văn chương 7/108. Bài hỏi đáp ngắn trên diễn đàn công nghệ vẫn khó nhất, chừng 10% bị báo nhầm.

**Bản 4.7** thêm bot thứ hai cho tiếng Việt, học 8.839 đoạn văn chatbot (ChatGPT từ GPT-4 tới GPT-4.1 và o3, Gemma 4, Gemini 2.5, Grok 3 và 4, Claude, DeepSeek, Qwen; luận văn do AI viết) cùng 12.476 đoạn người viết. Chấm bài để riêng bằng cả hai bot:

| Văn AI tiếng Việt | Bản 4.6 | Bản 4.7 |
|---|---|---|
| ChatGPT | 11/865 | 660/865 |
| Gemma (mô hình mở của Google) | 28/900 | 580/900 |
| Gemini | 0/30 | 18/30 |
| Grok | 0/12 | 6/12 |
| Claude | 0/23 | 8/23 |
| Luận văn do AI viết | 1/800 | 639/800 |
| Tin báo do AI viết lại, bot chưa học loại này | 7/800 | 203/800 |

Gemini, Grok, Claude ít bài nên số chỉ để tham khảo. Chưa có nguồn mở nào cho văn tiếng Việt của GPT-5, GPT-6, Gemini 3, Grok 4.7.

Báo nhầm người viết: C4 55/3.108, diễn đàn công nghệ 42/800, báo 22/800 và 27/800, khóa luận 84/800 (đoạn sạch chữ 31/372, đoạn vỡ chữ hoặc bảng biểu 53/426). Đoạn định nghĩa, đặc tả phần mềm trong khóa luận hay bị báo nhầm.

**Bot tiếng Anh** học 6.887 bài người viết và 6.754 bài AI (RAID, FAIDSet, arena-human-preference-140k, ai-detector-benchmark-2026-09). Mô hình năm 2026 chấm kiểu để riêng: bắt 319/746; GPTZero bắt 129 trong 242 bài có điểm của chính bộ ấy, ZeroGPT 172/743. Báo nhầm 10/389 bài người viết của bộ 2026 và 25/900 bài web. Tóm tắt khoa học vẫn bỏ lọt phần lớn. Bot chưa học văn tiếng Anh của skill, nên "chưa thấy giống" không có nghĩa là bài sạch.

EN17 (vế "not X" ở câu này, vế "Y" ở câu sau, từ hai lần): gặp ở 2 trong 2.359 bài người viết.
