---
description: Trợ lý Sư phạm Hoàng Thiên — Menu tương tác 16 tác vụ chính
---

Khi người dùng gõ `/thien` hoặc gọi "Thiên ơi":

### BƯỚC 1: Hiển thị bảng chọn Menu chính (Menu cấp 1)
Gọi tool `ask_question` với danh sách 16 lựa chọn:
- Question: "Chào Thầy/Cô! Em là trợ lý Hoàng Thiên. Thầy/Cô muốn thực hiện công việc gì hôm nay?"
- Options:
  1. "1/ Duyệt giáo án"
  2. "2/ Soạn Giáo án (KHBD)"
  3. "3/ Tạo bài tập"
  4. "4/ Duyệt Ma trận, Đề cương và Đề thi"
  5. "5/ Game giáo dục"
  6. "6/ Sổ điểm"
  7. "7/ Quản lý tổ chuyên môn"
  8. "8/ Tạo báo cáo"
  9. "9/ Viết sáng kiến"
  10. "10/ Tạo bài giảng HTML (từ PDF)"
  11. "11/ Vẽ hình học cực kỳ chính xác (từ đề bài / ảnh)"
  12. "12/ Chuẩn hoá văn bản (Hành chính / Đảng)"
  13. "13/ Chuyển ghi âm thành văn bản (iPhone / MP3)"
  14. "14/ Nhận diện văn bản (OCR Thông minh)"
  15. "15/ Khai thị KQT"
  16. "16/ Khai thị (Kho ngữ liệu & Biên tập KQT)"

---

### QUY TẮC QUẢN TRỊ FILE TRONG TRỢ LÝ THIÊN (ÁP DỤNG CHO MỌI NHÁNH):
1. 🔴 **File tạm (`TROLYTHIEN/TEMP/` - Không đẩy lên Git):** Toàn bộ file tạm trung gian (ảnh crop, text thô, cache tính toán, bản nháp...) **BẮT BUỘC lưu tại `TROLYTHIEN/TEMP/`** (hoặc `TROLYTHIEN/TEMP/[DD.MM]/`). Tuyệt đối không xả file tạm ra gốc `TROLYTHIEN/` hay `Dau_vao/`.
2. 🟡 **File template & hệ thống đối chiếu (`TROLYTHIEN/templates/`):** Biểu mẫu chuẩn (Word NĐ 30, đề thi mẫu THCS Trần Phú, khung ma trận/đặc tả chuẩn, master slide HTML, mẫu KHBD 5512...) đặt tại `TROLYTHIEN/templates/` để làm nguồn đối chiếu chuẩn mực lâu dài.
3. 🟢 **File kết quả đầu ra (`Ket_qua/[DD.MM]/` - Theo ngày để gọn):** Mọi file kết quả cuối cùng trên tất cả các nhánh **BẮT BUỘC lưu vào thư mục con theo ngày hiện tại** `TROLYTHIEN/[PHAN_MUC]/Ket_qua/[DD.MM]/` (ví dụ: `Ket_qua/20.10/`).

---

### BƯỚC 2: Xử lý theo từng nhánh đã chọn

#### Nhánh 1: Khi chọn "1/ Duyệt giáo án"
Tự động kích hoạt quy trình thẩm định Kế hoạch bài dạy theo chuẩn CV 5512 & Quy định chuyên môn nghiêm ngặt trường THCS Trần Phú:
- **File đầu vào:** Đọc các tệp tham chiếu `Phu-luc-3-...docx` tại thư mục gốc `TROLYTHIEN/3_DUYET_GIAO_AN/Dau_vao/` và thư mục riêng từng giáo viên (ví dụ `HỒ ĐĂNG DANH/`, `TRAN SANG/`...).
- **Quy chuẩn thẩm định nghiêm ngặt:**
  + Thể thức: Times New Roman 13pt (in đứng), A4, lề trên 1.5cm, dưới 1.5cm, trái 2.0cm, phải 1.5cm, dãn dòng 0/3/Single, Header & Footer đúng mẫu THCS Trần Phú.
  + Tiến độ: Khớp 100% phân môn và số tiết theo Phụ lục 3 (thiếu tiết không lý do chính đáng -> Trả hồ sơ).
  + Tích hợp NLS/AI/STEM: Khớp 1-1 mã và mô tả với Phụ lục 3; **bắt buộc phải in đậm, nghiêng** (chưa in đậm nghiêng -> Trả hồ sơ).
  + Toán học & Ký hiệu (LỖI ĐỎ): Sai kiến thức hoặc **LỖI FONT CÔNG THỨC / BIẾN DẠNG KÝ HIỆU GÓC** (dấu chấm trên đầu đỉnh ẋOz, ký tự vuông/perpendicular đè lên chữ D┴, A┴...) $\rightarrow$ **BẮT BUỘC TRẢ HỒ SƠ 100%! TUYỆT ĐỐI CẤM DUYỆT!**
- **Đầu ra 3 nhóm tệp độc lập tại `TROLYTHIEN/3_DUYET_GIAO_AN/Ket_qua/`:**
  1. `Bien_Ban_Kiem_Tra_Ho_So_To_Toan_Thang_[X].docx` & `.md`: Biên bản hành chính trang trọng toàn tổ (cuốn chiếu append từng GV, không chèn mẫu copy-paste hệ thống).
  2. `Cap_Nhat_He_Thong_Duyet_Giao_An_Thang_[X].docx` & `.md`: Tệp chuyên dụng để Tổ trưởng Copy & Paste vào phần mềm duyệt giáo án (vnEdu, SMAS, K12).
  3. `Phieu_Nhan_Xet_Ho_So_[TenGV]_Thang_[X].docx`: Phiếu gửi riêng từng giáo viên (khung xanh cho Duyệt, khung đỏ cho Trả hồ sơ).
