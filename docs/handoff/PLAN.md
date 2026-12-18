# PLAN

## Hiện trạng

Khảo sát trực tiếp mã nguồn dự án `giangbai` (`C:\Users\HoangThien\Documents\GitHub\giangbai`) cho thấy:

1. **Kiến trúc ứng dụng & tích hợp trang công cụ mới:**
   - Dự án là web tĩnh HTML/JS kết hợp API PHP nhẹ (`api/*.php`), chạy trên hosting chia sẻ (không cần Python, không cần cài TeX Live).
   - Thư viện client-side đã có sẵn trong repo/CDN chuẩn của hệ thống: `vendor/katex.min.js`, `vendor/katex.min.css`, `JSZip 3.10.1` (đã dùng ở `sualoichinhta.html`, `canvas_soanbaigiang.html`, `canvas_soankhbd.html`), Tailwind CSS, Font Awesome.
   - Cơ chế đăng ký một trang công cụ độc lập mới (đối chiếu từ công cụ `sualoichinhta.html` và `tronde.html`) gồm đúng **4 điểm tích hợp**:
     1. `index.html`: style `.tool-tile--<key>` (vùng dòng 359–365), khai báo trong `TOOL_PAGE_LINKS` (vùng dòng 965–990), và thẻ `<a href="<file>.html" data-tool="<key>" ...>` trong `#mainToolsGrid` (vùng dòng 1375–1418).
     2. `access-control.js`: ánh xạ trong `pageKeys` (dòng 10–61) và `pageUrls` (dòng 62–91).
     3. `admin.html`: checkbox bật/tắt `#cfg_<key>` (vùng dòng 164–190), mảng `CLIENT_FEATURE_CHECKS` (dòng 903–907), `FEATURE_NAMES` (dòng 909–935), `hostingPages` (dòng 2015–2040), và nhóm `Công cụ giảng dạy` trong `teacherFeatureGroups` (dòng 2069–2072).
     4. `api/helpers.php`: khai báo trong `page_catalog()` (dòng 28–64), `teacher_workspace_page_ids()` (dòng 66–94), và `teacher_feature_keys_for_pages()` (dòng 109–136).
2. **Hiện trạng xử lý file Word (`.docx`) & công thức Toán trong dự án:**
   - Hiện chưa có trang `wordtotex.html` và chưa có công cụ chuyển đổi đề thi `.docx` (gồm cả Word Equation OMML và MathType OLE) sang mã LaTeX chuẩn gói `ex_test` kèm xuất PDF.
   - Các hàm đọc `.docx` hiện có trong `js/khbd-app.js` (dòng 6621–6628) và `sualoichinhta.html` (dòng 22–25) mới chỉ giải nén `word/document.xml` để lấy text thô hoặc gán placeholder `[CÔNG THỨC]` / `[CÔNG THỨC MathType]`, chưa giải mã OMML (`m:oMath`) hay nhị phân MathType (`word/embeddings/oleObject*.bin` / MTEF).
3. **Ràng buộc hạ tầng từ người dùng:**
   - Hosting chỉ có 3GB dung lượng, **không cài được Python**, **không cài được TeX Live / MiKTeX**.
   - Yêu cầu chạy **100% trên trình duyệt** (client-side), tích hợp thành trang mới `wordtotex.html` trong `giangbai`, hỗ trợ cả **Word Equation (OMML)** và **MathType**, xuất mã LaTeX theo gói **`ex_test`** và xuất ra **PDF**.
   - Giải pháp khả thi 100% client-side (~150–300 KB mã tĩnh trên hosting): dùng JS thuần giải nén `.docx` (JSZip), parse OMML + giải mã CFBF/MTEF cho MathType, tách cấu trúc đề Toán THCS ra chuẩn `ex_test`, đồng thời dựng bộ biên dịch/xem trước `ex_test` → HTML/KaTeX chuẩn A4 để xuất **PDF vector sắc nét** trực tiếp bằng trình duyệt (`@media print` / `window.print()`), kèm tải `.tex` / `.zip` (`main.tex` + `images/`) và nút mở nhanh trên Overleaf nếu người dùng muốn biên dịch bằng `pdflatex` thật.

