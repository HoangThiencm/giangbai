# HƯỚNG DẪN DUYỆT MA TRẬN, ĐỀ CƯƠNG VÀ ĐỀ THI
**Phiên bản: VERSION 3.1.0 (3 CHỨC NĂNG THẨM ĐỊNH, CẢNH BÁO MATHTYPE & CHUẨN XUẤT BỘ ĐỀ A4 13PT)**  
*Áp dụng: Thông tư 22/2021/TT-BGDĐT, Công văn 3280/BGDĐT-GDTrH, Công văn 7991/BGDĐT-GDTrH, Công văn 5512/BGDĐT-GDTrH, Nghị định 30/2020/NĐ-CP và Quy chế chuyên môn Trường THCS Trần Phú*

> [!NOTE]
> Bản 3.0.0 gộp bản 2.1.0 (Chuẩn hóa sư phạm & Bằng chứng truy vết) và bản 2.0.0 (Kỷ luật duyệt đề & Zero-Residue). Quy tắc "trả hồ sơ 100% khi có bất kỳ lỗi nào" của bản 2.0.0 được thay bằng 3 mức kết luận có bằng chứng.

---

## 0. MỤC ĐÍCH & 3 CHỨC NĂNG

**Thẩm định** là kiểm tra, đánh giá ma trận, đề cương và đề thi **trước khi sử dụng** để bảo đảm đúng kiến thức, đúng yêu cầu và phù hợp với học sinh.

| Chức năng | Hồ sơ bắt buộc | Thực hiện |
|---|---|---|
| **1. Thẩm định Ma trận** | Ma trận đề + Bản đặc tả | Mục II |
| **2. Thẩm định Đề cương ôn tập** | Đề cương + Ma trận/Bản đặc tả + PPCT (Phụ lục 3) | Mục III |
| **3. Thẩm định Đề thi** | Đề thi + Đáp án/HDC + Ma trận + Bản đặc tả | Mục IV (rà nhanh Mục II nếu ma trận chưa được thẩm định) |

```mermaid
flowchart LR
    MT["1. Ma trận + Đặc tả"] --> DC["2. Đề cương ôn tập"]
    MT --> DT["3. Đề thi + Đáp án/HDC"]
    PL3["PPCT - Phụ lục 3"] --> DC
    DC -.->|"Đề thi trùng nguyên văn đề cương: chỉ gợi ý"| DT
```

**Bảng nội dung thẩm định:**

| Nội dung | Kiểm tra những gì? | Chức năng |
|---|---|---|
| **Ma trận đề** | Nội dung kiến thức được kiểm tra; số câu, số điểm và tỉ lệ các mức độ nhận thức; tổng điểm, tỉ lệ có chính xác và phù hợp yêu cầu không. | 1 |
| **Bản đặc tả** | Yêu cầu cần đạt của từng nội dung, mức độ đánh giá và số câu tương ứng có rõ ràng, khớp với ma trận không. | 1 |
| **Đề cương ôn tập** | Phạm vi kiến thức đúng PPCT và ma trận; lý thuyết, công thức, ký hiệu chính xác; dạng bài và mức độ tương ứng ma trận; bài tập rõ nghĩa, có nghiệm hợp lệ; lời giải (nếu có) đúng; khối lượng vừa sức. | 2 |
| **Đề thi** | Câu hỏi có chính xác, rõ nghĩa, nằm trong phạm vi đã học; mức độ khó và khối lượng có phù hợp thời gian làm bài không. | 3 |
| **Đáp án, hướng dẫn chấm** | Đáp án có đúng, đầy đủ; điểm từng ý có hợp lý; có tính đến cách giải khác đúng của học sinh không. | 3 |
| **Sự thống nhất của bộ đề** | Ma trận – bản đặc tả – đề thi – đáp án có khớp nhau về nội dung, số câu, mức độ và điểm số không. | 3 |

*Ví dụ:* Ma trận quy định phần “Phương trình” có 2 câu, tổng 2 điểm ở mức Thông hiểu, nhưng đề chỉ có 1 câu, trị giá 1 điểm → người thẩm định phải chỉ ra và yêu cầu điều chỉnh.

---

## I. XÁC ĐỊNH BỐI CẢNH ĐẦU VÀO & THU THẬP HỒ SƠ

