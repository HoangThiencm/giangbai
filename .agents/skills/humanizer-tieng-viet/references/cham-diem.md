# Chấm và Truy nguồn

Dùng khi người dùng hỏi "bài này có giống AI không", "chấm xem", "AI nào viết bài này". Không viết lại bài, trừ khi được nhờ.

## Trước hết: chấm được tới đâu

Đo trên bài chưa dùng để đặt mốc (`so-lieu-doi-chieu.md`): `soat.py` thấy từ 4 mã trở lên ở 75% báo AI và 5% báo người viết; ở khóa luận là 51–82% và 2%. **Bài người viết rồi nhờ AI sửa thì gần như không thấy (2–4%).** Vì vậy:

- Điểm thấp không có nghĩa là người viết. Điểm cao không chứng minh ai đã dùng AI.
- Không dùng kết quả để trừ điểm học sinh, kỷ luật nhân viên hay buộc tội ai. Người dùng định làm vậy thì nói thẳng điều này và gợi ý cách khác: hỏi em ấy về bài, xem nháp, cho viết lại một đoạn tại chỗ.
- Bài dưới 120 chữ: không cho điểm, chỉ nêu dấu hiệu.

<!-- gon:cham -->
## Hai con số, không gộp một

**1. Từ ngữ (0–100).** Điểm thô: mỗi chỗ nhóm H 10 điểm; A hoặc E1 6 điểm; B, C, D, E2–E4, F, G, K 3 điểm; dấu hiệu *yếu* 1 điểm. Điểm = điểm thô × 300 / số chữ, tối đa 100; cộng 10 nếu nhịp đều (B3). Bỏ qua trích dẫn, tên riêng, thể thức, thuật ngữ, quy ước của văn bản hành chính và Đảng.

**2. Khung và nhịp (0–13).** Số dấu hiệu nhóm I có mặt, kèm mã. 0–2: chưa thấy khung máy. 3–5: khung còn giọng máy dù từ ngữ sạch, nên Sửa sâu. Từ 6: gần như nguyên khung AI.

| Điểm từ ngữ | Đọc là | Gợi ý |
|---|---|---|
| 0–20 | Sạch từ sáo | Xem khung và nhịp rồi mới nói; **không kết luận được ai viết** |
| 21–45 | Có vài dấu vết | Sửa thường |
| 46–70 | Giọng AI rõ | Sửa thường, đoạn nào dày thì Sửa sâu |
| 71–100 | Gần như nguyên văn AI | Sửa sâu |

Hai lần chấm một bài có thể lệch vài điểm, nên báo theo khoảng ("khoảng 55–60") và luôn kèm chỗ tìm thấy.
<!-- /gon -->

`python3 scripts/soat.py bai.txt` tính sẵn phần điểm từ ngữ máy thấy được; dấu hiệu phải đọc mới thấy thì cộng thêm bằng tay. Chạy thêm `python3 scripts/may_do.py bai.txt`: bot nói bài giống văn qua skill hay giống văn chatbot. Ghi kết quả ấy thành một dòng riêng, đừng cộng vào điểm; đoạn khóa luận, đặc tả kỹ thuật hay bị bot báo nhầm.

Chi tiết và số liệu cụ thể **không phải** bằng chứng người viết: AI được cấp dữ liệu cũng viết ra số cụ thể.

## Mẫu báo cáo Chấm

```
Từ ngữ: khoảng 55–60/100 (giọng AI rõ)
Khung và nhịp: 4/13 (I1, I2, I3, I10)

Tìm thấy, mạnh trước:
- A1 "không chỉ… mà còn": đoạn 1, 2, 4
- A7 mở bài: "Trong bối cảnh xã hội hiện đại ngày nay…"
- C1 "đóng vai trò quan trọng": đoạn 2, 3
- K1 đuôi ", giúp…", ", từ đó…": 5 câu

Nên sửa trước: mở bài, kết bài, rồi các đuôi phẩy.
```

Rồi hỏi một câu: có muốn sửa luôn không.

## Mẫu báo cáo Truy nguồn

```
Từ ngữ: khoảng 70–75/100

Nghiêng về: kiểu văn ChatGPT, độ tin cậy vừa
Căn cứ: G1 lời mở "Chắc chắn rồi! Dưới đây là…"; bốn đề mục gắn emoji;
A1 ba lần; H4 kết bằng "Nếu bạn muốn, mình có thể viết thêm…"
Khả năng khác: Copilot, thấp hơn vì không có dấu trích nguồn.

Đây là suy đoán theo thói quen viết, không chứng minh ai đã viết hay
dùng công cụ nào.
```

Độ tin cậy: thấp (1–2 thói quen của một nhóm), vừa (từ 3, không mâu thuẫn nhóm khác), cao (có dấu vết kỹ thuật riêng như `oaicite`, `<think>` cùng nhiều thói quen). Trộn lẫn hoặc quá ít thì nói "không đủ căn cứ để đoán".

## Lặp đến khi sạch

Soát → sửa → soát lại. Dừng khi điểm từ ngữ dưới 20 **và** đạt mức đổi của Sửa sâu (nếu bản gốc do AI viết), hoặc sau 3 vòng. Báo điểm từng vòng trên một dòng rồi đưa bản cuối.