## Phạm vi

1. **Xây dựng trang công cụ mới `wordtotex.html` (100% client-side, 0 backend Python/TeX):**
   - Giao diện 2 cột trực quan (trái: tải `.docx`, tùy chọn cấu trúc đề & trình soạn thảo mã LaTeX `ex_test`; phải: bản xem trước trang A4 render trực tiếp từ mã `ex_test` bằng KaTeX + bảng kiểm tra công thức cần rà soát).
   - Tích hợp `js/security-guard.js`, `access-control.js`, sử dụng `vendor/katex.min.css` & `vendor/katex.min.js` có sẵn trong dự án.
2. **Engine giải mã công thức Word Equation (OMML) sang LaTeX (`js/wordtotex-omml.js`):**
   - Chuyển đổi đệ quy đầy đủ các thẻ OMML thường gặp trong đề Toán THCS: phân số (`m:f`), căn bậc 2/bậc n (`m:rad`), lũy thừa/chỉ số (`m:sSup`, `m:sSub`, `m:sSubSup`), dấu ngoặc/giá trị tuyệt đối/hệ phương trình (`m:d`, `m:eqArr`, `m:m`), ký hiệu góc `\widehat{...}`, cung tròn `\wideparen{...}`, đoạn thẳng/số gạch đầu `\overline{...}`, vectơ `\vec{...}` (`m:acc`, `m:bar`), hàm số/giới hạn/tổng (`m:func`, `m:nary`, `m:limLow`, `m:limUpp`), bảng ánh xạ ký hiệu Toán Unicode THCS (`±`, `≤`, `≥`, `≠`, `≈`, `∈`, `∉`, `⊂`, `∪`, `∩`, `∅`, `°`, `△`, `⊥`, `∥`, `∠`, `π`, `⇒`, `⇔`...).
3. **Engine giải mã công thức MathType (OLE/MTEF) sang LaTeX (`js/wordtotex-mathtype.js`):**
   - Viết bộ đọc nhị phân **OLE2 / CFBF** thuần JS (trích stream `Equation Native` từ `word/embeddings/oleObject*.bin`) và hỗ trợ đọc MTEF nhúng trong `AppsMFCC` của file WMF nếu có.
   - Viết bộ giải mã **MTEF v3/v5** thuần JS hỗ trợ các record lõi của Toán THCS: `LINE`, `CHAR` (kèm bảng ánh xạ font `Symbol`, `MT Extra`, `Euclid`, `Times` / MTCode), `TMPL` (phân số, căn, chỉ số, ngoặc/trị tuyệt đối/hệ phương trình, mũ góc/gạch đầu/cung/vectơ, ma trận/pile), `PILE`, `MATRIX`, `EMBELL`.
   - Cơ chế an toàn: nếu gặp công thức MathType lạ/lỗi giải mã, đánh dấu rõ `[MT_CHECK_#n]` kèm ảnh preview đi kèm từ `v:imagedata` để giáo viên đối chiếu & sửa trực tiếp 1 chạm.
