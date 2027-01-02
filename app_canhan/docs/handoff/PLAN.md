# PLAN

## Hiện trạng
- Ứng dụng cá nhân **Trợ lý Hoàng Thiên** (`app_canhan/`) hiện có 7 Tab ngang hoạt động ổn định (`1. Tạo KHBD`, `2. Báo cáo KTNB`, `3. Biên bản họp tổ`, `4. Tạo Báo cáo`, `5. Đề thi LaTeX & PPT`, `6. Chuyển ghi âm`, `7. Tạo PPT`).
- Đối chiếu nhu cầu sử dụng hằng ngày của giáo viên/Tổ trưởng chuyên môn và toàn bộ kho hợp đồng trong `TROLYTHIEN/`, hiện còn thiếu **2 nhóm tính năng cá nhân giá trị cao**:
  1. **Hoàn thiện trình soạn thảo & dàn trang A4 (Tab 5) đủ thông số như Word:**
     - Thanh Ribbon hiện rớt nhóm `Tài liệu` xuống hàng 2 khi mở song song khung `.tex`.
     - Thiếu: chọn **Font chữ**, **bảng màu chữ tự do**, **màu nền chữ / tô màu nền ô bảng**, `x²` / `x₂`, đổi `Aa` (HOA/thường), **Hoàn tác / Làm lại (`↶` / `↷`)**, bật/tắt **thụt đầu dòng `1.27cm`**, danh sách (`•` / `1.`), chèn nhanh **`+ Công thức`** KaTeX, chọn nhanh **Lề giấy** (NĐ 30 / Đề thi / Hẹp), **Zoom trang A4**, **Tìm & Thay thế (`Ctrl+F`)** và **Lịch sử mở file gần đây**.
  2. **Tiện ích cục bộ thiết thực ngay tại Tab 5:**
     - **Xuất ngược sang Word (`.docx`)** ngay từ Tab 5 (bên cạnh `Xuất PDF` và `Xuất PPTX`) để gửi bản Word cho nhà trường/đồng nghiệp sau khi biên soạn/chuẩn hóa xong.

## Phạm vi
Chia làm **2 đợt triển khai gọn gàng** (không thương mại, không phình giao diện):
- **Đợt 1 — Nâng cấp trọn bộ trình soạn thảo A4 & Ribbon 2 Tab (Tab 5):**
  1. Tách thanh Ribbon `#fmtToolbar` thành **2 Tab gọn 1 hàng như Word (`Trang chủ` | `Chèn & Bố cục`)** + ghim cố định góc phải `↶`, `↷`, `Zoom (75%–125%)`, `Phân trang A4`, **`Đồng bộ → .tex`**.
  2. Đủ thông số & công cụ trên `Trang chủ`: **Font chữ** (`Times New Roman`, `Arial`, `Calibri`, `Cambria`, `Tahoma`, `Segoe UI`), **Cỡ chữ `1–100pt`**, `B/I/U/x²/x₂/Aa`, **Màu chữ tự do** + `Đỏ→Đen`, **Màu nền chữ & ô bảng** + `Xóa nền`, Căn đoạn + Giãn dòng + Cách trước + **Thụt dòng `1.27cm`** + Danh sách (`•`, `1.`), Lưới căn ô bảng `3×3`.
  3. Đủ công cụ trên `Chèn & Bố cục`: `+ Bảng`, `+ Ảnh`, **`+ Công thức`**, `+ Textbox`, `+ Đường kẻ`, `+ Ngắt trang`, **Lề giấy** (NĐ 30 / Đề thi / Hẹp — đồng bộ ngược `geometry` vào `.tex`), `Số trang`, `Dàn trang thông minh`, `Dán Word`, **Tìm & Thay thế (`Ctrl+F`)**.
- **Đợt 2 — Tiện ích cục bộ cho Tab 5:**
  4. **Xuất ngược `.tex` → `.docx`** (`core/tex_to_docx.py`): chuyển văn bản/đề thi `.tex` hiện tại sang tệp Word `.docx` sạch (Times New Roman 13pt, bảng chuẩn, công thức OMML qua `de_cuong_docx_helper`).