Trước khi thẩm định, **bắt buộc xác định 6 thông số bối cảnh** từ hồ sơ hoặc yêu cầu của giáo viên:
1. Môn học & Khối lớp.
2. Học kỳ & Loại bài kiểm tra (Thường xuyên / Giữa kỳ / Cuối kỳ).
3. Thời lượng làm bài (45 / 60 / 90 phút).
4. Hình thức (100% Tự luận / TN kết hợp TL / 100% TN).
5. Quy định tỉ lệ % và điểm số do nhà trường/tổ phê duyệt.
6. Tình trạng tệp: đủ rõ nét hay mờ/thiếu.

**Nguồn PPCT:** Phụ lục 3 – Kế hoạch giáo dục của giáo viên (CV 5512), tại `TROLYTHIEN/3_DUYET_GIAO_AN/Dau_vao/Phu-luc-3-[Mon] [Lop].docx`. Ưu tiên bản Phụ lục 3 giáo viên nộp kèm hồ sơ (nếu có). Dùng để xác định các bài/tiết nằm trong phạm vi kiểm tra (tính đến tiết kiểm tra theo PPCT).

### Nguyên tắc xử lý hồ sơ không đủ điều kiện (Inconclusive Rule)
- **Trường hợp:** tệp PDF/ảnh mờ, mất chữ, mất số đo, hình vẽ không đọc được; thiếu tệp đối chứng (thiếu ma trận/đặc tả, thiếu HDC, thiếu Phụ lục 3 khi thẩm định đề cương); ma trận và đặc tả mâu thuẫn mà không rõ bản chốt.
- **Xử lý bắt buộc:** ghi **“CHƯA ĐỦ DỮ LIỆU ĐỂ KẾT LUẬN”** cho phần bị ảnh hưởng, nêu rõ tệp/thông tin thiếu. **Tuyệt đối không tự giả định, không bịa dữ liệu.** Các phần độc lập (ví dụ tính đúng đắn khoa học của bài tập) vẫn được kiểm tra.

---

## II. CHỨC NĂNG 1 — THẨM ĐỊNH MA TRẬN & BẢN ĐẶC TẢ

1. **Tính chính xác số học của Ma trận:**
   - Tổng điểm toàn bài **bằng đúng 10,0 điểm** (hoặc thang quy định).
   - Tỉ lệ mức độ nhận thức lấy từ **hồ sơ giáo viên nộp hoặc quy định của kỳ thi** (40-30-20-10, 40-30-22,5-7,5, 70-30... tùy môn, khối, hình thức); không áp đặt cứng một cơ cấu khi chưa có văn bản căn cứ.
   - Quy tắc bất biến:
     $$\text{Tổng } \% \text{ các mức độ} = 100\%$$
     $$\sum \text{Điểm hàng ngang (chủ đề)} = \sum \text{Điểm hàng dọc (mức độ)} = \text{Tổng điểm toàn bài}$$
   - Phát hiện: lệch tổng điểm (10,25đ / 9,75đ); ô có câu nhưng trống điểm; điểm ô sai so với tổng ý con (đặc biệt câu Đúng/Sai 4 ý); mất cân đối giữa các mạch kiến thức theo GDPT 2018.
   - Nội dung kiến thức trong ma trận phải nằm trong phạm vi PPCT (Phụ lục 3) tính đến thời điểm kiểm tra.
2. **Đối soát 1-1 Bản đặc tả ↔ Khung Ma trận:**
   - Số câu/ý từng mức độ (NB, TH, VD, VDC) khớp nhau.
   - Mức độ của từng YCCĐ tương ứng đúng cột mức độ trong ma trận; YCCĐ diễn đạt rõ ràng, đo được.
   - Thang điểm và dạng câu (TN 4 lựa chọn, Đúng/Sai, Trả lời ngắn, Tự luận) đồng nhất.

---

## III. CHỨC NĂNG 2 — THẨM ĐỊNH ĐỀ CƯƠNG ÔN TẬP

1. **Phạm vi kiến thức:**
   - Đối chiếu danh mục bài/chủ đề trong đề cương với Phụ lục 3 và ma trận: **không thiếu chủ đề có trong ma trận**, không đưa nội dung ngoài phạm vi kiểm tra hoặc vượt cấp/đã giảm tải.
   - Lập bảng: `Chủ đề trong ma trận → Có trong đề cương? → Vị trí (mục/trang)`.
