# ⚡ TẠO BÀI GIẢNG BẰNG AI — THÔNG TIN ỨNG DỤNG

- **Tên ứng dụng:** Tạo bài giảng bằng AI
- **Tác giả:** Hoàng Tấn Thiên (Trường THCS Trần Phú)
- **Điện thoại / Zalo hỗ trợ & kích hoạt:** `0984410912`
- **Ủng hộ tác giả (Mời ly cà phê):** Ngân hàng **Vietinbank** — Số tài khoản: `0984410912` — Chủ tài khoản: **Hoàng Tấn Thiên**
- **Hệ thống học liệu & bản quyền:** [hoangthiencm.id.vn](https://hoangthiencm.id.vn)
- **Công nghệ nền:** Python + PySide6 (Qt6) + Antigravity CLI (`agy.exe`)

---

## 1. TÍNH NĂNG CHÍNH CỦA ỨNG DỤNG

1. **Tự động kiểm tra & cài đặt Antigravity CLI (`agy.exe`):**
   - Khi khởi chạy, ứng dụng tự kiểm tra xem máy đã cài `agy.exe` chưa.
   - Nếu chưa có, tự động tải và cài đặt bằng script chính thức (`irm https://antigravity.google/cli/install.ps1 | iex`) kèm nhật ký tiến trình trực tiếp.
   - Tự động kiểm tra trạng thái đăng nhập Google thông qua `agy models` và nạp danh sách toàn bộ các model AI khả dụng; nếu chưa đăng nhập sẽ mở cửa sổ để người dùng đăng nhập.

2. **Quản lý bản quyền đồng bộ với hệ thống Giảng bài:**
   - Sinh mã máy cố định theo phần cứng (`TLHT-XXXX-XXXX-XXXX`).
   - Kết nối xác thực trực tuyến tới `https://hoangthiencm.id.vn/api/license.php` và lưu chữ ký HMAC tại `%LOCALAPPDATA%\TroLyHoangThien\license.dat`.
   - **Khóa cứng khi chưa kích hoạt:** Toàn bộ khu vực làm việc bị khóa và làm mờ (`opacity = 0.28`), hiển thị thông báo *"Ứng dụng chưa đăng ký. Liên hệ tác giả để kích hoạt."* cho tới khi được phê duyệt.

3. **Tạo PowerPoint (`.pptx`) theo đúng Hợp đồng Sư phạm 30pt:**
   - **Cỡ chữ chuẩn 30 pt** (chỉ hạ tối thiểu 26–28 pt ở bước hình học dài để chống tràn).
   - **100% Equation gốc (OMML):** Không để trần mã LaTeX, không dán ảnh công thức.
   - **Quy tắc chống đè/tràn khung (`visible_len`):** Câu trắc nghiệm chứa hệ phương trình (`\begin{cases}`) hoặc phương án ngắn bắt buộc xếp lưới **2×2** rộng rãi; lời giải tự luận tự động cân trọng số chiều cao từng bước.
   - **Hiệu ứng từng bước phù hợp:**
     + *Trắc nghiệm:* **Click 1** highlight xanh chốt phương án đúng (`✓`); **Click 2** hiện khung **💡 Giải nhanh / Lý giải vì sao chọn**.
     + *Tự luận:* Tách **2–4 bước** độc lập xuất hiện tuần tự theo cú nhấp chuột, kèm thang điểm chi tiết trong *Speaker Notes*.
   - **Hình vẽ Hình học 300 DPI:** Tự động dựng hình bằng tọa độ giải tích (matplotlib) đi kèm cho cả câu Trắc nghiệm và Tự luận.
   - **Kiểm định trực quan (Visual QA):** Kiểm tra XML (0 lỗi LaTeX) và xuất ảnh slide đại diện qua PowerPoint để xác nhận không đè/tràn khung.

4. **Tùy chọn nguồn đầu vào, nơi xuất, Module AI & Giao diện PPTX:**
   - **Nguồn đầu vào:** Chọn trực tiếp **nhiều file** (`.pdf`, `.docx`, `.doc`, `.txt`, `.md`, ảnh `.png/.jpg/.jpeg/.webp`), chọn **thư mục nguồn**, hoặc **Dán trực tiếp kết quả từ ChatGPT**.
   - **Nơi xuất:** Chọn thư mục xuất `.pptx` tùy ý và mở nhanh bằng 1 nút bấm.
   - **Module AI & Mức độ suy luận:** Chọn dòng model từ `agy models` kết hợp mức độ `--effort` (`low`, `medium`, `high`, `xhigh`, `max`).
   - **6 Giao diện / Background PPTX:** Xanh Navy (mặc định), Xanh Ngọc, Tím Chàm, Cam Đất, Dark Mode, hoặc chọn ảnh nền tùy chỉnh (`.png`/`.jpg`).

5. **Khung Chat tương tác điều chỉnh bài giảng trực tiếp:**
   - Sau khi AI tạo xong `.pptx`, người dùng có thể nhắn trực tiếp vào khung Chat (giữ nguyên phiên `--conversation <id>`) để yêu cầu AI chỉnh sửa cụ thể trên bài giảng vừa tạo.

6. **Tích hợp quy trình phối hợp ChatGPT:**
   - Nút **📋 Prompt ChatGPT** cung cấp sẵn Master Prompt chuẩn để người dùng đưa sang ChatGPT soạn trước.
   - Nút **📋 Dán từ ChatGPT** cho phép dán kết quả trả về từ ChatGPT, tự động lưu thành tệp `.md` và nạp thẳng vào danh sách nguồn để dựng PPTX chuẩn 30pt.

---

## 2. CẤU TRÚC MÃ NGUỒN (`app_ppt_trolythien/`)

```text
app_ppt_trolythien/
├── main.py                        # Điểm khởi chạy, AppUserModelID (icon taskbar), QSS giao diện
├── run_app.bat                    # Chạy nhanh ứng dụng bằng Python
├── build_exe.bat                  # Kịch bản đóng gói PyInstaller (--onefile --windowed)
├── requirements.txt               # Danh sách thư viện Python cần thiết
├── thongtin.md                    # Tài liệu giới thiệu & hướng dẫn sử dụng
├── assets/
│   └── app_icon.ico               # Icon ứng dụng & thanh taskbar
├── core/
│   ├── __init__.py
│   ├── agy_cli.py                 # Kiểm tra, tự động cài đặt agy.exe, kiểm tra đăng nhập & model
│   ├── license.py                 # Mã máy TLHT & xác thực bản quyền online hoangthiencm.id.vn
│   ├── prompt_contract.py         # Hợp đồng kỹ thuật PPTX 30pt, Theme màu & Prompt ChatGPT
│   └── worker.py                  # QThread chạy agy -p stream-json & chat tiếp nối --conversation
└── ui/
    ├── __init__.py
    ├── main_window.py             # Cửa sổ chính 2 cột (Cấu hình tạo PPTX | Chat & Kết quả)
    ├── setup_dialog.py            # Hộp thoại kiểm tra / tự động tải cài agy CLI & đăng nhập
    ├── license_dialog.py          # Hộp thoại kích hoạt bản quyền trực tuyến
    ├── about_coffee_dialog.py     # Hộp thoại About (Hoàng Tấn Thiên) & Mời ly cà phê (Vietinbank)
    └── chatgpt_prompt_dialog.py   # Hộp thoại lấy Prompt ChatGPT & dán kết quả ngược vào app
```

---

## 3. HƯỚNG DẪN CÀI ĐẶT & CHẠY TỪ MÃ NGUỒN

1. Yêu cầu **Python 3.10+** (khuyên dùng Python 3.11+ trên Windows).
2. Mở Terminal / PowerShell tại thư mục `app_ppt_trolythien/` và cài thư viện:
   ```powershell
   pip install -r requirements.txt
   ```
3. Khởi chạy ứng dụng:
   ```powershell
   python main.py
   ```
   *(Hoặc nhấp đúp tệp `run_app.bat`).*
4. Đóng gói lại thành file `.exe` (nếu cần):
   ```powershell
   build_exe.bat
   ```
