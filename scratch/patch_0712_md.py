import os

def patch(path, old, new):
    txt = open(path, encoding='utf-8').read()
    if old not in txt:
        print(f'[WARN] Target not found in {os.path.basename(path)}: {old[:60]}')
        return
    txt = txt.replace(old, new)
    open(path, 'w', encoding='utf-8').write(txt)
    print(f'[OK] Patched {os.path.basename(path)}')

# 1. Xoá dấu tương đương (\Leftrightarrow) ở 3 file Toán 9 (Cấm ở THCS)
patch('TROLYTHIEN/TEMP/07.12_Toan9/01_KHBD_Toan9_Bai10_CanBacBaVaCanThucBacBa_Tiet33-34.md',
      r'- $x = \sqrt[3]{a} \Leftrightarrow x^3 = a$.',
      r'- $x = \sqrt[3]{a}$ nghĩa là $x^3 = a$.')

patch('TROLYTHIEN/TEMP/07.12_Toan9/08_KHBD_Toan9_LuyenTapChung_Chuong5_Tiet23.md',
      "- Đường thẳng tiếp xúc $(O; R) \\Leftrightarrow d = R$.<br>- Hai đường tròn tiếp xúc $\\Leftrightarrow OO' = R \\pm R'$.",
      "- Đường thẳng tiếp xúc $(O; R)$ khi $d = R$.<br>- Hai đường tròn tiếp xúc khi $OO' = R + R'$ hoặc $OO' = R - R' > 0$.")

patch('TROLYTHIEN/TEMP/07.12_Toan9/09_KHBD_Toan9_BaiTapCuoiChuong5_Tiet24-25.md',
      r'Tam giác $ABC$ vuông tại $A \Leftrightarrow OA = OB = OC = \frac{BC}{2} \Leftrightarrow A$ nằm trên đường tròn $(O)$ đường kính $BC$.',
      r'Nếu tam giác $ABC$ vuông tại $A$ thì $OA = OB = OC = \frac{BC}{2}$, suy ra $A$ nằm trên đường tròn $(O)$ đường kính $BC$; và ngược lại.')

patch('TROLYTHIEN/TEMP/07.12_Toan9/09_KHBD_Toan9_BaiTapCuoiChuong5_Tiet24-25.md',
      r'- **Bài 5.36:** $A$ thuộc $(O)$ đường kính $BC \Leftrightarrow \triangle ABC$ vuông tại $A$.',
      r'- **Bài 5.36:** $A$ thuộc $(O)$ đường kính $BC$ khi và chỉ khi $\triangle ABC$ vuông tại $A$.')

# 2. Xoá 3 câu nháp tự kiểm tra bị sót
patch('TROLYTHIEN/TEMP/07.12_Toan6/04_KHBD_Toan6_LuyenTapChung_Chuong3_Tiet42.md',
      r'a) $17\cdot 140 - 29\cdot 17 = 17\cdot(140 - 29) = 17\cdot 111$? (kiểm tra: $29 - (-111) = 140$, đúng; $17\cdot 140 - 29\cdot 17 = 17\cdot 111 = 1887$);',
      r'a) $17\cdot[29 - (-111)] + 29\cdot(-17) = 17\cdot 140 - 17\cdot 29 = 17\cdot(140 - 29) = 17\cdot 111 = 1887$;')

patch('TROLYTHIEN/TEMP/07.12_Toan6/08_KHBD_Toan6_HDTN_SuDungMayTinhCamTay_Tiet49-50.md',
      r'+ **Bài 4:** $14\,791 = 109 \cdot 135.69...$ (kiểm tra `FACT`: $14\,791 = 109 \cdot 135$? Dùng `FACT`: $14\,791 = 109 \cdot 135$ không đúng, $14\,791 = 14\,791$ là **số nguyên tố**).',
      r'+ **Bài 4:** Bấm `14791 = SHIFT FACT` màn hình giữ nguyên $14\,791$, suy ra $14\,791$ là **số nguyên tố**.')

patch('TROLYTHIEN/TEMP/07.12_Toan9/09_KHBD_Toan9_BaiTapCuoiChuong5_Tiet24-25.md',
      r'+ **5.33:** A ($\text{sđ }\wideparen{DC} = 180^\circ - 100^\circ = 80^\circ$; $\text{sđ }\wideparen{AD} = 360^\circ - (40^\circ + 100^\circ) = 220^\circ$? Kiểm tra: $BD$ là đường kính nên $\widehat{AOD} = 180^\circ - 40^\circ = 140^\circ$, $\text{sđ }\wideparen{AD}$ lớn là $220^\circ$ hoặc nhỏ $140^\circ$; đáp án **D** $\text{sđ }\wideparen{DC} = 80^\circ$ và $\text{sđ }\wideparen{AD} = 140^\circ$).',
      r'+ **5.33:** D ($\text{sđ }\wideparen{DC} = 180^\circ - 100^\circ = 80^\circ$ và $\text{sđ }\wideparen{AD} = 180^\circ - 40^\circ = 140^\circ$).')

# 3. Nhúng thẻ ảnh vào 2 đề kiểm tra Hình học 6 & 9
patch('TROLYTHIEN/TEMP/07.12_Toan6/14_KHBD_Toan6_KiemTraCuoiHK1_HinhHoc_Tiet20.md',
      r'**Bài 3 (2,0 điểm).** Một mảnh vườn hình chữ nhật có chiều dài $20\text{ m}$ và chiều rộng $12\text{ m}$.',
      "**Bài 3 (2,0 điểm).** Một mảnh vườn hình chữ nhật có chiều dài $20\\text{ m}$ và chiều rộng $12\\text{ m}$ (minh hoạ như hình bên dưới).\n\n![Minh hoạ mảnh vườn có lối đi](khbd-ill:hinh-toan6-manh-vuon)")

patch('TROLYTHIEN/TEMP/07.12_Toan9/11_KHBD_Toan9_KiemTraCuoiHK1_HinhHoc_Tiet28.md',
      r'**Bài 3 (3,5 điểm).** Cho đường tròn $(O; R)$ và điểm $M$ nằm ngoài đường tròn sao cho $OM = 2R$. Từ $M$ kẻ hai tiếp tuyến $MA, MB$ đến đường tròn $(O)$ ($A, B$ là các tiếp điểm).',
      "**Bài 3 (3,5 điểm).** Cho đường tròn $(O; R)$ và điểm $M$ nằm ngoài đường tròn sao cho $OM = 2R$. Từ $M$ kẻ hai tiếp tuyến $MA, MB$ đến đường tròn $(O)$ ($A, B$ là các tiếp điểm, minh hoạ hình vẽ bên dưới).\n\n![Hình vẽ minh hoạ Bài 3](khbd-ill:hinh-toan9-tiep-tuyen)")