4. **Engine phân tích đề thi Toán THCS & sinh mã LaTeX `ex_test` (`js/wordtotex-extest.js`):**
   - Đọc tuần tự đoạn văn, bảng biểu (`w:tbl`), danh sách đánh số, hình ảnh (`word/media/*`, bỏ qua ảnh preview của MathType), giữ đúng vị trí công thức inline `$...$` và display `\[...\]`.
   - Nhận diện cấu trúc đề Toán THCS (cả mẫu truyền thống & mẫu mới CV 7991):
     - Trắc nghiệm nhiều lựa chọn (`Câu 1.`, `A.`, `B.`, `C.`, `D.` kể cả dạng bảng 1×4, 2×2 hoặc phân tách bằng Tab) → `\begin{ex} ... \choice ... \end{ex}`; tự nhận diện đáp án đúng từ gạch chân (`w:u`), chữ đỏ (`w:color`), tô nền (`w:highlight`/`w:shd`) hoặc bảng đáp án cuối đề để gắn `\True`.
     - Trắc nghiệm Đúng/Sai (`a)`, `b)`, `c)`, `d)`) → `\choiceTF`.
     - Trả lời ngắn → `\shortans{...}`.
     - Tự luận (`Bài 1.`, `Câu ...` không có phương án) → `\begin{bt}...\end{bt}` hoặc `\begin{ex}...\end{ex}` có chia ý `a)`, `b)`, `c)` và tách `\loigiai{...}` khi đề có phần đáp án/hướng dẫn giải.
   - Sinh đầy đủ phần đầu tài liệu (preamble) chuẩn `ex_test` tiếng Việt với tùy chọn `[dethi]` / `[loigiai]` / `[solcolor]`, thông tin Trường/Kỳ thi/Lớp/Thời gian/Mã đề.
5. **Engine xem trước chuẩn `ex_test` & xuất PDF vector 100% trên trình duyệt (`js/wordtotex-preview.js`):**
   - Parse trực tiếp mã LaTeX `ex_test` trong trình soạn thảo, render ra trang A4 có tiêu đề đề thi 2 cột, đánh số câu tự động, chia cột phương án (`\choice`, `\choice[2]`, `\choice[4]`, `\choiceTF`, `\shortans`), ẩn/hiện lời giải và tô đỏ `\True`, render công thức bằng KaTeX, nhúng ảnh từ `.docx`.
   - Xuất PDF chất lượng vector qua `@media print` + `window.print()` (không mờ, chọn được văn bản, không cần server).
   - Hỗ trợ tải file `.tex`, tải gói `.zip` (`main.tex` + `images/`), sao chép mã LaTeX, và nút mở nhanh sang Overleaf (client-side form POST).
6. **Tích hợp vào hệ thống `giangbai`:**
   - Cập nhật `index.html`, `access-control.js`, `admin.html`, `api/helpers.php` để hiển thị ô công cụ mới **Word → LaTeX (`ex_test`) & PDF** và quản lý quyền hiển thị đồng bộ.
7. **Kiểm thử tự động:**
   - Thêm bộ smoke test Node.js `tests/wordtotex-smoke.js` kiểm tra OMML parser, MathType CFBF/MTEF parser, bộ tách đề `ex_test`, bộ render preview và kiểm tra tính nhất quán tích hợp trên 4 file hệ thống.

## Ngoài phạm vi

- Không cài đặt Python, Pandoc, LibreOffice hay TeX Live / MiKTeX lên hosting.
- Không xử lý file Word định dạng nhị phân cũ `.doc` (chỉ hỗ trợ `.docx`; giao diện sẽ thông báo hướng dẫn người dùng `Save As -> .docx` nếu chọn `.doc`).
- Không biên dịch trực tiếp các hình vẽ phức tạp bằng mã `TikZ` / `tkz-euclide` sang vector bằng engine TeX trên trình duyệt (hình ảnh trong `.docx` được giữ nguyên dạng ảnh PNG/JPG/SVG nhúng vào `\includegraphics` và hiển thị trực tiếp trên bản PDF).
- Không dùng AI bắt buộc để dịch công thức (chạy 100% cục bộ bằng parser xác định trên trình duyệt; không phụ thuộc API key).

## File dự kiến tác động

