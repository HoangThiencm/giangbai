# Bàn Giao Ngữ Cảnh Dự Án — App «Trợ Lý Hoàng Thiên» (`app_canhan`, v2.5)

> **Hướng dẫn sử dụng trên máy / tài khoản Antigravity mới:**
> Mở một cuộc trò chuyện mới, trỏ vào tệp `app_canhan/CONTEXT_HANDOFF.md` này và nhắn:
> *«Đọc file `app_canhan/CONTEXT_HANDOFF.md` để nắm toàn bộ ngữ cảnh và tiếp tục phát triển ứng dụng Trợ lý Hoàng Thiên».*

---

## 1. Thông Tin Tổng Quan & Mục Tiêu
- **Ứng dụng:** **Trợ lý Hoàng Thiên** (Windows Desktop App viết bằng Python 3.14 + PySide6 + Antigravity CLI `agy.exe`), phiên bản hiện tại **`v2.5`**.
- **Người dùng chính:** Thầy **Hoàng Tấn Thiên** — Tổ trưởng chuyên môn Tổ Toán – Tin học, **Trường THCS Trần Phú** (đơn vị chủ quản: **UBND xã Xuân Đông**, mô hình chính quyền 2 cấp — tuyệt đối **không** dùng «Phòng GD&ĐT» hay cấp huyện cũ).
- **Kho mã nguồn:** `https://github.com/HoangThiencm/giangbai` (thư mục ứng dụng: `app_canhan/`, hệ thống hợp đồng sư phạm dùng chung: `TROLYTHIEN/`).
- **Tên file thực thi cố định:** `TroLyHoangThien.exe` (không gắn `_v1`/`_v2` vào tên file để giữ nguyên Shortcut Desktop khi cập nhật Online).
- **Dữ liệu cá nhân cục bộ (KHÔNG đưa lên Git):** Lưu riêng tại `%USERPROFILE%\.troly_hoangthien\` (`settings.json`, `school_profile.json`, `lich_bao_giang.json`, `web_account.json`, `web_profile/`, `file_backups/`).

---

## 2. Kiến Trúc Hiện Tại (7 Tab + Kho Tiện Ích + Chat AI Chung)

### A. 7 Tab chính trên thanh Ribbon ngang (`ui/main_window.py`)
1. **Tab 1 — `1. Tạo KHBD`** (`ui/tab_simple_module.py`, `core/prompt_factory.py`):
   - Soạn KHBD chuẩn Công văn 5512 & Phụ lục 4 Trường THCS Trần Phú (Times New Roman 13pt, lề `1.5/1.5/2.0/1.5 cm`, Header/Footer kẻ xanh `#5B9BD5`, **không** chèn dòng `Ngày soạn/Ngày dạy/Tuần/Tiết` ở đầu bài dạy).
   - Tiêu đề 2 cột bảng Tiến trình dạy học bắt buộc là: **`HOẠT ĐỘNG CỦA GV - HS`** | **`NỘI DUNG DẠY HỌC`** (tuyệt đối không ghi `DỰ KIẾN SẢN PHẨM`).
   - Bộ sách thống nhất **Kết nối tri thức với cuộc sống** (từ năm học 2026–2027); môn Toán có chọn **Phân môn** (`Đại số / Hình học / Số học / Thống kê & Xác suất / HĐTN`).
   - Tích hợp **Phụ lục 3 / PPCT** (Bước 2), **đính kèm tài liệu mở rộng** (đề thi, đề cương, ma trận...), checkbox **«Ghép thành 1 file hoàn chỉnh + Biểu mẫu ký duyệt cuối file»** (`TỔ CHUYÊN MÔN | GIÁO VIÊN | BAN GIÁM HIỆU`), checkbox **«Có học sinh hòa nhập»** (lồng ghép ở Mục tiêu & Tiến trình dạy học).
   - Nút tách riêng: **`⚙ Thêm thông tin`** và **`Tạo KHBD`**.
