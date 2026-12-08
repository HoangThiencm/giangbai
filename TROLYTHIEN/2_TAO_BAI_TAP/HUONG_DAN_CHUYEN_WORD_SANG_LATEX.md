# HƯỚNG DẪN CHUYỂN FILE WORD (.DOCX) SANG LATEX VÀ XUẤT PDF (GIỮ NGUYÊN BỐ CỤC GỐC)

> **Phân mục Trợ lý Thiên:** `3/ Tạo bài tập` $\rightarrow$ `13. 📄 Chuyển file Word (.docx) sang LaTeX và xuất PDF (giữ nguyên bố cục gốc)`
> **Câu lệnh kích hoạt nhanh:** *“Chuyển file Word này sang LaTeX và xuất PDF, giữ bố cục gốc.”*
> **Nguyên tắc tối thượng:** Không xây dựng ứng dụng hoặc website. Thực hiện trực tiếp quy trình chuyển đổi, đối chiếu và biên dịch ngay trong Antigravity.

---

## 0. QUY ƯỚC THƯ MỤC CHUẨN TRỢ LÝ THIÊN

- **Thư mục nguồn (Đầu vào):** `TROLYTHIEN/2_TAO_BAI_TAP/Dau_vao/` (quét cả thư mục con theo ngày `Dau_vao/[DD.MM]/`, hoặc đọc đúng đường dẫn file/thư mục giáo viên chỉ định trong chat).
- **Thư mục tạm & đối chiếu (KHÔNG đẩy lên Git):** `TROLYTHIEN/TEMP/[DD.MM]/`
  + Lưu toàn bộ file trung gian: PDF tham chiếu xuất trực tiếp từ Microsoft Word / LibreOffice, ảnh PNG render từng trang để đối chiếu thị giác, file log biên dịch LaTeX (`.aux`, `.log`, `.out`...).
  + Tuyệt đối không xả file tạm vào `Dau_vao/`, `Ket_qua/` hay gốc dự án.
- **Thư mục kết quả (Bàn giao):** `TROLYTHIEN/2_TAO_BAI_TAP/Ket_qua/[DD.MM]/[Ten_File]_LaTeX/`
  + Nếu giáo viên chỉ định thư mục kết quả khác thì xuất vào thư mục đó.
  + **Không bao giờ ghi đè file Word gốc.**

---

## YÊU CẦU CHÍNH

File Word trình bày như thế nào thì PDF phải bám sát như vậy.
- **Không** tự thiết kế lại, **không** áp mẫu mới, **không** tự ý chia hai cột, **không** bổ sung nội dung hoặc thay đổi thứ tự.
- **Ưu tiên** giữ đúng nội dung và cấu trúc; sau đó điều chỉnh hình thức gần bản gốc nhất.

---

## 1. THIẾT LẬP & KIỂM TRA MÔI TRƯỜNG

- Kiểm tra thực tế trước khi chạy: `pandoc`, bộ biên dịch LaTeX (ưu tiên `xelatex` từ MiKTeX / TeX Live để hỗ trợ tiếng Việt và phông Unicode như *Times New Roman*, *Cambria Math*), phông chữ hệ thống, và công cụ xuất PDF tham chiếu (**Microsoft Word** qua COM trên Windows hoặc **LibreOffice** `soffice`).
- Tận dụng công cụ đã cài; thiết lập thành phần còn thiếu (hỏi quyền nếu cần cài mới hoặc cần quyền Admin).
- **Không tuyên bố đã cài hoặc biên dịch thành công nếu chưa kiểm tra thực tế** (kiểm tra mã thoát `exit code = 0` và tồn tại file `.pdf` hợp lệ).

---

## 2. QUY TRÌNH CHUYỂN ĐỔI (.DOCX $\rightarrow$ .TEX)

1. **Xác định file đầu vào:**
   - Quét file `.docx` trong `TROLYTHIEN/2_TAO_BAI_TAP/Dau_vao/` (hoặc thư mục/file được chỉ định).
   - **Nếu có nhiều file và không rõ file nào, bắt buộc hỏi giáo viên chọn trước khi xử lý.**