1. `wordtotex.html` (tạo mới — giao diện chính, luồng nạp `.docx`, editor LaTeX, khung xem trước A4 & xuất PDF/TEX/ZIP)
2. `js/wordtotex-omml.js` (tạo mới — bộ chuyển đổi Word Equation OMML XML → LaTeX)
3. `js/wordtotex-mathtype.js` (tạo mới — bộ đọc OLE2/CFBF & giải mã nhị phân MathType MTEF v3/v5 → LaTeX)
4. `js/wordtotex-extest.js` (tạo mới — bộ đọc `.docx` qua JSZip, tách câu hỏi/đáp án/hình ảnh & sinh mã LaTeX `ex_test`)
5. `js/wordtotex-preview.js` (tạo mới — bộ parse mã `ex_test` → HTML/KaTeX chuẩn A4 để live preview & in/xuất PDF vector)
6. `index.html` (cập nhật — thêm CSS `.tool-tile--wordtotex`, `TOOL_PAGE_LINKS.wordtotex`, và thẻ công cụ trong `#mainToolsGrid`)
7. `access-control.js` (cập nhật — đăng ký `wordtotex.html` trong `pageKeys` và `wordtotex` trong `pageUrls`)
8. `admin.html` (cập nhật — thêm `cfg_wordtotex`, `CLIENT_FEATURE_CHECKS`, `FEATURE_NAMES`, `hostingPages`, `teacherFeatureGroups`)
9. `api/helpers.php` (cập nhật — đăng ký `wordtotex` trong `page_catalog()`, `teacher_workspace_page_ids()`, `teacher_feature_keys_for_pages()`)
10. `tests/wordtotex-smoke.js` (tạo mới — kiểm thử đơn vị & smoke test tích hợp)

## Các bước thực hiện

### Bước 1: Xây dựng module chuyển đổi Word Equation (OMML) → LaTeX (`js/wordtotex-omml.js`)
- Xuất API dùng chung được cho cả trình duyệt (`window.WordToTexOMML`) và Node.js (`module.exports`) để phục vụ unit test.
- Cài đặt parser đệ quy xử lý các node OMML (`oMathPara`, `oMath`, `f`, `rad`, `sSup`, `sSub`, `sSubSup`, `sPre`, `d`, `eqArr`, `m`, `acc`, `bar`, `box`, `func`, `nary`, `limLow`, `limUpp`, `groupChr`, `r`/`t`).
- Xử lý đặc thù Toán THCS:
  - Phân biệt `m:d` có 1 phần tử ngoặc nhọn trái + `m:eqArr` bên trong → `\heva{...}` hoặc `\begin{cases}...\end{cases}` (theo tùy chọn `ex_test`).
  - Xử lý `m:acc` với ký tự mũ góc (`^`, `\u0302`, `\u2303`) → `\widehat{...}`, cung tròn (`\u23DC`, `\u2312`) → `\wideparen{...}`, gạch ngang (`\u0304`, `\u0305`) → `\overline{...}`, mũi tên (`\u2192`, `\u20D7`) → `\vec{...}`.
  - Chuẩn hóa bảng ánh xạ ký tự Unicode Toán học sang lệnh LaTeX chuẩn và dọn dẹp khoảng trắng/dấu ngoặc thừa.

### Bước 2: Xây dựng module giải mã MathType OLE/MTEF → LaTeX (`js/wordtotex-mathtype.js`)
- Xuất API dùng chung `window.WordToTexMathType` / `module.exports`.
- Cài đặt trình đọc **OLE2 Compound File Binary Format (CFBF)** từ `Uint8Array`: đọc header (sector size, FAT, directory entries), tìm stream `Equation Native` (hỗ trợ cả mini-stream < 4096 bytes và regular stream).
- Cài đặt bộ đọc header `EQNOLEFILEHDR` (28 bytes) + giải mã luồng **MTEF v3/v5**:
  - Hỗ trợ đầy đủ các loại record: `END (0)`, `LINE (1)`, `CHAR (2)`, `TMPL (3)`, `PILE (4)`, `MATRIX (5)`, `EMBELL (6)`, `RULER (7)`, `FONT_STYLE_DEF (8)`, `SIZE (9)`, `FULL/SUB/SUB2/SYM/SUBSYM (10–14)`, `COLOR/COLOR_DEF (15–16)`, `FONT_DEF (17)`, `EQN_PREFS (18)`, `ENCODING_DEF (19)`.
  - Xây dựng bảng ánh xạ `MTCode` / `Symbol` / `MT Extra` → LaTeX cho toàn bộ ký hiệu Toán THCS (`\pm`, `\times`, `\div`, `\le`, `\ge`, `\ne`, `\approx`, `\in`, `\notin`, `\subset`, `\cup`, `\cap`, `\varnothing`, `\infty`, `^\circ`, `\triangle`, `\perp`, `\parallel`, `\angle`, `\Rightarrow`, `\Leftrightarrow`, chữ Hy Lạp...).
  - Hỗ trợ các template toán học chính: phân số, căn bậc 2/n, chỉ số trên/dưới, ngoặc đơn/vuông/nhọn/trị tuyệt đối/hệ phương trình (`\heva{}`), gạch đầu/mũ góc/cung tròn/vectơ, tổng/tích phân, ma trận.
  - Bổ sung bộ trích MTEF từ bản ghi comment `AppsMFCC` trong ảnh `.wmf` (trường hợp file `.docx` lưu MathType qua WMF).
  - Trả về `{ ok, latex, warning }` để tầng trên tự động gắn cảnh báo & hiển thị ảnh gốc nếu gặp công thức dị biệt.

