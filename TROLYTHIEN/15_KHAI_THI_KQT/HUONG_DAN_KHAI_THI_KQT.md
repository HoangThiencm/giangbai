# HƯỚNG DẪN SỬ DỤNG — KHAI THỊ KIM QUANG THỪA (NHÁNH 15)

## Thư mục làm việc
- **Đầu vào (`TROLYTHIEN/15_KHAI_THI_KQT/Dau_vao/`):**
  + `THANH_QUY_KIM_QUANG_THUA.md`: Toàn văn 16 điều Thanh Quy Đạo Tràng Kim Quang Thừa.
  + `Thai_At_Cuu_Kho_Cuu_Nan_Phat.jpg`: Tôn ảnh Tôn Sư Thái Ất Cứu Khổ Cứu Nạn Phật (`--deity thai_at`).
  + `Hu_Khong_Bao_Hoa_Quang_Phat.jpg`: Tôn ảnh Sư phụ Hư Không Bảo Hoa Quang Phật (`--deity hu_khong`).
  + `A_Di_Da_Phat.jpg`: Tôn ảnh Đức Từ Phụ A Di Đà Phật (`--deity a_di_da`).
  + `Nen_Giay_Hoa_Van.png`: Nền giấy ngà viền hoa văn bên trái.
- **Kết quả (`TROLYTHIEN/15_KHAI_THI_KQT/Ket_qua/[DD.MM]/`):** Ảnh PNG độ phân giải `1600 x 1200`.

## Cách gọi Engine
### 1. Xuất 1 ảnh nhanh qua CLI
```powershell
python -m TROLYTHIEN.engine.khai_thi_kqt_engine `
  --deity thai_at `
  --filename "01_Vo_Nga_Vo_Tru.png" `
  --para "Làm Phật sự mà còn so đo tính toán, còn giữ ý niệm kể công trong lòng, thì phước lành vừa tạo lại hóa thành gánh nặng cho bản ngã." `
  --para "Người tu Kim Quang Thừa phụng sự với tinh thần lăn xả vô cầu, lấy việc lợi tha làm niềm vui tu học; việc viên mãn rồi thì tâm liền xả ly, chẳng chấp công, chẳng thủ đắc." `
  --closing-prefix "An trụ nơi " `
  --closing-bold "Vô Ngã và Vô Trụ..."
```

### 2. Xuất hàng loạt nhiều ảnh qua JSON
Tạo file JSON dạng mảng (lưu tại `TROLYTHIEN/TEMP/[DD.MM]/batch.json`):
```json
[
  {
    "deity": "thai_at",
    "filename": "01_Vo_Nga_Vo_Tru.png",
    "paragraphs": [
      "Đoạn 1...",
      "Đoạn 2..."
    ],
    "closing_prefix": "An trụ nơi ",
    "closing_bold": "Vô Ngã và Vô Trụ..."
  },
  {
    "deity": "hu_khong",
    "filename": "02_Phan_Quan_Tu_Ky.png",
    "paragraphs": [
      "Đoạn 1...",
      "Đoạn 2..."
    ],
    "closing_prefix": "Đó là cốt tủy của ",
    "closing_bold": "phản quan tự kỷ..."
  }
]
```
Chạy lệnh:
```powershell
python -m TROLYTHIEN.engine.khai_thi_kqt_engine --json "TROLYTHIEN/TEMP/24.12/batch.json"
```