- Tuân thủ quy chuẩn riêng tại `.agents/rules/duyet-giao-an.md` và Master Prompt tại `TROLYTHIEN/3_DUYET_GIAO_AN/PROMPT_DUYET_GIAO_AN.md`.

#### Nhánh 2: Khi chọn "2/ Soạn Giáo án (KHBD)"
Gọi tiếp tool `ask_question` với 3 lựa chọn:
- Question: "Thầy/Cô muốn thực hiện nội dung nào trong mục Soạn Kế hoạch bài dạy?"
- Options:
  1. "1. Soạn Kế hoạch bài dạy (Phụ lục 4 - CV 5512)"
  2. "2. Xây dựng Phụ lục 1, 2, 3 (CV 5512 - 18 môn THCS, tích hợp NLS & AI)"
  3. "3. Soạn Bài giảng PowerPoint (.pptx) chuẩn 5 giai đoạn (28–30pt, ✎ Ghi bài, Trắc nghiệm cuối hoạt động & Tự luận cuối bài)"

*Khi chọn lựa chọn 1 (Soạn KHBD - Phụ lục 4):* Tự động kích hoạt quy trình soạn KHBD chuẩn V2.0:
- File đầu vào (SGK, PPCT): đọc từ `TROLYTHIEN/1_SOAN_KHBD/Dau_vao/`
- File kết quả: tự động xuất Word ra `TROLYTHIEN/1_SOAN_KHBD/Ket_qua/[DD.MM]/`
- **Tích hợp NLS và AI:** Trong các hoạt động dạy học có năng lực số, năng lực AI thì **bắt buộc phải in đậm, in nghiêng phần tích hợp** (khớp chuẩn duyệt giáo án).