### Bước 3: Xây dựng module phân tích `.docx` & sinh mã LaTeX `ex_test` (`js/wordtotex-extest.js`)
- Dùng `JSZip` đọc `word/document.xml`, `word/_rels/document.xml.rels`, `word/numbering.xml` (nếu có), `word/embeddings/*`, `word/media/*`.
- Viết hàm duyệt node theo đúng thứ tự xuất hiện trong từng đoạn `<w:p>` và bảng `<w:tbl>`:
  - `<w:r>` text (bảo toàn thông tin định dạng: đậm, nghiêng, gạch chân, màu chữ, highlight để phát hiện đáp án đúng).
  - `<m:oMath>` / `<m:oMathPara>` → gọi `WordToTexOMML`.
  - `<w:object>` chứa `<o:OLEObject ProgID="Equation.DSMT4" | "Equation.3">` → tra `r:id` lấy file `.bin` trong `word/embeddings/` → gọi `WordToTexMathType`; đồng thời bỏ qua `<v:imagedata>` preview của chính OLE đó khỏi danh sách hình vẽ đề bài (chỉ giữ link preview làm ảnh đối chiếu khi cần rà soát).
  - `<w:drawing>` / `<w:pict>` (không phải MathType) → trích xuất ảnh vào mảng `images[]` và sinh `\includegraphics[width=0.45\textwidth]{images/<name>}`.
- Viết bộ phân loại & tái cấu trúc đề thi Toán THCS:
  - Nhận diện phần mở đầu (tiêu đề đề thi), các phần (`PHẦN I`, `PHẦN II`, `PHẦN III`, `PHẦN IV`, `I. TRẮC NGHIỆM`, `II. TỰ LUẬN`).
  - Tách từng câu (`Câu 1.`, `Câu 2:`, `Bài 1.`...), nhận diện bảng phương án 4 cột / 2×2 hoặc dòng chứa `A. ... B. ... C. ... D. ...`.
  - Nhận diện đáp án đúng (gạch chân / màu đỏ / highlight / bảng đáp án ở cuối file) để đặt `\True`.
  - Tách phần `Lời giải` / `Hướng dẫn giải` / `Đáp án` vào `\loigiai{...}`.
  - Sinh tài liệu LaTeX hoàn chỉnh chuẩn gói `ex_test` (`\documentclass[12pt,a4paper]{article}`, `\usepackage[utf8]{vietnam}` hoặc `inputenc`/`babel`, `\usepackage[dethi]{ex_test}` / `[loigiai]` / `[solcolor]`, `\begin{ex}...\end{ex}`, `\begin{bt}...\end{bt}`, `\choice`, `\choiceTF`, `\shortans`, `\heva`, `\hoac`).
  - Hỗ trợ tùy chọn định dạng (chế độ đề thi / lời giải, số cột phương án tự động hoặc cố định, tiêu đề trường/kỳ thi/mã đề).

