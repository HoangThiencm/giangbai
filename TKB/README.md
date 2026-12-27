# Ứng dụng Xếp Thời Khóa Biểu Nhà Trường Pro (`giangbai/TKB`)

Ứng dụng Desktop độc lập (Python + PySide6), thiết kế mới hoàn toàn cho trường phổ thông Việt Nam (Tiểu học, THCS, THPT).

## Cách chạy nhanh
- Bấm đúp `run_app.bat` hoặc chạy lệnh:
  ```powershell
  python TKB/main.py
  ```

## Tính năng cốt lõi
1. **Hỗ trợ trường có Phân hiệu hoặc không có Phân hiệu:**
   - Bật/tắt chế độ nhiều phân hiệu (`Điểm chính`, `Phân hiệu 1`, `Phân hiệu 2`...).
   - Ràng buộc di chuyển GV giữa phân hiệu: cấm dạy 2 phân hiệu trong cùng 1 buổi, hoặc cho phép với `K` tiết trống đệm, cấm/phạt đổi phân hiệu trong ngày, gom ngày dạy phân hiệu phụ.
2. **Hỗ trợ Học 2 ca, Học 2 buổi/ngày hoặc Hỗn hợp:**
   - 2 ca: dùng chung phòng học giữa ca Sáng và ca Chiều, kiểm tra chống trùng phòng cùng ca.
   - 2 buổi/ngày: kiểm soát tiết tối đa/ngày, chống buổi chiều mồ côi 1 tiết, ưu tiên môn nặng buổi sáng / nghệ thuật-HĐTN buổi chiều.
3. **Khung tiết & Lưới ràng buộc tùy biến bất kỳ:**
   - Chọn nhanh preset (`Sáng 1–4, Chiều 7–10`; `Sáng 1–5, Chiều 6–10`; `Sáng 1–5, Chiều 1–5`...) hoặc đặt chỉ số tiết bất kỳ và click khóa/mở từng ô `(Thứ, Tiết)`.
   - Tiết cố định (Chào cờ, Sinh hoạt lớp tự động chiếm lịch GVCN), lịch họp Tổ CM, lịch bận cứng / tránh mềm cho từng GV.
4. **Nạp Phân công chuyên môn từ Excel (`.xlsx`/`.csv`) và Word (`.docx`):**
   - Tự nhận diện 3 mẫu bảng thực tế: Ma trận Tổ CM (Phụ lục 2), Danh sách chi tiết, Ma trận Lớp × Môn (VNEDU/SMAS).
   - Có Wizard xem trước, cảnh báo lỗi, tải file mẫu `.xlsx` / `.docx`, nạp gộp nhiều file Tổ cùng lúc.
5. **Động cơ Xếp TKB đẹp & Chỉnh tay trực quan:**
   - Bộ giải Bitmask + MRV + Kempe Ejection Chain + LNS + Simulated Annealing Beautifier chấm điểm chất lượng 0–100.
   - 5 góc nhìn lịch, chỉnh tay gợi ý màu **Xanh / Vàng / Đỏ**, Ghim khóa tiết (`🔒`), Hoàn tác/Làm lại (`Ctrl+Z` / `Ctrl+Y`).
6. **Xuất ấn phẩm đẹp:**
   - Excel `.xlsx` 4 sheet định dạng in ấn sẵn + Word `.docx` chuẩn thể thức NĐ 30 (Tổng trường, Phiếu từng lớp, Phiếu từng GV).