2. **Tab 2 — `2. Báo cáo KTNB`**: Soạn Báo cáo/Biên bản Kiểm tra nội bộ chuẩn NĐ 30/2020 (xuất đồng bộ `.docx` + `.tex`, số liệu cần rà soát in chữ đỏ).
3. **Tab 3 — `3. Biên bản họp tổ`**:
   - Chuẩn 3 phần bắt buộc & Kế hoạch gối đầu.
   - **Vòng lặp JSON gối đầu kỳ họp (mới ở v2.5):** Bước 2 chọn file `ket_qua_bien_ban_hop_to_*.json` kỳ trước để đánh giá 1-1 ở Phần I, đồng thời xuất file JSON mới cho kỳ sau.
   - *(9 file JSON lịch sử từ Lần 1 Tháng 8/2026 đến Lần 9 Ngày 25/12/2026 đã tạo sẵn cục bộ trong `TROLYTHIEN/8_TAO_BAO_CAO/Dau_vao/17.12-HOP TO CHUYEN MON LAN 2/BIEN BAN/JSON_GOI_DAU/`.)*
4. **Tab 4 — `4. Tạo Báo cáo`**:
   - Xuất đồng bộ `.docx` + `.tex` chuẩn NĐ 30/2020.
   - Hỗ trợ Bước 2 chọn **File Word mẫu (`.docx`)** để điền trực tiếp giữ nguyên khung.
   - Hỗ trợ **3 chế độ đánh số trang**: từ trang 2 đánh số 2 (`from2_num2`), từ trang 2 đánh số 1 (`from2_num1`), từ trang 1 đánh số 1 (`from1_num1`), chọn vị trí trên/dưới/không đánh.
5. **Tab 5 — `5. Đề thi LaTeX & PPT`** (`ui/tab_dethi_latex.py`, `ui/preview_bridge.html`):
   - **Mặc định ẩn khung mã nguồn `.tex`** (từ v2.0+) để khung Xem trước A4 chiếm 100% chiều rộng (bấm «Hiện .tex» khi cần).
   - Chỉnh sửa trực tiếp 2 chiều trên A4, đồng bộ lề `\usepackage[...]{geometry}` 1:1 giữa Preview DOM và PDF, tách mềm hàng bảng dài, `applySmartFit()` dàn trang chuẩn.
   - Menu **«Tạo bằng AI ▾»** gồm 6 mục (kể cả Duyệt Đề cương / Ma trận & Đặc tả / Bộ Đề thi).
6. **Tab 6 — `6. Chuyển ghi âm`** (`ui/tab_ghiam.py`): Bóc tách ghi âm sang `.docx` + `.txt`.
7. **Tab 7 — `7. Duyệt KHBD`** *(đã gỡ Tab Tạo PPT cũ vì tách thành app riêng, chuyển Duyệt KHBD lên Tab 7 ở v2.5)*:
   - Bước 1: Thư mục/File KHBD cần duyệt; Bước 2: Thư mục PPCT & Phụ lục 1–4; Bước 3: File JSON kết quả duyệt tháng trước (`ket_qua_duyet_khbd_*.json`).
   - Hỗ trợ chọn **Từ tuần → Đến tuần**, **Lịch thi / Nghỉ lễ ngoại lệ**, chế độ **Đợt khởi đầu** (bỏ qua thiếu tiết đầu đợt do gối đầu tháng trước).
   - **Cơ chế đo đạc Lớp 1 bằng Python (`core/khbd_auditor.py`):** Quét 100% tệp `.pdf`/`.docx`, tính SHA-256, phân loại nhóm môn (`PHU_DAO_BOI_DUONG`, `TIN_HOC`, `HDTN`, `CHINH_KHOA`), đếm mã & định dạng Bold+Italic của NLS, xuất `ket_qua_quet_cung.json`.