### Bước 4: Xây dựng module xem trước `ex_test` & xuất PDF vector (`js/wordtotex-preview.js`)
- Viết bộ phân tích ngược từ mã LaTeX `ex_test` trong khung soạn thảo để hỗ trợ **Live Preview** (giáo viên sửa tay LaTeX → bản xem trước và PDF cập nhật tức thì):
  - Parse các môi trường `\begin{ex}...\end{ex}`, `\begin{bt}...\end{bt}`, `\begin{enumerate}...\end{enumerate}`, `\begin{tabular}...\end{tabular}`, `\begin{center}...\end{center}`.
  - Parse các lệnh `\choice`, `\choice[2]`, `\choice[4]`, `\choiceTF`, `\shortans{...}`, `\True`, `\loigiai{...}`, `\includegraphics[...]{...}`, định dạng `\textbf{}`, `\textit{}`, `\underline{}`, lệnh viết tắt phổ biến của `ex_test` như `\heva{...}`, `\hoac{...}`.
  - Render toàn bộ công thức Toán bằng `katex.renderToString` (kèm macro map cho `\heva`, `\hoac`, `\wideparen`, `\widehat`, `\True`...).
- Dựng khung trang A4 mô phỏng sát bố cục in của gói `ex_test` (tiêu đề 2 cột Trường/Kỳ thi, khung Mã đề, in đậm `Câu 1.`, `Bài 1.`, căn lưới phương án 1/2/4 cột, công tắc ẩn/hiện lời giải và đáp án đỏ, trang in `@media print` sạch không dính thanh công cụ).

### Bước 5: Xây dựng giao diện `wordtotex.html`
- Bố cục hiện đại, đồng bộ ngôn ngữ thiết kế của `giangbai` (Tailwind CSS + Font Awesome + `vendor/katex.min.css` + `access-control.js` + nút quay về `index.html`).
- Các khối chức năng:
  - Thanh tải file `.docx` (kéo-thả hoặc chọn tệp) + thống kê nhanh: số câu hỏi nhận diện được, số công thức OMML, số công thức MathType (thành công / cần rà soát), số hình ảnh trích xuất.
  - Thanh tùy chọn nhanh: Chế độ xuất (`Đề thi [dethi]` / `Có lời giải [loigiai]` / `Tô màu đáp án`), Số cột `\choice` (`Tự động` / `4 cột` / `2 cột` / `1 cột`), Thông tin tiêu đề đề thi (Trường, Kỳ thi, Môn/Lớp, Thời gian, Mã đề).
  - Khu vực làm việc 2 cột (có thể đổi tỷ lệ hoặc chuyển tab trên màn hình nhỏ):
    - Cột trái: Trình soạn thảo mã LaTeX `ex_test` + danh sách cảnh báo công thức MathType cần rà soát (kèm ảnh preview gốc để đối chiếu sửa nhanh).
    - Cột phải: Bản xem trước A4 theo thời gian thực.
  - Thanh thao tác xuất:
    - **Xuất PDF (In A4 Vector)** (`window.print()`).
    - **Tải `.tex`** (`de_thi_ex_test.tex`).
    - **Tải gói `.zip`** (`main.tex` + `images/`).
    - **Sao chép mã LaTeX**.
    - **Mở trên Overleaf** (tùy chọn biên dịch `pdflatex` online miễn phí nếu cần file PDF biên dịch từ TeX gốc).

### Bước 6: Tích hợp vào dự án `giangbai`
- `index.html`:
  - Thêm CSS `.tool-tile--wordtotex` và `.tool-tile--wordtotex .tool-tile-glow`.
  - Thêm `wordtotex: 'wordtotex.html'` vào `TOOL_PAGE_LINKS`.
  - Thêm thẻ công cụ `<a href="wordtotex.html" data-tool="wordtotex" class="tool-tile tool-tile--colored tool-tile--wordtotex">` trong `#mainToolsGrid` (eyebrow `Soạn đề`, cạnh `tronde.html`).
