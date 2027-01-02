# Văn bản tiếng Anh

Quy trình giống tiếng Việt: giọng của người viết trước, đoạn mẫu sau (`kho/tieng-anh-mau.md`), quy tắc sau cùng. `soat.py` tự nhận ra tiếng Anh. Dịch qua lại Việt – Anh: xem `dich.md`.

## Dấu hiệu

Đo trên tóm tắt bài báo và khóa luận tiếng Anh: 2.226 bài người viết, 4.800 bài do GPT, Gemini, DeepSeek, Llama viết (FAIDSet, MIT). Đây là văn học thuật, dùng cho loại khác thì coi như tham khảo. Số trong ngoặc: AI dùng gấp mấy lần người.

<!-- sinh:en -->
| Code | Sign | Rewrite |
|---|---|---|
| EN1 | Not X but Y (2,5 lần) | State Y directly |
| EN2 | One-line closer, fragment pile-up | Fold it into a sentence that carries information |
| EN3 | Fake aphorism | Replace with a concrete claim |
| EN4 | Throat-clearing | Start with the point |
| EN5 | Arguing with nobody | Cut it |
| EN6 | -ing tail after a comma (6,4 lần) | End the sentence, then say who does what |
| EN7 | AI vocabulary cluster (8,0 lần) | Use the plain word: use, strong, improve, problem, show |
| EN8 | Inflated significance (16 lần) | Keep the fact, drop the importance |
| EN9 | Vague potential and challenges (*yếu*) (8,5 lần) | Name the use, the number, the obstacle |
| EN10 | Promotional tone | Say what it is and what it has |
| EN11 | Borrowed authority | Name the source or cut it |
| EN12 | Dodging is and has (*yếu*) – tăng 5 lần khi AI sửa bài của người | is, has |
| EN13 | Assistant residue | Delete |
| EN14 | Em dash as an all-purpose joint (*yếu*) (20 lần) | Comma, colon, or a new sentence, unless the writer's own samples use it |
| EN15 | No plain connectors: so, because, but, very, just | Join ideas with so, because, but; a qualifier like quite or just is human |
| EN16 | Every sentence the same length | Let one idea run long and another stop short |
| EN17 | Not X, then Y, split over two sentences, again and again | Keep one at most; elsewhere say Y and move on |
<!-- /sinh -->

**Sửa hướng dẫn cũ theo số liệu:**

- *delve, tapestry, testament, garner, elevate, unlock* gần như không còn chênh. Gặp một từ thì để yên.
- *so, because, very, just, actually, moreover* và câu mở bằng *But* là chữ của người: AI hầu như không dùng. *However* người cũng dùng nhiều hơn. Đừng xóa.
- *leverage, robust, enhance, novel, significant, potential, addressing* mới là nhóm lệch mạnh (5–15 lần). Đổi về *use, strong, improve, new*, một con số, hoặc gọi tên việc cần giải quyết.
- **Đuôi ", …ing"** là dấu hiệu cấu trúc rõ nhất: 13% bài người viết có, bài AI 79–91%. AI sửa bài của người cũng kéo tỷ lệ này lên 37%.

## Viết lại đuôi -ing

- *The plant replaced the filter, reducing trips and improving safety.* → *The plant replaced the filter, and the drive has tripped once since then instead of five times.* (có số liệu trong nguồn)
- Không có số liệu: *The plant replaced the filter to stop the trips.*
- *She rewrote the guide, making it easier to use.* → *She rewrote the guide so that new staff could use it alone.*

## Giọng

### EN-01. Mạng xã hội: X, LinkedIn, blog ngắn
- **Cách viết:** một chuyện, kể theo thứ tự nó xảy ra; ngôi thứ nhất; câu dài nối bằng *and, but, because, so*; dừng khi hết chuyện. 0–1 hashtag, 0–1 emoji. Chuỗi bài: bài đầu đọc riêng cũng hiểu.
- **Mẫu:** *We kept blaming the load. Five overheat trips on the same drive in two weeks, always around lunch, and every time we cut the load it ran for half a day and tripped again. Then one of the older guys asked if anyone had opened the intake filter. Nobody had, because the schedule says every three months and it had only been two. It looked like felt. We cleaned it, the cell temperature dropped seven degrees, and I spent the afternoon rewriting the schedule.*

### EN-02. Email công việc
- **Cách viết:** câu đầu nói người nhận cần biết hay cần làm gì; ngày, số lượng, mã rõ ràng; một lời đề nghị, một hạn. *Hi + tên* là đủ. Bỏ *I hope this email finds you well*.
- **Mẫu:** *Hi Mark, the bearing set you quoted on 3 December (ref. 24-118) is for the old housing, so it won't fit our pump. We need the 6319 C3, two pieces, on the same terms if possible. We're shutting the line down on 20 January anyway, so anything that arrives before the 15th works for us; after that we'd have to wait until April. Could you tell me by Friday whether you have stock? If not, I'll ask our other supplier, but I'd rather keep the order in one place. Thanks, Minh*