2. **Tính chính xác của lý thuyết:** định nghĩa, tính chất, công thức, quy tắc đúng SGK và chuẩn GDPT 2018; thuật ngữ đúng khối lớp; ký hiệu đúng (ký hiệu góc có mũ $\widehat{A}$, cung tròn, chia hết...). **Render trang gốc** để soi công thức, ký hiệu và hình vẽ.
3. **Dạng bài & mức độ:** các dạng bài trong đề cương phải bao phủ dạng câu và mức độ trong ma trận (TN, Đúng/Sai, Trả lời ngắn, Tự luận; NB → VDC).
4. **Bài tập & lời giải:** tự giải độc lập từng bài; kiểm tra đề rõ nghĩa, có nghiệm hợp lệ, hình học tồn tại; lời giải/đáp số (nếu có) đúng và đủ bước.
5. **Khối lượng & trình bày:** số lượng bài vừa sức thời gian ôn tập; sắp xếp theo chủ đề, từ dễ đến khó; chính tả, thể thức rõ ràng.
6. **Lưu ý:** Không yêu cầu đề cương trùng số liệu với đề thi. Nếu đề thi trùng nguyên văn bài trong đề cương → xếp nhóm **Gợi ý cải thiện**, không phải lỗi bắt buộc sửa.

---

## IV. CHỨC NĂNG 3 — THẨM ĐỊNH ĐỀ THI, ĐÁP ÁN & SỰ THỐNG NHẤT BỘ ĐỀ

### Bước 1: Đối chiếu Đề thi ↔ Ma trận & Bản đặc tả
- Gán từng câu vào đúng dòng chỉ mục Ma trận/Đặc tả (`SPEC_ID` / tọa độ ô).
- So độ khó thực tế với mức độ quy định: phát hiện câu ghi Thông hiểu nhưng chỉ hỏi Nhận biết, hoặc Thông hiểu nhưng đòi tư duy Vận dụng/VDC.
- Kiểm tra dạng câu, số câu, điểm từng câu khớp ma trận.

### Bước 2: Kiểm toán khoa học & sư phạm
1. **Tự giải độc lập** từng câu theo các bước học sinh phải làm; đối chiếu HDC: phát hiện đáp án sai, nhầm dấu, thiếu bước, biểu điểm chưa hợp lý; HDC có ghi chú chấp nhận cách giải khác đúng.
2. **Khoa học theo môn/lớp:**
   - Nghiệm xác định, không vô nghiệm hoặc đa nghiệm ngoài ý muốn.
   - Hình học tồn tại (bất đẳng thức tam giác, Pythagore, đồng dạng...).
   - Không dùng kiến thức/ký hiệu vượt cấp hoặc đã giảm tải.
   - Câu trắc nghiệm đơn có đúng 1 đáp án đúng, phương án nhiễu hợp lý.
3. **Sư phạm & ngữ cảnh:** trật tự câu từ dễ đến khó; ngữ liệu trong sáng, số liệu thực tế hợp lý (tránh tình huống hòa vốn/bằng nhau gây lúng túng); ước lượng thời gian từng câu phù hợp tổng thời lượng.
4. **Kỹ thuật hiển thị:** công thức, ký hiệu góc, hình vẽ phải hiển thị và in rõ (không lỗi font, mất mũ góc, ô vuông, biến dạng phân số). Không bắt buộc đổi công cụ soạn công thức nếu hiện tại in rõ.

### Bước 3: Sự thống nhất bộ đề
- Đối chiếu chéo Ma trận – Đặc tả – Đề – Đáp án về nội dung, số câu, mức độ, điểm số.
- Kiểm tra riêng đề chính thức, đề dự phòng và đề học sinh hòa nhập.

---

## V. KẾT QUẢ: PHIẾU NHẬN XÉT, GÓP Ý (MẶC ĐỊNH)

1. **Quy tắc bằng chứng truy vết (bắt buộc):**
   $$\mathbf{Vị\ trí\ nguồn} \longrightarrow \mathbf{Dữ\ liệu\ quan\ sát} \longrightarrow \mathbf{Phân\ tích\ chuyên\ môn} \longrightarrow \mathbf{Kiến\ nghị}$$
   Cấm nhận xét cảm tính, chung chung không có tọa độ và dữ liệu.