- `access-control.js`:
  - Thêm `'wordtotex.html': 'wordtotex'` vào `pageKeys` và `wordtotex: 'wordtotex.html'` vào `pageUrls`.
- `admin.html`:
  - Thêm checkbox `#cfg_wordtotex` trong lưới cấu hình tính năng.
  - Thêm `'wordtotex'` vào `CLIENT_FEATURE_CHECKS`, `FEATURE_NAMES`, `hostingPages`, và nhóm `Công cụ giảng dạy` của `teacherFeatureGroups`.
- `api/helpers.php`:
  - Thêm `'wordtotex'` vào `page_catalog()`, `teacher_workspace_page_ids()`, và `teacher_feature_keys_for_pages()`.

### Bước 7: Viết và chạy bộ kiểm thử tự động (`tests/wordtotex-smoke.js`)
- Tạo các fixture test tổng hợp trong bộ test (XML OMML mẫu chứa phân số, căn, lũy thừa, hệ phương trình, góc `\widehat`, cung `\wideparen`; buffer CFBF/MTEF mẫu chứa phân số & ký hiệu Toán; cấu trúc đề Word có câu TN 4 phương án, đáp án gạch chân/đỏ, câu Đúng/Sai, câu tự luận + lời giải).
- Kiểm tra đầu ra LaTeX đúng cú pháp `ex_test`, kiểm tra bộ preview render không lỗi, và kiểm tra 4 file tích hợp (`index.html`, `access-control.js`, `admin.html`, `api/helpers.php`) đều đăng ký nhất quán khóa `wordtotex`.

## Rủi ro

1. **Độ đa dạng của định dạng nhị phân MathType (MTEF):**
   - MathType có nhiều phiên bản (MTEF v3, v5) và nhiều kiểu font tùy biến (VNI, Euclid, MT Extra, Symbol) trong các đề thi cũ của giáo viên. Một số cấu trúc hiếm (ma trận phức tạp, ký hiệu đặc biệt ít gặp, bảng tùy biến trong MathType) có thể dịch chưa hoàn hảo 100%.
   - *Giảm thiểu:* Ưu tiên phủ 95%+ mẫu Toán THCS phổ biến (phân số, căn, mũ, hệ phương trình, trị tuyệt đối, góc, cung, tam giác, song song, vuông góc, tập hợp), đồng thời hiển thị ảnh preview gốc (`v:imagedata`) ngay cạnh mục cảnh báo để giáo viên sửa thủ công trực tiếp trong editor.
2. **Định dạng đề Word không đồng nhất giữa các giáo viên:**
   - Có đề dùng bảng ẩn cho 4 phương án, có đề dùng Tab, có đề dùng số thứ tự tự động Word (`w:numPr`), có đề đánh dấu đáp án bằng tô vàng hoặc bảng đáp án cuối trang.
   - *Giảm thiểu:* Hỗ trợ nhiều heuristic nhận diện (cả text lẫn `w:numPr`, bảng 1×4/2×2, gạch chân/màu đỏ/highlight/bảng đáp án cuối đề) và cho phép chỉnh sửa trực tiếp mã LaTeX ở cột trái với live preview tức thì.
3. **Khác biệt giữa xuất PDF qua trình duyệt (KaTeX + `@media print`) và biên dịch `pdflatex` + `ex_test.sty` gốc:**
   - Bản PDF xuất 100% trên trình duyệt dùng KaTeX + CSS A4 sẽ đạt thẩm mỹ rất gần `ex_test` và nét chữ vector chuẩn, nhưng không thể thay thế 100% các macro TeX tùy biến sâu nếu người dùng tự gõ thêm mã `TikZ` phức tạp.
   - *Giảm thiểu:* Cung cấp song song cả **Xuất PDF trực tiếp 100% trình duyệt** lẫn **Tải `.tex` / `.zip` & Mở trên Overleaf** để dùng `ex_test.sty` gốc bất cứ khi nào cần.