2. **Đọc đồng thời cả nội dung lẫn định dạng Word trước khi chuyển đổi:**
   - Dùng Python (`python-docx` / phân tích trực tiếp XML `word/document.xml`, `word/styles.xml`, `word/header*.xml`, `word/footer*.xml`, `word/numbering.xml`) kết hợp `pandoc --extract-media` để nắm đầy đủ:
     + Khổ giấy (A4/Letter), hướng trang (đứng/ngang), lề trên/dưới/trái/phải (`geometry`).
     + Phông chữ, cỡ chữ, màu chữ, căn lề, thụt dòng đầu đoạn, giãn dòng, khoảng cách đoạn trước/sau (`fontspec`, `setspace`, `parskip`, `xcolor`).
     + Tab, danh sách gạch đầu dòng và đánh số nhiều cấp (`enumitem`).
     + Bố cục 1 cột hay nhiều cột (`multicol`), bảng, ô gộp hàng/cột (`multirow`, `multicolumn`, `tabularx`/`longtable`), độ rộng cột, đường viền, màu nền ô (`colortbl`).
     + Tiêu đề đầu trang (Header), chân trang (Footer), số trang (`fancyhdr`, `lastpage`) — đặc biệt lưu ý mẫu Header/Footer kẻ đơn xanh dương `#5B9BD5` của Trường THCS Trần Phú nếu có trong file gốc.
3. **Ngắt trang & Bố cục:**
   - Giữ các ngắt trang có chủ đích (`\newpage` / `\clearpage`).
   - Không ép từng dòng hoặc từng trang bằng thủ thuật cứng nhắc khiến nội dung chồng lấn hay bị cắt.
4. **Toàn vẹn nội dung:**
   - Giữ nguyên 100% nội dung, số liệu, ký hiệu, thứ tự bài và các ý.
   - **Tuyệt đối không tự sửa đề toán hay bổ sung lời giải.**
5. **Công thức Toán học (OMML $\rightarrow$ LaTeX):**
   - Chuyển công thức Word Equation dạng OMML (`m:oMath`, `m:oMathPara`) thành mã LaTeX chỉnh sửa được, giữ đúng vị trí trong dòng (`$...$`) hoặc trên dòng riêng (`\[...\]` / `align*`).
   - Đặc biệt kiểm tra kỹ các ký hiệu thường gặp trong Toán THCS:
     + Góc: `\widehat{ABC}`, `\widehat{A}`
     + Cung tròn: `\wideparen{AB}`, `\wideparen{AmB}` (dùng gói `yhmath` hoặc macro tương thích XeLaTeX)
     + Hỗn số, phân số, căn bậc hai/n, hệ phương trình, giá trị tuyệt đối, dấu ngoặc co giãn `\left(...\right)`, dấu âm.
6. **Hình ảnh & Thành phần đặc biệt:**
   - Trích xuất hình ảnh gốc vào thư mục `images/` đi kèm `main.tex`; giữ đúng vị trí tương đối, kích thước, tỉ lệ và chú thích. **Không tự vẽ lại hoặc thay hình.**
   - Với công thức dạng ảnh, MathType cũ (OLE/WMF/EMF), hình vẽ Word (DrawingML / VML / Word Shapes) hoặc thành phần không chuyển trực tiếp sang mã LaTeX được: xác định cách xử lý phù hợp (ví dụ chuyển sang PDF/PNG chất lượng cao từ bản gốc để bảo toàn hình thức); **không bỏ qua, không tự đoán, và phải báo rõ danh sách các thành phần này trong báo cáo bàn giao.**

---

## 3. ĐỐI CHIẾU VÀ CHỈNH BỐ CỤC (BẮT BUỘC)

- **Không chỉ chạy Pandoc rồi coi là hoàn thành.** Sau khi biên dịch `xelatex` ra PDF, phải kiểm tra và tinh chỉnh mã LaTeX cho đến khi sát bản gốc.
- **Xuất PDF tham chiếu từ Word:**
  + Ưu tiên dùng **LibreOffice** (`C:\Program Files\LibreOffice\program\soffice.com --headless --convert-to pdf`) hoặc Microsoft Word (COM) xuất 1 file `[Ten_File]_ref_word.pdf` vào `TROLYTHIEN/TEMP/[DD.MM]/`.
  + PDF tham chiếu **chỉ dùng để đối chiếu kiểm tra**; PDF bàn giao **bắt buộc phải được biên dịch từ LaTeX**.