2. **Cấu trúc phiếu:**
   - (a) Thông tin hồ sơ & bối cảnh (6 thông số).
   - (b) **Những điểm đạt.**
   - (c) **Những điểm cần sửa**, tách 3 nhóm: Lỗi xác định được / Điểm cần xác minh / Gợi ý cải thiện. Có bảng câu gốc → câu đề xuất sửa khi cần.
   - (d) **Kết luận.**
3. **Ba mức kết luận:**
   - **CÓ THỂ SỬ DỤNG:** chính xác số học, khớp ma trận, khoa học đúng, không có lỗi chuyên môn.
   - **CẦN CHỈNH SỬA:** có sai sót số học, lệch mức độ nhẹ, diễn đạt, biểu điểm, lỗi hiển thị công thức... sửa nhanh được theo đề xuất trước khi in sao/phát cho học sinh.
   - **KHÔNG SỬ DỤNG (ra lại):** sai khoa học nghiêm trọng (vô nghiệm, sai kiến thức nền tảng, trắc nghiệm có 2 đáp án đúng), lệch ma trận/phạm vi trên diện rộng, ma trận sai cấu trúc trầm trọng.
   - Hồ sơ mờ/thiếu: **CHƯA ĐỦ DỮ LIỆU ĐỂ KẾT LUẬN**.
4. **Biên bản thẩm định hành chính** (chuẩn NĐ 30/2020, khung ký 3 bên: Giáo viên ra đề — Tổ trưởng chuyên môn — Ban Giám hiệu): **chỉ xuất khi Thầy/Cô yêu cầu riêng**, sau khi bảng phát hiện đã được Tổ trưởng duyệt.

---

## VI. YÊU CẦU KIỂM CHỨNG BẮT BUỘC (CHỐNG NHẬN ĐỊNH ẢO CỦA AI)

1. **Chỉ dùng hồ sơ gốc làm bằng chứng:** nhận xét của AI khác, đồng nghiệp hoặc biên bản trước đều phải kiểm tra lại từ file gốc.
2. **Chuỗi bằng chứng 5 trường:** `Tên tệp → Câu/mục → Nội dung gốc → Kết quả kiểm tra → Đề nghị xử lý`. Không đủ bằng chứng thì ghi “chưa xác định”, không đưa vào danh sách bắt buộc sửa.
3. **Minh bạch phép toán thành phần:** mọi số liệu tổng hợp phải liệt kê thành phần và phép cộng (điểm Vận dụng gồm câu nào, mỗi câu bao nhiêu điểm); tự cộng từng mạch kiến thức và từng mức độ.
4. **Đối chiếu vòng đời chỉnh sửa:** với bản điều chỉnh, lập bảng `Nhận xét lần trước → Bằng chứng gốc → Đúng/Sai → Bản mới đã xử lý chưa`. Lời nói “đã sửa” không phải bằng chứng.
5. **Render trang gốc & Cảnh báo công thức MathType (chống báo lỗi ảo):** không chỉ đọc XML/text thô. Hỗn số MTEF ($-1\frac{1}{3}$ dễ bị đọc thành $-\frac{1}{13}$), ký hiệu $\Delta$, dấu mũ góc, hình vẽ inline phải được xem trên trang đã render sang PDF/ảnh. **Lưu ý quan trọng với MathType (`.wmf`/OLE):** khi xuất `.docx` sang PDF rồi render ảnh bằng `PyMuPDF`, các font `Symbol`/`MT Extra` có thể bị rớt dấu ngoặc đơn hoặc mũ góc dù trên Word gốc vẫn hiển thị đúng. Vì vậy, **tuyệt đối không kết luận lỗi đỏ/trả hồ sơ chỉ từ ảnh render PDF của MathType**, nhưng cũng **không bỏ qua** — bắt buộc tách riêng vào mục **⚠ Cảnh báo kiểm tra trực tiếp trên Microsoft Word** (ghi rõ tệp, câu, biểu thức) để Tổ trưởng mở Word đối chiếu trực tiếp.
6. **Phân biệt điểm từng bước** với điểm cộng dồn hoặc mức Rubric; không cộng dồn mọi con số trong HDC.
7. **Kiểm toán kép tệp đầu ra:** mở lại chính file `.docx/.md` đầu ra kiểm tra từng mục trước khi báo xong.
8. **Cấm khẳng định cảm tính:** không tuyên bố “chính xác 100%”, “khớp tuyệt đối” khi chưa có bằng chứng kiểm toán.