4. **File `.doc` cũ hoặc ảnh WMF/EMF trong Word:**
   - Trình duyệt không hiển thị trực tiếp ảnh `.wmf`/`.emf` trong thẻ `<img>` nếu hình vẽ hình học được chèn dưới dạng WMF thuần.
   - *Giảm thiểu:* Thông báo rõ các ảnh WMF/EMF chưa được trình duyệt hỗ trợ hiển thị trực tiếp (vẫn đóng gói đầy đủ vào `.zip` khi xuất LaTeX), đồng thời hiển thị mượt toàn bộ PNG/JPG/SVG/GIF/WebP.

## Cách kiểm thử

1. **Kiểm thử tự động (Node.js):**
   - Chạy `node tests/wordtotex-smoke.js` kiểm tra:
     - OMML → LaTeX (phân số lồng nhau, căn bậc 2/3, lũy thừa, hệ phương trình, `\widehat{ABC}`, `\wideparen{AB}`, ký hiệu Toán THCS).
     - MathType CFBF/MTEF → LaTeX (trích stream `Equation Native` từ buffer OLE2, giải mã phân số, căn, mũ, ký hiệu).
     - Bộ sinh `ex_test` (tách đúng `\begin{ex}` + `\choice` + `\True`, `\choiceTF`, `\shortans`, `\begin{bt}`, `\loigiai`).
     - Bộ preview HTML/KaTeX không lỗi cú pháp, giữ đúng cấu trúc đề.
     - Kiểm tra tĩnh 4 file tích hợp (`index.html`, `access-control.js`, `admin.html`, `api/helpers.php`) đều chứa đủ khóa `wordtotex`.
2. **Kiểm thử thực tế trên trình duyệt (Chrome/Edge):**
   - Mở `index.html`, xác nhận thẻ **Word → LaTeX (`ex_test`) & PDF** hiển thị và điều hướng đúng sang `wordtotex.html`.
   - Kiểm tra phân quyền bật/tắt trong `admin.html` (`cfg_wordtotex`).
   - Nạp ít nhất 2 đề thi Word Toán THCS thật: 1 đề dùng **Word Equation (OMML)** và 1 đề dùng **MathType**, có đủ Trắc nghiệm + Tự luận + Hình vẽ.
   - Xác minh mã LaTeX sinh ra đúng chuẩn `ex_test`, sửa thử trên editor thấy bản xem trước cập nhật live, bấm **Xuất PDF** → kiểm tra file PDF A4 đầu ra sắc nét, không vỡ dòng, công thức chuẩn, không dính giao diện nút bấm; bấm **Tải `.tex` / `.zip`** xác nhận giải nén hợp lệ.

## Tiêu chí nghiệm thu

- [ ] Trang `wordtotex.html` chạy **100% trên trình duyệt**, không yêu cầu Python hay cài đặt TeX trên hosting, tổng dung lượng mã mới dưới 500 KB.
- [ ] Tích hợp hoàn chỉnh vào `giangbai` (`index.html`, `access-control.js`, `admin.html`, `api/helpers.php`), mở được trực tiếp từ trang chủ dự án.
- [ ] Đọc được file `.docx` chứa cả **Word Equation (OMML)** và **MathType (OLE/MTEF)**, chuyển chính xác các công thức Toán THCS sang LaTeX; có cảnh báo rõ kèm ảnh đối chiếu nếu gặp công thức MathType lạ.
- [ ] Xuất mã LaTeX đúng chuẩn gói **`ex_test`** (`\begin{ex}`, `\choice`, `\choiceTF`, `\shortans`, `\True`, `\loigiai`, preamble tiếng Việt) và tải được `.tex` / `.zip` (kèm ảnh).
- [ ] Xem trước trực tiếp chuẩn A4 bằng KaTeX và xuất được **PDF vector** sắc nét ngay trên trình duyệt, tùy chọn ẩn/hiện lời giải và đáp án.
- [ ] `node tests/wordtotex-smoke.js` đạt PASS 100%, không làm hỏng các trang/test hiện hữu của `giangbai`.
