# IMPLEMENT

## Tóm tắt triển khai
Đã hoàn tất triển khai đầy đủ theo [docs/handoff/PLAN.md](PLAN.md) cho công cụ **Word → LaTeX (`ex_test`) & PDF** chạy 100% trên trình duyệt, tích hợp trực tiếp vào dự án `giangbai` (tổng dung lượng mã mới: **~147.8 KB** tĩnh, không cần Python, không cần cài TeX Live lên hosting 3GB).

## Danh sách file đã tạo mới
1. `js/wordtotex-omml.js` — Bộ chuyển đổi Word Equation (OMML `m:oMath` / `m:oMathPara`) sang LaTeX chuẩn Toán THCS (`\frac`, `\sqrt`, lũy thừa/chỉ số, `\heva`/`\hoac`, `\widehat`, `\wideparen`, `\overline`, `\vec`, bảng ký hiệu Toán Unicode THCS).
2. `js/wordtotex-mathtype.js` — Bộ đọc container nhị phân OLE2/CFBF (`Equation Native` từ `word/embeddings/oleObject*.bin`, hỗ trợ cả regular stream & mini-stream và trích MTEF từ WMF `AppsMFCC`) + bộ giải mã MathType MTEF v3/v5 thuần JavaScript sang LaTeX.
3. `js/wordtotex-extest.js` — Bộ giải nén `.docx` qua JSZip, duyệt tuần tự đoạn văn/bảng/hình ảnh/công thức, tự động nhận diện đề Toán THCS (Trắc nghiệm 4 phương án A/B/C/D kể cả bảng 1×4 & 2×2, Đúng/Sai `\choiceTF`, Trả lời ngắn `\shortans`, Tự luận `\begin{bt}` + `enumerate`, đáp án đúng qua gạch chân/chữ đỏ/highlight/bảng đáp án cuối đề → `\True`, tách `\loigiai`) và sinh mã LaTeX chuẩn gói `ex_test`.
4. `js/wordtotex-preview.js` — Bộ phân tích ngược trực tiếp mã LaTeX `ex_test` sang trang A4 chuẩn in (sử dụng `vendor/katex.min.js` có sẵn) hỗ trợ Live Preview, ẩn/hiện lời giải, tô đỏ `\True`, hiển thị hình ảnh nhúng và xuất **PDF vector** qua `@media print` / `window.print()`.
5. `wordtotex.html` — Trang ứng dụng chính: kéo thả `.docx`, nút **Nạp đề mẫu Toán 9**, thống kê câu hỏi/Equation/MathType/hình ảnh, khung cảnh báo MathType kèm ảnh đối chiếu, editor LaTeX 2 cột song song bản xem trước A4, xuất PDF Vector, tải `.tex`, tải gói `.zip` (`main.tex` + `images/`), sao chép mã và nút mở nhanh trên Overleaf.
6. `tests/wordtotex-smoke.js` — Bộ smoke test kiểm tra OMML, MathType OLE2/MTEF v5, pipeline `.docx` → `ex_test`, bộ render preview và 4 file tích hợp.

## Danh sách file hệ thống đã cập nhật
7. `index.html` — Thêm style `.tool-tile--wordtotex`, khai báo `TOOL_PAGE_LINKS.wordtotex`, và thẻ công cụ **Word → LaTeX & PDF** trong `#mainToolsGrid`.
8. `access-control.js` — Đăng ký `'wordtotex.html': 'wordtotex'` trong `pageKeys` và `wordtotex: 'wordtotex.html'` trong `pageUrls`.
9. `admin.html` — Thêm checkbox `#cfg_wordtotex`, khai báo trong `CLIENT_FEATURE_CHECKS`, `FEATURE_NAMES`, `hostingPages`, và `teacherFeatureGroups`.
10. `api/helpers.php` — Đăng ký `'wordtotex'` trong `page_catalog()`, `teacher_workspace_page_ids()`, và `teacher_feature_keys_for_pages()`.

## Kiểm thử đã thực hiện
- Kiểm tra tĩnh toàn bộ 6 file mới & 4 file tích hợp qua Python script: **PASS 100%** (tổng dung lượng 5 file runtime `wordtotex.html` + `js/wordtotex-*.js` = **147.8 KB**).
- Lưu ý môi trường: máy hiện tại chưa cài `node` trong `PATH` nên chưa chạy trực tiếp `node tests/wordtotex-smoke.js`; khi có Node.js hoặc chạy `/verify` trên trình duyệt có thể chạy lệnh `node tests/wordtotex-smoke.js` và mở trực tiếp `wordtotex.html` để thử với file đề `.docx` thật.