**Kỷ luật thực chiến:**
- Trước khi kết luận “thiếu”, kiểm tra toàn bộ bảng, trang kế tiếp, ảnh inline và phần liên quan.
- Hai tài liệu lệch nhau (Ma trận vs HDC): chỉ rõ chênh lệch, đề nghị tổ thống nhất; **không tự quyết tài liệu nào phải sửa theo tài liệu nào**.
- Đề dự phòng trùng số liệu với đề chính: xếp nhóm Gợi ý cải thiện.
- Lỗi chính tả: nêu rõ từ cần sửa (sửa “thịch” thành “thịt”), không đếm cảm tính.
- Đề 100% tự luận có thể để trống cột TNKQ; không coi là lỗi.
- YCCĐ trong đặc tả không gắn câu hỏi: chưa đủ để kết luận phải xóa; xem mẫu đang áp dụng.
- Không tự thêm tên người ký, hạn nộp, trạng thái “đã duyệt” hoặc thông tin không có trong hồ sơ.
- Học sinh hòa nhập: nếu chưa có KHGDCN thì chỉ nêu nội dung cần đối chiếu, không khẳng định vừa sức/quá khó.
- Gửi bảng phát hiện để Tổ trưởng duyệt trước; CHỈ viết biên bản chính thức khi được yêu cầu.

---

## VII. TÙY CHỌN: XUẤT BỘ ĐỀ KIỂM TRA THÀNH PHẨM / TẠO ĐỀ THEO MA TRẬN ĐÃ CHỐT (ON-DEMAND)

Không nằm trong quy trình duyệt mặc định. Chỉ thực hiện khi Thầy yêu cầu riêng (xuất lại bộ đề Chính thức / Dự phòng / Dành cho HSHN sau phản biện, hoặc tạo đề mới sau khi ma trận/đặc tả đã chốt).

### Quy chuẩn kỹ thuật xuất đề kiểm tra A4 — Trường THCS Trần Phú (BẮT BUỘC):
1. **Khung tiêu đề & chân đề:** Bảng 2 cột không viền — Cột trái: `UBND XÃ XUÂN ĐÔNG` / **TRƯỜNG THCS TRẦN PHÚ** / ô đóng khung viền đen (**ĐỀ CHÍNH THỨC** | **ĐỀ DỰ PHÒNG** | **ĐỀ DÀNH CHO HSHN**); Cột phải: **ĐỀ KIỂM TRA [GIỮA/CUỐI] HỌC KỲ [1/2]** / **NĂM HỌC: 2026 - 2027** / **MÔN: [MÔN] [LỚP]** / *Thời gian: [90] phút (Không kể thời gian phát đề)*. Kết thúc phần đề bài bằng `--Hết--` căn giữa in đậm.
2. **Phông chữ, cỡ chữ & công thức OMML:**
   - Đồng nhất **Times New Roman, cỡ chữ 13pt** cho toàn bộ nội dung chữ, phương án trắc nghiệm và **100% công thức Word Equation (`m:oMath`)** (`w:sz="26"`, `w:szCs="26"`) qua `TROLYTHIEN.engine.word_math_helper` hoặc `de_cuong_docx_helper`. Cấm text Unicode chắp vá (`(x+y)/4`, `x⁴y²`, `góc M = 100°`).
   - Ký hiệu góc dùng $\widehat{...}$; bảng nối cột `Table Grid`, tiêu đề **Cột A / Cột B** nền `#F2F2F2`.
3. **Định dạng chỉ số trắc nghiệm & ý nhỏ tự luận:**
   - Toàn bộ chỉ số phương án trắc nghiệm **A.**, **B.**, **C.**, **D.** bắt buộc **in đậm** (cả dạng bảng 2–4 cột lẫn dạng hàng ngang đặt cạnh hình vẽ).
   - Toàn bộ các ý nhỏ Tự luận (`a)`, `b)`, `c)`, `d)`) bắt buộc **thụt đầu dòng 1 tab (`1,0 cm`)** so với lề câu hỏi.
4. **Định lề A4 & dàn trang chuẩn in ấn:**
   - Lề trang: **Lề trái `2,0 cm`** (đủ khoảng đóng gáy/bấm ghim, không sát mép), **Lề phải `1,5 cm`**, **Lề trên `1,0 cm`**, **Lề dưới `1,0 cm`** (vùng in `17,5 cm`).
   - Dàn trang cân đối, **phần đề bài (không đáp án) vừa khít tối đa 2 trang A4** (đề HSHN ngắn hơn gọn trong 1–2 trang A4).