### B. Menu «🧰 Tiện ích GV & Tổ CM» trên Header (`ui/tools_dialogs.py`, `core/vnedu_tt22.py`)
1. **🌐 Phân công CM & Lịch báo giảng (Đồng bộ Web 2 chiều):** Nhúng trực tiếp `https://hoangthiencm.id.vn/phancongtochuyenmon.html` bằng `QWebEngineView` (dùng chung 1 `QWebEngineProfile` bền vững, nút **«🔑 Lưu tài khoản Web»** tự điền & tự đăng nhập, tắt riêng CSS `backdrop-filter: blur` giữ GPU 60fps mượt không nháy, hỗ trợ tải file `.xlsx`/`.ics`, đã gỡ nút Thời khóa biểu chưa ổn định).
2. **📅 Lịch báo giảng & Gửi Email (Chế độ Offline):** Ghép TKB + PPCT + ngày nghỉ tự dồn tiết, xuất `.docx`/`.csv`/`.ics`, gửi qua Gmail SMTP SSL 465 (`core/lich_bao_giang.py`).
3. **📊 Thống kê Điểm & Nhận xét học bạ (vnEdu/SMAS — TT 22):** Chạy cục bộ 0 quota AI, đọc `.xlsx` thuần bằng `zipfile + ElementTree` (không cần `openpyxl`).
4. **🔍 Soi lỗi nhanh tệp Word (`.docx`) cục bộ (0 quota AI).**
5. **✅ Duyệt Đề cương • Ma trận & Đặc tả • Bộ Đề thi (GK/CK).**
6. **📝 Lập Phiếu dự giờ & Đánh giá tiết dạy (12 tiêu chí CV 5512).**
7. **📋 Xây dựng Phụ lục 1, 2, 3 đầu năm học (tích hợp NLS / AI theo % hoặc số tiết).**

### C. Khu vực Phiên làm việc & Khung Chat AI chung ở đáy (`ui/common_widgets.py`)
- Thanh tiến trình nổi phía trên (`top_banner`) + popup Nhật ký chi tiết full chiều rộng (đệm theo dòng `delta_buf` trong `core/agy_runner.py`).
- **Ô nhập Chat đa dòng (v2.4.1):** `Enter` để gửi, **`Shift+Enter` (hoặc `Ctrl+Enter`) để xuống dòng** (tự giãn chiều cao 1–4 dòng), hỗ trợ `Ctrl+V` dán ảnh chụp màn hình/file, kéo-thả file, nút đính kèm File/Thư mục.
- Tự dùng `--resume <session_id>` tiết kiệm quota, có sao lưu tự động + nút **`↩ Hoàn tác file`** trước khi Chat AI ghi đè tệp.

### D. Giao diện & Cài đặt (`⚙ Cài đặt`)
- **5 Giao diện chuyển đổi tức thì (`ui/themes.py`):** Navy Studio (mặc định), Aurora Glass, Ngọc Bích Sư phạm, Giấy Kem Cổ điển, Midnight Dark — đã đồng bộ mũi tên `▾` cho mọi `QComboBox`, nền sáng rõ cho `QMenu`/`QToolTip`, checkbox tùy chỉnh.
- **Tài khoản ACLI (`agy.exe`):** Tự đọc email bằng `agy login --status`, xem hạn mức 5 giờ & tuần bằng `agy usage`, đổi tài khoản bằng `agy logout` + `agy login` *(lưu ý: `agy.exe` dùng chung phiên đăng nhập với Antigravity Windows trên cùng tài khoản Windows)*.
- **Hồ sơ Tổ chuyên môn JSON (`core/school_profile.py`):** Nạp/Xuất danh sách GV kèm cột `gioi_tinh` (`Nam`/`Nữ`) dùng chung toàn app.
- **Cập nhật Online (`core/updater.py`):** Kiểm tra ngầm sau khi mở App 2.5 giây từ `https://api.github.com/repos/HoangThiencm/giangbai/releases/latest` (tương thích cả Hosting `app_version.json`), kiểm tra `SHA-256`, cài đè bằng PowerShell ẩn + hộp thoại WinForms 3 bước (`Copy-Item -Force` cho `.exe` + `robocopy /E /XO /MT:8`) rồi tự mở lại App.

---

## 3. Quy Chuẩn Sư Phạm Đã Chốt (Bắt Buộc Giữ Vững)
1. **Khung Năng lực số (NLS) vs Trí tuệ nhân tạo (AI):**
   - **NLS là BẮT BUỘC 100%** (in đậm nghiêng khi có trong Phụ lục 3; nếu có nội dung nhưng quên định dạng lần đầu → DUYỆT KHÁ + nhắc sửa; thiếu hoàn toàn khi PL3 có phân bổ → TRẢ HỒ SƠ).
   - **AI hiện dạy riêng, KHÔNG bắt buộc vào KHBD:** Khi **duyệt** tuyệt đối không bắt lỗi/trừ điểm vì thiếu AI; khi **soạn** nếu Phụ lục 3 có khung AI thì cứ soạn bình thường.
   - **Phụ đạo / Bồi dưỡng:** Miễn nhãn NLS. **Tin học chính khóa:** Đối chiếu theo PL3 Tin học, không đòi nhãn chữ máy móc như môn Toán.