- **Đối chiếu từng trang bằng hình ảnh:**
  + Render cả PDF tham chiếu và PDF biên dịch từ LaTeX sang ảnh PNG (bằng PyMuPDF `fitz`) trong `TROLYTHIEN/TEMP/[DD.MM]/` và đọc ảnh đối chiếu từng trang về: vị trí nội dung, bảng, hình, công thức và ngắt trang.
- **Kiểm tra chi tiết Toán & Tiếng Việt:**
  + Phạm vi dấu căn (`\sqrt{...}`), phân số (`\frac{...}{...}`), số mũ, chỉ số dưới, dấu âm, dấu ngoặc, giá trị tuyệt đối và dấu tiếng Việt (không vỡ dấu, không mất chữ).
  + Sửa triệt để lỗi tràn lề (`Overfull \hbox`), chồng chữ, thiếu nội dung, mất hình và công thức bị cắt.
- **Trung thực kỹ thuật:** Không cam kết giống tuyệt đối 100% nếu có giới hạn chuyển đổi (ví dụ Word Shapes phức tạp, lệch giãn chữ giữa Word và TeX). Nêu cụ thể những điểm còn khác và phần chưa kiểm tra được.

---

## 4. BÀN GIAO ĐẦU RA & REVIEW / PREVIEW 1-CLICK

Tại `TROLYTHIEN/2_TAO_BAI_TAP/Ket_qua/[DD.MM]/[Ten_File]_LaTeX/`, bàn giao đầy đủ:
1. **`[Ten_File].pdf`** — File PDF biên dịch trực tiếp từ LaTeX (đầu ra chính).
2. **`main.tex`**, các tệp phụ (`.sty`, macro nếu có) và thư mục **`images/`** chứa toàn bộ hình ảnh cần thiết.
3. **`[Ten_File]_LaTeX_Source.zip`** — File ZIP chứa trọn bộ mã nguồn (`main.tex`, tệp phụ, `images/`) để biên dịch lại ngay bằng `xelatex main.tex` (hoặc tải lên Overleaf).
4. **Review / Preview trực quan 2 tầng (bắt buộc):**
   - **Tầng 1 — Xem trực quan ngay trong Antigravity (Artifact `review_doi_chieu.md`):** Ghép ảnh đối chiếu song song từng trang (`Word gốc` bên trái | `PDF LaTeX` bên phải) vào thư mục artifact của hội thoại và tạo **UserFacing Markdown Artifact** dạng `carousel` để giáo viên bấm xem hình trực quan ngay trong giao diện Antigravity (KHÔNG bị mở ra mã nguồn HTML trong editor).
   - **Tầng 2 — File `preview_doi_chieu.html` tương tác (mở trên trình duyệt Edge/Chrome):** Sinh tự động bởi `TROLYTHIEN/engine/tao_preview_latex.py` ngay trong thư mục kết quả, hỗ trợ 3 chế độ (**Song song**, **Chỉ PDF LaTeX**, **Soi trượt Slider**), phóng to/thu nhỏ và **hộp ghi chú lỗi theo trang**.
5. **Báo cáo đối chiếu & Link mở nhanh** trong câu trả lời:
   - Đặt link bấm mở trực tiếp `[👁️ Mở Preview đối chiếu](file:///...)` và `[📄 Mở file PDF](file:///...)` ngay đầu báo cáo.
   - Tóm tắt số trang, công cụ biên dịch đã dùng, kết quả đối chiếu từng trang.
   - Liệt kê rõ các điểm còn khác so với Word gốc và thành phần phải giữ dạng ảnh (nếu có).
   - Hướng dẫn ngắn 1–2 dòng cách chạy cho file Word tiếp theo: đặt `.docx` vào `TROLYTHIEN/2_TAO_BAI_TAP/Dau_vao/` rồi gọi `/thien` $\rightarrow$ `3/ Tạo bài tập` $\rightarrow$ `13.` hoặc gõ: *“Chuyển file Word này sang LaTeX và xuất PDF, giữ bố cục gốc.”*