5. **Quy chuẩn hình ảnh & biểu đồ (Cấm cắt xén / làm nhỏ mờ):**
   - **Bắt buộc lấy ảnh gốc nguyên bản trích xuất từ `word/media/`** trong tệp `.docx` nguồn (hoặc dựng vector 300 DPI giải tích); **tuyệt đối cấm cắt (crop) từ ảnh render PDF** gây mất tiêu đề biểu đồ hoặc giảm độ nét.
   - Kích thước chèn phải đủ lớn, dễ đọc rõ mọi chú giải và số liệu khi in A4: biểu đồ quạt tròn/cột cạnh đề **`7,0 – 7,5 cm`**, hình học cạnh đề **`5,4 – 7,0 cm`**, dải 4 hình căn giữa **`13,5 – 15,8 cm`**, hình đáp án (HDC) **`6,0 cm`**.
6. **Cấu trúc tệp xuất & đóng gói:**
   - Mỗi đề xuất đủ cả 2 định dạng **Word (`.docx`) & PDF (`.pdf`)**, tách rõ bản chỉ có đề và bản kèm đáp án (`- CO DAP AN`), kiểm tra tự động số trang PDF và soi ảnh render trực quan trước khi bàn giao.
   - Khi đóng gói tổng hợp theo kỳ thi: phân tách thành từng thư mục theo khối lớp (`TOAN 6`, `TOAN 7`, `TOAN 8`, `TOAN 9`...), bên trong chia rõ Ma trận & Đặc tả, Đề cương, Đề chính thức, Đề dự phòng, Đề hòa nhập kèm Phiếu phản biện.

---

## VIII. THỂ THỨC VĂN BẢN ĐẦU RA (NĐ 30/2020/NĐ-CP)

- Times New Roman, Unicode; cỡ chữ nội dung 13pt; space before 0pt, after 3pt; dãn dòng 1,15–1,2.
- Bảng đóng khung kín 4 cạnh, căn giữa; lề trên 20mm, dưới 20mm, trái 30mm, phải 15–20mm.
- Chữ ký điện tử (khi xuất biên bản): thư mục `TROLYTHIEN/4_DUYET_DE/Ket_qua/chu_ky/`; nền trong suốt (RGBA), mực xanh `RGB(0, 36, 150)`, 1600px (300 DPI), hiển thị rõ khi co nhỏ trong ô ký.

---

## IX. QUẢN TRỊ FILE & VỆ SINH THƯ MỤC (ZERO-RESIDUE)

- **File đầu vào:** `TROLYTHIEN/4_DUYET_DE/Dau_vao/` (hoặc `Dau_vao/[DD.MM]/`): chỉ chứa hồ sơ gốc giáo viên nộp (`.pdf`, `.docx`, `.doc`) và ảnh chữ ký gốc (`CHU KY GV/`).
- **File tạm:** ảnh render trang, text thô, cache giải toán, bản nháp → `TROLYTHIEN/TEMP/[DD.MM]/`. Cấm lưu file tạm vào `Dau_vao/` hoặc `Ket_qua/`.
- **Template đối chiếu:** `TROLYTHIEN/templates/` hoặc `TROLYTHIEN/4_DUYET_DE/templates/`.
- **File kết quả theo ngày** `TROLYTHIEN/4_DUYET_DE/Ket_qua/[DD.MM]/`:
  + Phiếu nhận xét: `Phieu_Nhan_Xet_[MaTran|DeCuong|DeThi]_[Mon]_[Lop]_[KyThi].docx` & `.md`
  + Biên bản (khi yêu cầu): `Bien_Ban_Tham_Dinh_[Mon]_[Lop]_[KyThi].docx` & `.md`
  + Đề tạo mới (khi yêu cầu): `De_Kiem_Tra_[Mon]_[Lop]_[KyThi]_Chuan_Hoa.docx`
- **Dọn rác sau khi duyệt xong:**
  ```bash
  python TROLYTHIEN/engine/clean_temp_files.py
  ```
  Xóa ảnh trang trung gian (`page_*.png`, `fixed_page_*.png`, `v*_page_*.png`), tài liệu thử (`test_*.docx/.pdf/.py`, `convert_test.ps1`), thư mục bóc tách tạm trong `Dau_vao` (`de_cuong_*_pages/`).