2. **Duyệt KHBD 3 nấc thực chất (Tốt / Khá + nhắc sửa / Trả hồ sơ):**
   - **Chống bắt oan công thức MathType trong PDF:** Tuyệt đối **không** kết luận lỗi font hay trả hồ sơ chỉ vì `pymupdf` trích xuất ra `U+FFFD`/PUA (do PDF MathType thiếu `ToUnicode` CMap trong khi hiển thị vẫn sạch 100%); chỉ kết luận lỗi font khi đã kiểm chứng ảnh trang PDF (`page.get_pixmap()`).
   - **Nhận xét dán lên vnEdu/SMAS:** Tách riêng theo **từng tệp / từng phân môn**, mỗi tệp 2–4 câu ngắn gọn đúng trọng tâm (không sáo rỗng, không liệt kê dàn trải); khi trả hồ sơ phải nêu rõ tên tệp/bài bị trả; xưng hô **Thầy/Cô** theo cột `gioi_tinh` trong JSON (không rõ thì ghi `Thầy/Cô`).

---

## 4. Quy Trình Đóng Gói & Phát Hành Bản Mới (1 Chạm)
- **Quy tắc đặt số phiên bản:** Vá lỗi / chỉnh nhỏ tăng số thứ 3 (VD `2.5.1`), thêm tính năng mới tăng số thứ 2 (VD `2.6`).
- **Cách phát hành:** Nhấp đúp `app_canhan/tao_ban_phat_hanh.bat` hoặc chạy PowerShell:
  ```powershell
  cd C:\Users\HoangThien\Documents\GitHub\giangbai\app_canhan
  .\tao_ban_phat_hanh.ps1 -Version "2.5.1" -Changelog "- Mô tả thay đổi" -PublishGitHub
  ```
- Script tự động: cập nhật `APP_VERSION` → build `TroLyHoangThien.exe` (không tắt App đang chạy ở thư mục khác như ổ `D:`) → nén `.zip` & tính `SHA-256` → đẩy lên GitHub Releases bằng `gh` CLI → **tự dọn bản Release cũ (`-KeepReleases 2`, chỉ dọn các tag `v*` của Trợ lý Hoàng Thiên, không đụng các app khác như `baigiang-v3.0`)**.

---

## 5. Các Bài Học Kỹ Thuật Đã Xử Lý (Không Lặp Lại)
- **Crash `QThread: Destroyed while thread is still running`:** Luôn dùng `_detach_thread()` trong `closeEvent` / `done()` của mọi cửa sổ & dialog có `QThread`.
- **Global Chat nuốt câu trả lời AI:** Luôn kiểm tra nhánh `self._active_tag == "global_chat"` trước nhánh `companion_tex` trong `_on_acli_finished`.
- **Auto-Update Windows:** Không dùng `.bat` (dễ dính QuickEdit `Select` treo màn hình đen & lỗi `\r\r\n`); dùng PowerShell ẩn (`CREATE_NO_WINDOW`) + ghi `utf-8-sig` (BOM) để hiển thị chuẩn tiếng Việt + `Stop-Process -Name 'QtWebEngineProcess'` trước khi `Copy-Item -Force` file `.exe`.
- **WebEngine nháy / lag:** Không tắt `--disable-gpu-compositing` (gây lag CPU); bật GPU mặc định, đặt nền đục `#f8fafc` cho Dialog và tiêm CSS tắt riêng `backdrop-filter: none !important`.
- **Git trên máy Windows:** `git.exe` nằm tại `C:\Users\HoangThien\AppData\Local\GitHubDesktop\app-3.7.0\resources\app\git\cmd\git.exe`; `gh.exe` nằm tại `C:\Program Files\GitHub CLI\gh.exe`.