### EN-03. README, tài liệu kỹ thuật
- **Cách viết:** câu đầu: thứ này làm gì, cho ai. Rồi cách dùng, rồi giới hạn. Nói cả điều nó không làm. Câu lệnh và tên file để trong khối mã.
- **Mẫu:** *This repo holds one skill that rewrites AI-sounding Vietnamese so it reads like the person who has to sign it. Drop the zip into your assistant's skill settings, or paste the single-file version if your tool can't take a zip. It doesn't try to beat AI detectors, and it won't invent facts to make a text feel personal: when something is missing you get a marked gap instead. The scripts need Python 3 and nothing else.*

### EN-04. Báo cáo kỹ thuật, sự cố, nghiệm thu
- **Cách viết:** thời gian, hiện tượng, số đo kèm điều kiện, việc đã loại trừ, kết luận đúng mức chắc chắn, việc còn mở. Giữ nguyên mã, đơn vị. Thì quá khứ cho việc đã làm, hiện tại cho kết luận.
- **Mẫu:** *Between 3 and 17 June the fan A drive tripped on overtemperature five times, each time between 12:00 and 15:00 with the room above 38 °C. At night, at the same 70–75% load, it ran normally, so overload was ruled out. Pressure drop across the intake filter was 180 Pa against about 60 Pa for a clean one, and after cleaning the cell temperature fell by 7 °C under the same conditions. The clogged filter is therefore the main cause. Whether the cooling fans have also weakened is still open, because we had no flow meter on site.*

### EN-05. CV, thư xin việc, giới thiệu bản thân
- **Cách viết:** việc đã làm và kết quả; nói cả chỗ từng làm dở nếu nó cho thấy mình học được gì; vị trí muốn ứng tuyển và khi nào bắt đầu được. Bỏ *passionate, results-driven, proven track record*.
- **Mẫu:** *I have spent eight years keeping a cement plant's packing line running, first on shift and since 2022 as the person who plans the shutdowns. Most of the work is drives, sensors and the PLC behind them. I'm writing about your maintenance planner posting, because planning is the part I got better at by doing it badly: our first two-week shutdown ran four days over, and the last three finished on time. I can start in March and would move to Hai Phong.*

### EN-06. Học thuật: tóm tắt, bài báo, luận văn
- **Cách viết:** hỏi ai, đo gì, được gì, chưa chắc chỗ nào. *We* dùng được. Giữ *so, because, but*. Kết quả nói đúng cỡ mẫu.
- **Mẫu:** *We asked 312 households in two communes how they handle waste; 61% had never sorted it at home. One reason may be that neither commune has a drop-off point for recyclables, so sorted waste ends up in the same truck, but the questionnaire did not ask about collection and we cannot test this here. The sample leans old. Of the respondents, 68% were over 50, because many younger people were working away when we visited. We read the result as a picture of two communes in March, not of the province.*

## Quy tắc mở rộng cho người Việt viết tiếng Anh

**Sửa** những lỗi làm người đọc vấp:

<!-- sinh:loi-anh -->
| Hay viết | Viết đúng |
|---|---|
| discuss about | discuss |
| mention about | mention |
| emphasize on | emphasize |
| contact with me | contact me |
| explain me | explain to me |
| according to me | I think / in my view |
| in my opinion, I think | I think |
| despite of | despite / in spite of |
| although … but | chỉ giữ một: although hoặc but |
| because … so | chỉ giữ một: because hoặc so |
| please kindly | please |
| revert back | reply |
| informations, equipments, advices, knowledges, softwares, feedbacks | danh từ không đếm được: bỏ -s |
| I very like | I really like |
| more better | better |
| in the last time | recently / lately |
| I am agree | I agree |
| suggest me to | suggest that I |
<!-- /sinh -->

- **Mạo từ, số nhiều, thì:** danh từ đếm được số ít cần *a* hoặc *the*; việc đã xong dùng quá khứ, đừng nhảy qua lại trong một đoạn.
- **Khuôn đề – thuyết mang sang:** *This problem we must solve soon* → *We must solve this problem soon.*
- **Hai câu nối bằng dấu phẩy:** thêm *and, so, but* hoặc chấm câu.

**Giữ** những gì làm nên giọng người viết: từ đơn giản, câu thẳng, cách kể theo thứ tự việc xảy ra. Tiếng Anh giản dị, đúng ngữ pháp đọc thật hơn tiếng Anh hoa mỹ. Chọn một kiểu chính tả Anh hoặc Mỹ rồi giữ cả bài.