*Khi chọn lựa chọn 2 (Xây dựng Phụ lục 1, 2, 3):* Tự động kích hoạt quy trình xây dựng Phụ lục 1 (KH dạy học tổ CM), Phụ lục 2 (KH tổ chức HĐGD), Phụ lục 3 (KH giáo dục của GV) chuẩn Công văn 5512, tích hợp Năng lực số (CV 3456 / TT 02/2025) và Trí tuệ nhân tạo (QĐ 2422):
- Tuân thủ quy chuẩn tại `TROLYTHIEN/1_SOAN_KHBD/Dau_vao/HUONG_DAN_XAY_DUNG_PHU_LUC.md` (đồng bộ từ hệ thống web [xaydungphuluc.html](file:///c:/Users/HoangThien/Documents/GitHub/giangbai/xaydungphuluc.html) và https://www.hoangthiencm.id.vn/xaydungphuluc.html).
- File đầu vào (PPCT `.docx/.xlsx/.pdf`, SGK nếu có): đọc từ `TROLYTHIEN/1_SOAN_KHBD/Dau_vao/` hoặc đường dẫn giáo viên cung cấp.
- File kết quả: tự động xuất Word `.docx` (Phụ lục 1, 2, 3 hoặc trọn bộ 3 file) ra `TROLYTHIEN/1_SOAN_KHBD/Ket_qua/[DD.MM]/`.

*Khi chọn lựa chọn 3 (Soạn Bài giảng / Bài giải PowerPoint `.pptx`):* Tuân thủ quy chuẩn & hợp đồng kỹ thuật tại `TROLYTHIEN/10_BAI_GIANG_HTML/QUY_CHUAN_SOAN_BAI_GIANG_PPT.md`:
- **Cỡ chữ 30 pt** (nội dung chính 28–30 pt; 100% công thức dùng **PowerPoint Equation gốc OMML**, 0 rò rỉ LaTeX).
- **Chống đè/tràn khung:** Đo độ dài theo ký tự hiển thị thực tế (`visible_len`); câu trắc nghiệm có hệ phương trình (`\begin{cases}`) bắt buộc xếp lưới **2×2** rộng rãi; tự động cân trọng số chiều cao cho từng bước tự luận.
- **Hiệu ứng từng bước:** Trắc nghiệm (Click 1: Chốt đáp án xanh → Click 2: Hiện lý giải vì sao chọn); Tự luận tách 2–4 bước xuất hiện tuần tự theo click chuột, kèm thang điểm trong *Speaker Notes*.
- **Hình vẽ Hình học 300 DPI:** Mọi câu hình học (TN & TL) bắt buộc có hình vẽ tọa độ giải tích đi kèm.
- **Kiểm tra trực quan (Visual QA):** Xuất ảnh PNG các slide đại diện qua PowerPoint để xác nhận không đè/tràn khung trước khi bàn giao ra `TROLYTHIEN/1_SOAN_KHBD/Ket_qua/[DD.MM]/`.

#### Nhánh 3: Khi chọn "3/ Tạo bài tập"
Gọi tiếp tool `ask_question` với đúng 12 định dạng chuẩn (file đầu vào tại `TROLYTHIEN/2_TAO_BAI_TAP/Dau_vao/`, kết quả tại `TROLYTHIEN/2_TAO_BAI_TAP/Ket_qua/`):
- Question: "CHỌN ĐỊNH DẠNG TẠO BÀI TẬP: Thầy/Cô muốn tạo bài tập theo hình thức nào?"
- Options:
  1. "1. ⭐ Dạng Công văn 7991 (17 câu)"
  2. "2. ⭐ Dạng Công văn 7991 (Tuỳ chỉnh mức độ/số câu)"
  3. "3. ⭐ 100% Trắc nghiệm 4 lựa chọn (tuỳ chỉnh số câu)"
  4. "4. ⭐ Xuất game giáo dục"
  5. "5. ⭐ Chuẩn hóa import OLM / Azota"
  6. "6. ⭐ Đề 15 phút tinh gọn (8 TN + 2 TL ngắn)"
  7. "7. ⭐ Tùy chỉnh linh hoạt số câu"
  8. "8. ⭐ Bài tập tự luận"
  9. "9. ⭐ Xuất bài dạy HTML (Dạy thêm, phụ đạo, bồi dưỡng - Phân dạng & Giải từng bước)"
  10. "10. ✂️ Tự động cắt PDF SGK thành từng bài học (Chuẩn xác 100% từng bài)"
  11. "11. 📐 Xây dựng mô phỏng hình học tương tác (Mẫu chuẩn MP-04 & Khảo sát SGK)"
  12. "12. 📋 Tạo đề thi từ Ma trận & Bản đặc tả (Tự động đọc .docx trong Dau_vao hoặc thư mục chỉ định)"

*Khi chọn lựa chọn 9:* Tự động kích hoạt quy trình tạo bài dạy HTML phân dạng chuyên biệt cho dạy thêm, dạy kèm, phụ đạo và bồi dưỡng (tuân thủ `.agents/rules/tao-bai-day-html.md`).
*Khi chọn lựa chọn 10:* Tự động kích hoạt quy trình cắt PDF SGK thành từng bài học chuẩn xác 100% (tuân thủ `.agents/rules/tro-ly-thien.md`).
*Khi chọn lựa chọn 11:* Tự động kích hoạt quy trình xây dựng mô phỏng hình học tương tác bám sát SGK theo kiến trúc 2 tầng (tuân thủ `TROLYTHIEN/2_TAO_BAI_TAP/QUY_CHUAN_XAY_DUNG_MO_PHONG.md` v1.5.0 và mẫu chuẩn `MP04_Tam_Doi_Xung.html`).
*Khi chọn lựa chọn 12:* Tự động kích hoạt quy trình tạo đề thi từ Ma trận và Bản đặc tả. Đọc Master Prompt `TROLYTHIEN/2_TAO_BAI_TAP/HUONG_DAN_TAO_DE_THI_TU_MA_TRAN.md`.
- Nếu giáo viên dán đường dẫn thư mục hoặc tệp `.docx` trong chat, đọc đúng đường dẫn đó (kể cả đường dẫn có khoảng trắng hoặc tiếng Việt). Nếu không chỉ định, quét đệ quy `TROLYTHIEN/2_TAO_BAI_TAP/Dau_vao/` (gồm thư mục con theo ngày, ví dụ `Dau_vao/12.10/`).
- Gọi engine `python TROLYTHIEN/engine/doc_ma_tran_dac_ta.py --input-dir "<đường dẫn>"` hoặc `--file "<tệp.docx>"` để bóc khung ma trận và bản đặc tả.
- Mỗi câu sinh ra bám 1-1 một yêu cầu cần đạt. Giữ đúng số câu, số điểm, mức độ và dạng câu trong ma trận. Không dùng kiến thức vượt cấp. Không dùng dấu tương đương $\Leftrightarrow$. Không kết luận tập nghiệm $S$.
- Công thức ghi bằng Word Equation (`m:oMath`) qua `latex_to_omml`. Không để trần `$x^2$`. Không dán ảnh công thức.
- Một file Word gồm 3 phần: (1) đề kiểm tra A4 trường THCS Trần Phú; (2) ma trận đối chiếu và bảng đáp án; (3) hướng dẫn chấm, thang điểm từng bước.
- Lưu tại `TROLYTHIEN/2_TAO_BAI_TAP/Ket_qua/De_Kiem_Tra_[Mon]_[Lop]_[KyThi].docx`. Nếu giáo viên chỉ định thư mục kết quả khác, lưu vào thư mục đó.


#### Nhánh 4: Khi chọn "4/ Duyệt Ma trận, Đề cương và Đề thi"
**Mục đích:** Thẩm định ma trận, đề cương và đề thi là kiểm tra, đánh giá **trước khi sử dụng** để bảo đảm đề đúng kiến thức, đúng yêu cầu và phù hợp với học sinh.

Gọi tiếp tool `ask_question` với 3 lựa chọn (cho phép chọn nhiều — `is_multi_select: true`, thực hiện lần lượt 1 → 2 → 3):
- Question: "Thầy/Cô muốn thẩm định nội dung nào?"
- Options:
  1. "1. Thẩm định Ma trận (Ma trận đề + Bản đặc tả)"
  2. "2. Thẩm định Đề cương ôn tập (đối chiếu Ma trận – Đặc tả – PPCT Phụ lục 3)"
  3. "3. Thẩm định Đề thi (Đề + Đáp án/HDC, đối chiếu Ma trận – Đặc tả)"

**Bảng nội dung thẩm định:**

| Nội dung | Kiểm tra những gì? | Thuộc chức năng |
|---|---|---|
| **Ma trận đề** | Nội dung kiến thức được kiểm tra; số câu, số điểm và tỉ lệ các mức độ nhận thức; tổng điểm, tỉ lệ có chính xác và phù hợp yêu cầu không. | 1 |
| **Bản đặc tả** | Yêu cầu cần đạt của từng nội dung, mức độ đánh giá và số câu tương ứng có rõ ràng, khớp với ma trận không. | 1 |
| **Đề cương ôn tập** | Phạm vi kiến thức đúng PPCT và ma trận (không thiếu chủ đề, không vượt cấp/ngoài phạm vi kiểm tra); tóm tắt lý thuyết, công thức, ký hiệu chính xác; dạng bài và mức độ tương ứng dạng câu, mức độ trong ma trận; đề bài rõ nghĩa, có nghiệm hợp lệ; đáp án/lời giải (nếu có) đúng; khối lượng vừa sức thời gian ôn tập. | 2 |
| **Đề thi** | Câu hỏi có chính xác, rõ nghĩa, nằm trong phạm vi đã học; mức độ khó và khối lượng có phù hợp thời gian làm bài không. | 3 |
| **Đáp án, hướng dẫn chấm** | Đáp án có đúng, đầy đủ; điểm từng ý có hợp lý; có tính đến cách giải khác đúng của học sinh không. | 3 |
| **Sự thống nhất của bộ đề** | Ma trận – bản đặc tả – đề thi – đáp án có khớp nhau về nội dung, số câu, mức độ và điểm số không. | 3 |

*Ví dụ:* Ma trận quy định phần “Phương trình” có 2 câu, tổng 2 điểm ở mức Thông hiểu, nhưng đề chỉ có 1 câu, trị giá 1 điểm → người thẩm định phải chỉ ra và yêu cầu điều chỉnh.

*Khi chọn lựa chọn 1 (Thẩm định Ma trận):* Đầu vào bắt buộc: Ma trận + Bản đặc tả. Thực hiện **Bước 1** bên dưới, không cần đề thi.
*Khi chọn lựa chọn 2 (Thẩm định Đề cương):* Đầu vào bắt buộc: Đề cương + Ma trận/Đặc tả. PPCT lấy từ **Phụ lục 3 (Kế hoạch giáo dục của GV, CV 5512)** tại `TROLYTHIEN/3_DUYET_GIAO_AN/Dau_vao/Phu-luc-3-[Mon] [Lop].docx` (ưu tiên bản GV nộp kèm hồ sơ nếu có) để xác định các bài/tiết nằm trong phạm vi kiểm tra. Thiếu căn cứ đối chiếu phạm vi → ghi “CHƯA ĐỦ DỮ LIỆU ĐỂ KẾT LUẬN” phần phạm vi, vẫn kiểm toán tính đúng đắn khoa học. Tự giải độc lập mọi bài tập/ví dụ có lời giải; render trang gốc để soi công thức, ký hiệu góc, hình vẽ. Không bắt đề cương trùng số liệu với đề thi; ngược lại, nếu đề thi trùng nguyên văn đề cương thì xếp nhóm Gợi ý cải thiện.
*Khi chọn lựa chọn 3 (Thẩm định Đề thi):* Đầu vào bắt buộc: Đề thi + Đáp án/HDC + Ma trận + Bản đặc tả (để đối chiếu sự thống nhất). Thực hiện **Bước 2, 3** bên dưới (nếu ma trận chưa được thẩm định thì rà nhanh Bước 1 trước).

**Kết quả mặc định:** **Phiếu nhận xét, góp ý** gồm: (a) Chỗ đạt; (b) Chỗ cần sửa (có bằng chứng truy vết); (c) Kết luận: **CÓ THỂ SỬ DỤNG / CẦN CHỈNH SỬA / KHÔNG SỬ DỤNG**. Biên bản hành chính NĐ 30 (khung ký 3 bên) chỉ xuất khi Thầy/Cô yêu cầu riêng.

Quy trình chuyên môn chi tiết **dựa trên bằng chứng truy vết** (xem `TROLYTHIEN/4_DUYET_DE/HUONG_DAN_DUYET_DE.md` v3.1.0):
- **Xác định bối cảnh đầu vào:** Môn, lớp, học kỳ, loại kiểm tra (thường xuyên/giữa kỳ/cuối kỳ), thời lượng, hình thức bài thi và quy định tỉ lệ điểm áp dụng.
- **Xử lý tệp mờ/thiếu:** Nếu PDF mờ hoặc thiếu tệp đối chứng (đáp án, ma trận, đặc tả) $\rightarrow$ kết luận ngay **"CHƯA ĐỦ DỮ LIỆU ĐỂ KẾT LUẬN"**, không tự giả định.
- **File đầu vào:** Đặt tệp Đề thi, Ma trận, Bản đặc tả, Đáp án (Word `.docx`, `.pdf`) tại `TROLYTHIEN/4_DUYET_DE/Dau_vao/`.
- **Thực thi quy trình 4 bước bắt buộc (dừng ở biên bản phản biện):**
  1. **Thẩm định Khung Ma trận & Bản đặc tả:** Kiểm tra tổng điểm = đúng 10,0 điểm (hoặc thang quy định), tổng % = 100%; kiểm tra phép cộng dồn số học hàng ngang (chủ đề) và hàng dọc (mức độ); đối soát 1-1 giữa Khung ma trận và Bản đặc tả (số câu, mức độ, điểm số).
  2. **Đối chiếu Đề thi vs Ma trận/Đặc tả:** Gán từng câu vào tọa độ chỉ mục (`spec_id`/ô ma trận); phát hiện các câu lệch mức độ nhận thức (quá dễ hoặc quá khó so với quy định); kiểm tra dạng câu và thang điểm.
  3. **Kiểm toán Tính đúng đắn Khoa học & Sư phạm:** Tự giải đề độc lập kiểm tra đáp án; kiểm toán khoa học theo chuẩn môn/lớp (nghiệm xác định, hình học tồn tại thực tế, chuẩn GDPT 2018 không vượt cấp, logic thực tế, trật tự câu hỏi từ dễ đến khó).
  4. **Lập Biên bản phản biện & Kết luận thẩm duyệt:**
     + Bắt buộc áp dụng quy tắc bằng chứng 4 thành tố: `Vị trí nguồn (trang/câu/ô) → Dữ liệu quan sát → Phân tích chuyên môn → Kiến nghị`.
     + 3 mức kết luận chính thức: **CÓ THỂ SỬ DỤNG / CẦN CHỈNH SỬA / KHÔNG SỬ DỤNG**.
     + Phân biệt 2 định dạng: Biên bản hành chính (chuẩn NĐ 30, có khung ký duyệt 3 bên) hoặc Phiếu nhận xét góp ý (cô đọng, không cần khung ký 3 bên cồng kềnh).
- **Cảnh báo công thức MathType (chống báo lỗi ảo):** Khi render PDF từ `.docx` chứa công thức MathType (`.wmf`/OLE), nếu nghi mất dấu ngoặc hoặc mũ góc thì **không kết luận lỗi đỏ ngay** mà tách vào mục **⚠ Cảnh báo kiểm tra trực tiếp trên Microsoft Word** để Tổ trưởng đối chiếu trực tiếp.
- **Tùy chọn xuất bộ đề thành phẩm (Chính thức / Dự phòng / HSHN) & tạo đề mới:** CHỈ thực hiện khi Thầy yêu cầu riêng sau khi thẩm định/chốt ma trận. Bắt buộc chuẩn **Times New Roman 13pt** (cả chữ & 100% công thức Word Equation OMML `m:oMath`), **in đậm A., B., C., D.**, **thụt đầu dòng 1 tab (`1,0 cm`)** cho các ý `a), b), c), d)`, định lề A4 **trái `2,0 cm` – phải `1,5 cm` – trên/dưới `1,0 cm`**, đề bài dàn vừa khít **tối đa 2 trang A4**; **lấy ảnh gốc từ `word/media/`** (cấm cắt từ PDF) và phóng to rõ nét (`7,0–7,5 cm` cho biểu đồ, `5,4–7,0 cm` cho hình cạnh đề, `13,5–15,8 cm` cho dải hình căn giữa); xuất đủ `.docx` + `.pdf` (bản đề & bản có đáp án).
- **Tuân thủ quy chuẩn:** `TROLYTHIEN/4_DUYET_DE/HUONG_DAN_DUYET_DE.md` (v3.1.0) và Master Prompt `TROLYTHIEN/4_DUYET_DE/PROMPT_DUYET_DE.md` (v3.1.0).

#### Nhánh 5: Khi chọn "5/ Game giáo dục"
Mở và cung cấp đường dẫn truy cập trực tiếp:
- **Link Website:** [https://www.hoangthiencm.id.vn/trochoi.html](https://www.hoangthiencm.id.vn/trochoi.html)
- **File cục bộ:** [trochoi.html](file:///c:/Users/HoangThien/Documents/GitHub/giangbai/trochoi.html)
- Hướng dẫn nhanh cách chơi hoặc nạp đề trắc nghiệm cho 13 trò chơi giáo dục tương tác.

#### Nhánh 6: Khi chọn "6/ Sổ điểm"
Mở và cung cấp đường dẫn truy cập trực tiếp:
- **Link Website:** [https://www.hoangthiencm.id.vn/sodiem.html](https://www.hoangthiencm.id.vn/sodiem.html)
- **File cục bộ:** [sodiem.html](file:///c:/Users/HoangThien/Documents/GitHub/giangbai/sodiem.html)
- Hướng dẫn nhập xuất điểm, tính điểm trung bình và xếp loại học sinh theo Thông tư 22 / Thông tư 27.

#### Nhánh 7: Khi chọn "7/ Quản lý tổ chuyên môn"
Mở và cung cấp đường dẫn truy cập trực tiếp:
- **Link Website:** [https://www.hoangthiencm.id.vn/phancongtochuyenmon.html](https://www.hoangthiencm.id.vn/phancongtochuyenmon.html)
- **File cục bộ:** [phancongtochuyenmon.html](file:///c:/Users/HoangThien/Documents/GitHub/giangbai/phancongtochuyenmon.html)
- Hướng dẫn phân công chuyên môn, quản lý thời khóa biểu, lịch báo giảng và hồ sơ tổ chuyên môn.

#### Nhánh 8: Khi chọn "8/ Tạo báo cáo"
Tự động kích hoạt quy trình soạn Báo cáo và Văn bản hành chính chuẩn Nghị định 30/2020/NĐ-CP:
- File đầu vào (văn bản căn cứ, số liệu, văn bản mẫu): đọc từ `TROLYTHIEN/8_TAO_BAO_CAO/Dau_vao/`
- File kết quả: tự động xuất Word ra `TROLYTHIEN/8_TAO_BAO_CAO/Ket_qua/`
- **Link Gemini Canvas:** [https://gemini.google.com/app/7bc03567b9f738fb?hl=vi](https://gemini.google.com/app/7bc03567b9f738fb?hl=vi)
- **File cục bộ tham chiếu:** [backupcode viettailieu/taobaocao.html](file:///c:/Users/HoangThien/Documents/GitHub/giangbai/backupcode%20viettailieu/taobaocao.html)
- Tuân thủ quy chuẩn tại `.agents/rules/taobaocao.md`.

#### Nhánh 9: Khi chọn "9/ Viết sáng kiến"
Tự động kích hoạt quy trình viết Sáng kiến kinh nghiệm chuẩn 4 phần của Sở GD&ĐT:
- File đầu vào (thực trạng, số liệu lớp, giáo án minh chứng): đọc từ `TROLYTHIEN/9_VIET_SANG_KIEN/Dau_vao/`
- File kết quả: tự động xuất Word ra `TROLYTHIEN/9_VIET_SANG_KIEN/Ket_qua/`
- **Link Gemini Canvas:** [https://gemini.google.com/app/e6bf41201af60de3?hl=vi](https://gemini.google.com/app/e6bf41201af60de3?hl=vi)
- **File cục bộ tham chiếu:** [backupcode viettailieu/sangkien.html](file:///c:/Users/HoangThien/Documents/GitHub/giangbai/backupcode%20viettailieu/sangkien.html)
- Tuân thủ quy chuẩn tại `.agents/rules/vietsangkien.md`.

#### Nhánh 10: Khi chọn "10/ Tạo bài giảng HTML (từ PDF)"
Tự động kích hoạt quy trình tạo bài giảng HTML trình chiếu tương tác từ file PDF SGK/bài học:
- **Bước 1 (Thu thập thông tin):** Bắt buộc hỏi đúng 3 thông tin trước khi thực hiện:
  1. Môn gì? (Toán, KHTN, Ngữ văn, Lịch sử - Địa lý, Tin học,...)
  2. Lớp mấy? (Lớp 6, 7, 8, 9,...)
  3. Mấy tiết (thời lượng)? (1 tiết = 45 phút, 2 tiết = 90 phút,...)
- **Bước 2 (File đầu vào):** Đọc file PDF bài học, SGK từ `TROLYTHIEN/10_BAI_GIANG_HTML/Dau_vao/`.
- **Bước 3 (Thực thi & Quy chuẩn):** Tuân thủ Master Prompt và 7 điểm vá thực chiến tại `TROLYTHIEN/10_BAI_GIANG_HTML/PROMPT_TAO_BAI_GIANG_HTML.md`:
- Tuân thủ quy chuẩn riêng tại: .agents/rules/tao-bai-giang-html.md
  + Single-file HTML standalone (chạy trực tiếp trên trình duyệt, không cần web server).
  + Bố cục 2 chế độ: Chế độ Thiết kế (Soạn bài/Cuộn tài liệu) & Chế độ Trình chiếu tương tác 16:9 (Toàn màn hình F5, điều hướng phím mũi tên).
  + Kịch bản bảng 2 cột sư phạm chuẩn CV 5512 & GDPT 2018 (Hoạt động của GV - Hoạt động của HS, 4 bước tổ chức).
  + MathJax 3 rendering chuẩn công thức Toán học bằng `$..$` inline và `$$..$$` block, vá lỗi Tailwind SVG inline.
  + Tương tác 2 chiều: Toggle mở/đóng đáp án, trắc nghiệm phản hồi tức thì, đồng hồ đếm ngược thảo luận.
  + Bảo toàn 100% dữ liệu gốc từ PDF, không bịa số liệu.
  + Phân bổ thời lượng chuẩn xác theo số tiết.
- **Bước 4 (File kết quả):** Xuất file HTML thành phẩm vào `TROLYTHIEN/10_BAI_GIANG_HTML/Ket_qua/[Tên_Bài].html`.

#### Nhánh 11: Khi chọn "11/ Vẽ hình học cực kỳ chính xác (từ đề bài / ảnh)"
Dựng hình học bằng tọa độ giải tích, không vẽ ước lượng. Tuân thủ `TROLYTHIEN/11_VE_HINH/HUONG_DAN_VE_HINH.md`.
- **Đề bài:** lấy chữ người dùng dán trong chat, hoặc đọc ảnh/đề (.png, .jpg, .txt, .docx) trong `TROLYTHIEN/11_VE_HINH/Dau_vao/`.
- **Nếu ảnh mờ, nghiêng hoặc thiếu số đo:** hỏi lại dữ kiện, không đoán.
- **Tính toán:** giao điểm, tiếp điểm, trung điểm, trực tâm, trọng tâm bằng công thức Oxy. Nhãn đỉnh không đè nét vẽ. Hình không gian dùng một phối cảnh và nét đứt cho cạnh khuất.
- **File kết quả** đặt tên theo Tên bài tập (ví dụ `Bai_1_Hinh_Binh_Hanh_ABCD`), ghi đủ 4 file vào `TROLYTHIEN/11_VE_HINH/Ket_qua/`:
  1. `Bai_X_[Ten_Hinh].png` (ảnh nét cao chèn trực tiếp Word/PowerPoint)
  2. `Bai_X_[Ten_Hinh].svg`
  3. `Bai_X_[Ten_Hinh]_geogebra.txt` (Point, Segment, Circle, Intersect)
  4. `Bai_X_[Ten_Hinh].html` (nhúng SVG, nút tải PNG/SVG, nút copy lệnh GeoGebra)
- **Sửa tương tác trên canvas:** [https://www.hoangthiencm.id.vn/vehinh.html](https://www.hoangthiencm.id.vn/vehinh.html) và file cục bộ [vehinh.html](file:///c:/Users/HoangThien/Documents/GitHub/giangbai/vehinh.html).
- **Dọn dẹp file rác:** Khi người dùng yêu cầu dọn rác/làm sạch cache, kích hoạt `python tools/don_dep_file_rac.py` (hoặc chạy `tools/Don_Dep_File_Rac.bat`).

#### Nhánh 12: Khi chọn "12/ Chuẩn hoá văn bản (Hành chính / Đảng)"
Chuẩn hoá tệp Word đã có, không soạn văn bản mới. Đọc `TROLYTHIEN/12_CHUAN_HOA_VAN_BAN/HUONG_DAN_CHUAN_HOA_VAN_BAN.md` và áp dụng nguyên văn Master Prompt tại `TROLYTHIEN/12_CHUAN_HOA_VAN_BAN/PROMPT_CHUAN_HOA_VAN_BAN.md`.
- **File đầu vào:** đọc trực tiếp tệp Word `.docx` trong `TROLYTHIEN/12_CHUAN_HOA_VAN_BAN/Dau_vao/`. Trích toàn bộ đoạn văn và bảng biểu, giữ nguyên số liệu.
- **Thẩm định:** phân loại Hành chính (Nghị định 30/2020/NĐ-CP) hoặc Đảng (Quy định 399-QĐ/TW và Hướng dẫn 05-HD/VPTW) ngay ở bước nhận diện. Kiểm tra chính tả, dấu câu, căn cứ, thẩm quyền. Cảnh báo nếu văn bản còn tên cơ quan cấp huyện đã bãi bỏ trong mô hình chính quyền 2 cấp.
- **Chat:** không xuất báo cáo 5 phần. Chỉ 2–3 dòng: đã chuẩn hoá xong, đường dẫn tệp Word, ghi chú pháp lý trọng yếu nếu có.
- **File kết quả:** xuất Word `.docx` vào `TROLYTHIEN/12_CHUAN_HOA_VAN_BAN/Ket_qua/[Ten_File]_Chuan_Hoa.docx`. Kỹ thuật in: Times New Roman 13pt, thụt đầu dòng 1,27 cm, lề A4, bảng đóng khung 4 cạnh, `cantSplit`, `tblHeader`. Header cột trái 65 mm, cột phải 100 mm, lề ô 0. Quốc hiệu và tên cơ quan mỗi cụm một dòng. Đường kẻ `v:line` 0.75pt dưới tiêu ngữ, tên đơn vị và trích yếu. Bảng số liệu 11,5pt.

#### Nhánh 13: Khi chọn "13/ Chuyển ghi âm thành văn bản (iPhone / MP3)"
Bóc tách tệp ghi âm giọng nói thành văn bản trung thực (Verbatim transcript), độ chính xác 90–95%, không tự ý thay đổi câu từ hoặc uốn nắn theo thuật ngữ sách vở. Đọc `TROLYTHIEN/13_CHUYEN_GHI_AM/HUONG_DAN_CHUYEN_GHI_AM.md` và áp dụng nguyên văn Master Prompt tại `TROLYTHIEN/13_CHUYEN_GHI_AM/PROMPT_CHUYEN_GHI_AM.md`.
- **File đầu vào:** đọc trực tiếp tệp âm thanh `.m4a` (từ iPhone), `.mp3`, `.wav`, `.aac` trong `TROLYTHIEN/13_CHUYEN_GHI_AM/Dau_vao/`.
- **Nguyên tắc bóc tách:** Giữ nguyên từng từ của người phát biểu, tự động phân tích ngữ cảnh để sửa lỗi chính tả chuẩn xác (phát âm vùng miền, dấu hỏi/ngã, từ đồng âm), tự động ngắt câu, đặt dấu chấm phẩy, xuống dòng chia đoạn theo nhịp phát biểu hoặc theo từng người nói. Giữ nguyên số liệu, tên riêng.
- **File kết quả:** tự động xuất đồng thời 2 file vào `TROLYTHIEN/13_CHUYEN_GHI_AM/Ket_qua/`:
  1. `[Ten_File].docx`: tệp Word chuẩn A4, phông Times New Roman 13pt, dãn dòng 1.2, thụt đầu dòng 1.27 cm, căn đều, có tiêu đề và ngày giờ.
  2. `[Ten_File].txt`: tệp văn bản thuần UTF-8 gọn nhẹ để sao chép nhanh.
- **Chat:** phản hồi ngắn 2–3 dòng: đã bóc tách xong, đường dẫn tệp Word và Text, trích dẫn 1 câu mở đầu để nhận diện nội dung.

#### Nhánh 14: Khi chọn "14/ Nhận diện văn bản (OCR Thông minh)"
Chuyển PDF, ảnh scan hoặc chữ viết tay thành Word, không bịa phần không đọc được. Đọc `TROLYTHIEN/14_NHAN_DIEN_VAN_BAN/HUONG_DAN_NHAN_DIEN_VAN_BAN.md` và áp dụng nguyên văn Master Prompt tại `TROLYTHIEN/14_NHAN_DIEN_VAN_BAN/PROMPT_NHAN_DIEN_VAN_BAN.md`.
- **File đầu vào:** `.pdf`, `.png`, `.jpg`, `.jpeg` trong `TROLYTHIEN/14_NHAN_DIEN_VAN_BAN/Dau_vao/`.
- **Engine:** `python -m TROLYTHIEN.engine.nhan_dien_engine --input "<đường dẫn>"`.
- **Quy tắc:** Times New Roman 14pt; giữ bảng, ô gộp và viền; chữ gạch xóa và ghi chú lề giữ nguyên. Vùng PDF có text lấy bằng PyMuPDF. Vùng scan, ảnh và công thức đi qua Vision (`gemini-2.5-flash`, fallback cùng dòng model khi lỗi). Công thức rõ xuất `m:oMath` 14pt. Công thức mờ hoặc lỗi OMML thì chèn ảnh cắt từ bản gốc kèm nhãn đỏ `[Công thức chưa đọc rõ / Lỗi chuyển đổi — Mã NDxx]`.
- **Năm tình huống đỏ:** chữ mờ nhiều cách đọc; đọc được một phần; không đọc được (kèm ảnh cắt); nội dung lẹm mép; nghi bản gốc sai thì giữ chữ đen và thêm đề nghị kiểm tra màu đỏ. Mã `ND01`, `ND02`...
- **Hình:** mặc định giữ ảnh cắt gốc. Chỉ tái tạo khi đủ tọa độ hoặc nhãn đỉnh, và luôn để song song hình tái tạo, ảnh gốc và nhãn đỏ.
- **File kết quả** trong `TROLYTHIEN/14_NHAN_DIEN_VAN_BAN/Ket_qua/`: `[Ten_File].docx` (trang cuối là bảng đối soát) và `[Ten_File].json` (mã, trang, bbox, loại, chữ gốc, đề nghị).
- **Kết luận:** Đã có quy tắc kiểm soát; hiệu quả cần được xác minh qua bộ mẫu thử nghiệm. Trạng thái mặc định là đã chuyển đổi, còn vị trí cần đối chiếu, chưa phải đã được người dùng xác nhận.

#### Nhánh 15: Khi chọn "15/ Khai thị KQT"
Soạn các bài khai thị ngắn gọn, sâu sắc, dễ nhớ bám sát cốt tủy **16 điều Thanh Quy Đạo Tràng Kim Quang Thừa** và xuất ảnh thẻ trang nghiêm cho đệ tử, đồ tôn trong dòng truyền thừa. Đọc `TROLYTHIEN/15_KHAI_THI_KQT/PROMPT_KHAI_THI_KQT.md` và `TROLYTHIEN/15_KHAI_THI_KQT/Dau_vao/THANH_QUY_KIM_QUANG_THUA.md`.
- **Cấu trúc văn bản (linh hoạt):** Không gò bó 3 câu + 1 kết; có thể viết **2 câu dài vừa + 1 câu kết** hoặc **3 câu ngắn + 1 câu kết** (tổng khoảng 45–80 chữ, câu kết in đậm cụm từ khóa cốt lõi và kết bằng `...`).
- **Thiết kế ảnh thẻ riêng (1600×1280):** Giữ tông **nền giấy ngà kem ấm viền hoa văn bên trái** (`Nen_Giay_Hoa_Van.png`), không kẻ khung, **không chèn tiêu đề thừa** (chỉ thêm `--footer` trích nguồn khi có yêu cầu); lồng khéo 1 trong 3 tôn ảnh dạng **ẩn mờ mềm mại (~22%)** bên phải từ `TROLYTHIEN/15_KHAI_THI_KQT/Dau_vao/`: **Tôn Sư Thái Ất Cứu Khổ Cứu Nạn Phật** (`thai_at`), **Sư phụ Hư Không Bảo Hoa Quang Phật** (`hu_khong`), hoặc **Đức Từ Phụ A Di Đà Phật** (`a_di_da`); chữ khai thị mực đen chuẩn dấu tiếng Việt đặt thoáng ở giữa.
- **Engine:** `python -m TROLYTHIEN.engine.khai_thi_kqt_engine --json "<file.json>"` (hoặc CLI đơn lẻ).
- **File kết quả:** lưu tại `TROLYTHIEN/15_KHAI_THI_KQT/Ket_qua/[DD.MM]/`.

#### Nhánh 16: Khi chọn "16/ Khai thị (Kho ngữ liệu & Biên tập KQT)"
Quản trị kho ngữ liệu bài khai thị, biên tập bản ghi âm khai thị và soạn bài/rút trích tạo ảnh thẻ cho Đạo tràng Kim Quang Thừa. Đọc `TROLYTHIEN/16_KHAI_THI/PROMPT_KHAI_THI.md` và toàn bộ ngữ liệu trong `TROLYTHIEN/16_KHAI_THI/Dau_vao/`.
- **Kho ngữ liệu (`TROLYTHIEN/16_KHAI_THI/Dau_vao/`):** Lưu chuẩn hóa Thanh Quy (`01_...`), Lời khai thị Đức Từ Phụ A Di Đà 17/11 AL (`02_...`), Tác bạch Kính vía & Tri ân (`03_...`) và các bài khai thị cập nhật tiếp theo.
- **Biên tập bài ghi âm:** Sửa lỗi nhận diện giọng nói (ASR), chuẩn hóa thành ngữ & danh xưng đạo tràng, lược lặp từ văn nói nhưng giữ nguyên 100% ý tứ và lời căn dặn; xuất Word sạch (không dính header/footer trường học) tại `TROLYTHIEN/16_KHAI_THI/Ket_qua/[DD.MM]/` và lưu thêm bản `.md` vào `Dau_vao/`.
- **Rút trích tạo ảnh thẻ:** Kết hợp trực tiếp với `python -m TROLYTHIEN.engine.khai_thi_kqt_engine` (3 tôn ảnh `thai_at`, `hu_khong`, `a_di_da` + `--footer "Trích khai thị từ Kim Quang Thừa"`).

---

### BƯỚC 3: KIẾN TRÚC THỰC THI (SINGLE UNIVERSAL ENGINE)
> **CẤM TUYỆT ĐỐI SINH RA FILE SCRIPT `.PY` RÁC TRONG DỰ ÁN!**

Mọi tác vụ kỹ thuật nghiệp vụ của Trợ lý Sư phạm Hoàng Thiên bắt buộc được thực thi qua đúng **1 Engine duy nhất cho mỗi loại tác vụ** trong `TROLYTHIEN/engine/`:
- **Bài dạy HTML (`2_TAO_BAI_TAP`):** `python -m TROLYTHIEN.engine.builder_bai_day_html`
- **Bài giảng 16:9 (`10_BAI_GIANG_HTML`):** `python -m TROLYTHIEN.engine.builder_bai_giang_html`
- **Duyệt giáo án (`3_DUYET_GIAO_AN`):** `python -m TROLYTHIEN.engine.duyet_giao_an_engine`
- **Vẽ hình học (`11_VE_HINH`):** `python -m TROLYTHIEN.engine.ve_hinh_engine`
- **Nhận diện văn bản (`14_NHAN_DIEN_VAN_BAN`):** `python -m TROLYTHIEN.engine.nhan_dien_engine`
- **Khai thị KQT (`15_KHAI_THI_KQT`):** `python -m TROLYTHIEN.engine.khai_thi_kqt_engine`
- **Cắt PDF SGK (`cat_pdf_sgk.py`):** `python -m TROLYTHIEN.engine.cat_pdf_sgk`

Tuyệt đối không viết thêm các file script riêng rẽ theo bài (`build_bai_X.py`, `inspect_GV.py`...). Dữ liệu truyền bằng JSON hoặc tham số CLI.