## Ngoài phạm vi
- Không thêm tính năng Trộn mã đề (kiểm tra online không cần) và không nhét Duyệt đề theo thư mục vào Tab 5.
- Không thêm các tính năng thương mại (bản quyền, thanh toán, cloud sync, đa tài khoản).
- Không mở rộng quá 7 Tab ngang ở thanh Ribbon chính (giữ đúng 7 Tab hiện có).
- Không sửa mã nguồn `giangbai` web hay đẩy `app_canhan/` lên Git.

## File dự kiến tác động
- `app_canhan/ui/preview_bridge.html`: Dựng Ribbon 2 Tab luôn gọn 1 hàng, bổ sung Font chữ, Màu chữ tự do, Màu nền chữ/ô bảng, `x²`/`x₂`/`Aa`, `Undo/Redo`, Thụt dòng `1.27cm`, Danh sách, `+ Công thức`, Lề giấy, Zoom A4, Tìm & Thay thế (`Ctrl+F`).
- `app_canhan/ui/tab_dethi_latex.py`: Nối đồng bộ Lề giấy (`geometry`) từ Preview vào `.tex` và thêm nút **Xuất Word**.
- `app_canhan/core/tex_to_docx.py` (mới): Bộ xuất ngược `.tex` → `.docx` (hỗ trợ cả văn bản NĐ 30 và đề thi `ex_test` có OMML).

## Các bước thực hiện
1. **Nâng cấp `preview_bridge.html` (Đợt 1):** Ribbon 2 Tab (`Trang chủ` | `Chèn & Bố cục`), đủ công cụ Font/Màu chữ/Màu nền/`x²`/`x₂`/`Aa`/Thụt dòng/Danh sách/`+ Công thức`/Lề giấy/Zoom/`Undo-Redo`/`Ctrl+F`, và tính `maxPageH` động theo lề giấy thực.
2. **Tạo `core/tex_to_docx.py` & nối `tab_dethi_latex.py`:** Đồng bộ lề giấy `geometry` từ Preview sang `.tex` và thêm nút **Xuất Word** ngay trên thanh công cụ Tab 5.
3. **Kiểm thử tự động end-to-end:** Kiểm tra Ribbon 1 hàng không rớt dòng, kiểm tra đổi Font/Màu/Nền/Lề giấy, kiểm tra Xuất `.docx` mở hợp lệ bằng `python-docx`.

## Rủi ro
- **Rủi ro 1 (Ô chọn màu `<input type="color">` làm mất selection):**
  - *Giảm thiểu:* Lưu `savedSheetRange` và khôi phục trước khi áp dụng `foreColor`/`hiliteColor`; với bảng thì áp dụng thẳng lên ô/cột đang chọn.
- **Rủi ro 2 (Chuyển ngược `.tex` → `.docx` gặp lệnh LaTeX đặc thù):**
  - *Giảm thiểu:* Tái sử dụng `latex_to_omml` có sẵn trong `TROLYTHIEN/engine/de_cuong_docx_helper.py` cho công thức toán, fallback văn bản sạch cho ký hiệu lạ.

## Cách kiểm thử
1. `py_compile` toàn bộ file Python mới/sửa.
2. Test PySide6 `QWebEngineView` ở bề rộng 850px: xác nhận Ribbon 2 Tab gọn 1 hàng, không rớt dòng; xác nhận đổi Font, Màu chữ, Màu nền ô, Lề giấy, `+ Công thức` hoạt động đúng.
3. Test `tex_to_docx.py` trên cả file NĐ 30 và file đề thi `ex_test`, mở kiểm tra bằng `python-docx` xác nhận đủ đoạn văn & bảng biểu.

## Tiêu chí nghiệm thu
- Thanh Ribbon Tab 5 gọn gàng 1 hàng (2 tab `Trang chủ` | `Chèn & Bố cục`), có đủ Font chữ, Màu chữ, Màu nền chữ/ô bảng, `x²`/`x₂`/`Aa`, Thụt dòng `1.27cm`, `+ Công thức`, Lề giấy, Zoom, `Undo/Redo`, `Ctrl+F`.
- Nút **Xuất Word (`.docx`)** ngay trên Tab 5 xuất file Word sạch, mở đúng trên Microsoft Word.
