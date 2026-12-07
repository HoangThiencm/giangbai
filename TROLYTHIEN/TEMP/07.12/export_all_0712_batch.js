const fs = require('fs');
const path = require('path');
const { createKhbdDocx, createMergedKhbdDocx } = require('../../engine/export_khbd_engine');

const tempRoot = path.resolve(__dirname, '..');
const imgDir = path.resolve(__dirname, 'images');
const outRoot = path.resolve(__dirname, '../../1_SOAN_KHBD/Ket_qua/07.12');

function img(id, filename, width = 560, height = 290) {
  const p = path.join(imgDir, filename);
  if (!fs.existsSync(p)) {
    throw new Error(`Missing image: ${p}`);
  }
  const b64 = fs.readFileSync(p).toString('base64');
  return { id, dataUrl: `data:image/png;base64,${b64}`, width, height };
}

const tin6Lessons = [
  { md: '07.12_Tin6/01_KHBD_Tin6_Bai07_TimKiemThongTinTrenInternet_Tiet13-14.md', out: '01_KHBD_Tin6_Bai07_TimKiemThongTinTrenInternet_Tiet13-14.docx', topic: 'BÀI 7: TÌM KIẾM THÔNG TIN TRÊN INTERNET', ppct: 'Tiết 13, 14', duration: '02 tiết (90 phút)', illustrations: [img('hinh-tin6-tu-khoa', 'hinh_tin6_bai07_tu_khoa.png', 520, 165)] },
  { md: '07.12_Tin6/02_KHBD_Tin6_Bai08_ThuDienTu_Tiet15-16.md', out: '02_KHBD_Tin6_Bai08_ThuDienTu_Tiet15-16.docx', topic: 'BÀI 8: THƯ ĐIỆN TỬ', ppct: 'Tiết 15, 16', duration: '02 tiết (90 phút)', illustrations: [img('hinh-tin6-email', 'hinh_tin6_bai08_cau_truc_email.png', 480, 155)] },
  { md: '07.12_Tin6/03_KHBD_Tin6_OnTapCuoiHK1_Tiet17.md', out: '03_KHBD_Tin6_OnTapCuoiHK1_Tiet17.docx', topic: 'ÔN TẬP CUỐI HỌC KÌ I', ppct: 'Tiết 17', duration: '01 tiết (45 phút)', illustrations: [img('hinh-so-do-tu-duy', 'mm_tin6_ontap_hk1.png', 580, 290)] },
  { md: '07.12_Tin6/04_KHBD_Tin6_KiemTraCuoiHK1_Tiet18.md', out: '04_KHBD_Tin6_KiemTraCuoiHK1_Tiet18.docx', topic: 'KIỂM TRA ĐÁNH GIÁ CUỐI HỌC KÌ I', ppct: 'Tiết 18', duration: '01 tiết (45 phút)', illustrations: [] },
];

const toan6SoHoc = [
  { md: '07.12_Toan6/01_KHBD_Toan6_LuyenTapChung_Chuong3_Tiet37.md', out: '01_KHBD_Toan6_LuyenTapChung_Chuong3_Tiet37.docx', topic: 'LUYỆN TẬP CHUNG (TRANG 69)', ppct: 'Tiết 37', duration: '01 tiết (45 phút)', illustrations: [img('hinh-so-do-tu-duy', 'mm_toan6_ltc37.png', 580, 290)] },
  { md: '07.12_Toan6/02_KHBD_Toan6_Bai16_PhepNhanSoNguyen_Tiet38-40.md', out: '02_KHBD_Toan6_Bai16_PhepNhanSoNguyen_Tiet38-40.docx', topic: 'BÀI 16: PHÉP NHÂN SỐ NGUYÊN', ppct: 'Tiết 38, 39, 40', duration: '03 tiết (135 phút)', illustrations: [] },
  { md: '07.12_Toan6/03_KHBD_Toan6_Bai17_PhepChiaHet_UocVaBoiSoNguyen_Tiet41.md', out: '03_KHBD_Toan6_Bai17_PhepChiaHet_UocVaBoiSoNguyen_Tiet41.docx', topic: 'BÀI 17: PHÉP CHIA HẾT. ƯỚC VÀ BỘI CỦA MỘT SỐ NGUYÊN', ppct: 'Tiết 41', duration: '01 tiết (45 phút)', illustrations: [] },
  { md: '07.12_Toan6/04_KHBD_Toan6_LuyenTapChung_Chuong3_Tiet42.md', out: '04_KHBD_Toan6_LuyenTapChung_Chuong3_Tiet42.docx', topic: 'LUYỆN TẬP CHUNG (TRANG 75)', ppct: 'Tiết 42', duration: '01 tiết (45 phút)', illustrations: [img('hinh-so-do-tu-duy', 'mm_toan6_ltc42.png', 580, 290)] },
  { md: '07.12_Toan6/05_KHBD_Toan6_BaiTapCuoiChuong3_Tiet43.md', out: '05_KHBD_Toan6_BaiTapCuoiChuong3_Tiet43.docx', topic: 'BÀI TẬP CUỐI CHƯƠNG III', ppct: 'Tiết 43', duration: '01 tiết (45 phút)', illustrations: [img('hinh-so-do-tu-duy', 'mm_toan6_btcc3.png', 580, 290)] },
  { md: '07.12_Toan6/06_KHBD_Toan6_OnTapCuoiHK1_SoHoc_Tiet44-47.md', out: '06_KHBD_Toan6_OnTapCuoiHK1_SoHoc_Tiet44-47.docx', topic: 'ÔN TẬP CUỐI HỌC KÌ I (SỐ HỌC)', ppct: 'Tiết 44, 45, 46, 47', duration: '04 tiết (180 phút)', illustrations: [img('hinh-so-do-tu-duy', 'mm_toan6_ontap_sohoc.png', 580, 290)] },
  { md: '07.12_Toan6/07_KHBD_Toan6_KiemTraCuoiHK1_SoHoc_Tiet48.md', out: '07_KHBD_Toan6_KiemTraCuoiHK1_SoHoc_Tiet48.docx', topic: 'KIỂM TRA ĐÁNH GIÁ CUỐI HỌC KÌ I (SỐ HỌC)', ppct: 'Tiết 48', duration: '01 tiết (45 phút)', illustrations: [] },
  { md: '07.12_Toan6/08_KHBD_Toan6_HDTN_SuDungMayTinhCamTay_Tiet49-50.md', out: '08_KHBD_Toan6_HDTN_SuDungMayTinhCamTay_Tiet49-50.docx', topic: 'HOẠT ĐỘNG THỰC HÀNH VÀ TRẢI NGHIỆM: SỬ DỤNG MÁY TÍNH CẦM TAY', ppct: 'Tiết 49, 50', duration: '02 tiết (90 phút)', illustrations: [] },
];

const toan6HinhHoc = [
  { md: '07.12_Toan6/09_KHBD_Toan6_Bai21_HinhCoTrucDoiXung_Tiet13-14.md', out: '09_KHBD_Toan6_Bai21_HinhCoTrucDoiXung_Tiet13-14.docx', topic: 'BÀI 21: HÌNH CÓ TRỤC ĐỐI XỨNG', ppct: 'Tiết 13, 14', duration: '02 tiết (90 phút)', illustrations: [img('hinh-toan6-truc-doi-xung', 'hinh_toan6_bai21_truc_doi_xung.png', 560, 155)] },
  { md: '07.12_Toan6/10_KHBD_Toan6_Bai22_HinhCoTamDoiXung_Tiet15-16.md', out: '10_KHBD_Toan6_Bai22_HinhCoTamDoiXung_Tiet15-16.docx', topic: 'BÀI 22: HÌNH CÓ TÂM ĐỐI XỨNG', ppct: 'Tiết 15, 16', duration: '02 tiết (90 phút)', illustrations: [img('hinh-toan6-chong-chong', 'hinh_toan6_bai22_chong_chong.png', 540, 175), img('hinh-toan6-tam-doi-xung', 'hinh_toan6_bai22_tam_doi_xung.png', 540, 165)] },
  { md: '07.12_Toan6/11_KHBD_Toan6_LuyenTapChung_Chuong5_Tiet17.md', out: '11_KHBD_Toan6_LuyenTapChung_Chuong5_Tiet17.docx', topic: 'LUYỆN TẬP CHUNG (CHƯƠNG V)', ppct: 'Tiết 17', duration: '01 tiết (45 phút)', illustrations: [img('hinh-so-do-tu-duy', 'mm_toan6_chuong5.png', 580, 290), img('hinh-toan6-ngoi-sao', 'hinh_toan6_ltc5_ngoi_sao.png', 440, 195)] },
  { md: '07.12_Toan6/12_KHBD_Toan6_BaiTapCuoiChuong5_Tiet18.md', out: '12_KHBD_Toan6_BaiTapCuoiChuong5_Tiet18.docx', topic: 'BÀI TẬP CUỐI CHƯƠNG V', ppct: 'Tiết 18', duration: '01 tiết (45 phút)', illustrations: [img('hinh-so-do-tu-duy', 'mm_toan6_chuong5.png', 580, 290), img('hinh-toan6-mat-cuoi', 'hinh_toan6_btcc5_mat_cuoi.png', 280, 230)] },
  { md: '07.12_Toan6/13_KHBD_Toan6_OnTapCuoiHK1_HinhHoc_Tiet19.md', out: '13_KHBD_Toan6_OnTapCuoiHK1_HinhHoc_Tiet19.docx', topic: 'ÔN TẬP CUỐI HỌC KÌ I (HÌNH HỌC)', ppct: 'Tiết 19', duration: '01 tiết (45 phút)', illustrations: [img('hinh-so-do-tu-duy', 'mm_toan6_ontap_hinhhoc.png', 580, 290)] },
  { md: '07.12_Toan6/14_KHBD_Toan6_KiemTraCuoiHK1_HinhHoc_Tiet20.md', out: '14_KHBD_Toan6_KiemTraCuoiHK1_HinhHoc_Tiet20.docx', topic: 'KIỂM TRA ĐÁNH GIÁ CUỐI HỌC KÌ I (HÌNH HỌC)', ppct: 'Tiết 20', duration: '01 tiết (45 phút)', illustrations: [img('hinh-toan6-manh-vuon', 'hinh_toan6_kt_manh_vuon.png', 380, 230)] },
  { md: '07.12_Toan6/15_KHBD_Toan6_HDTN_TamThiepVaPhongHocCuaEm_STEM_Tiet21.md', out: '15_KHBD_Toan6_HDTN_TamThiepVaPhongHocCuaEm_STEM_Tiet21.docx', topic: 'HOẠT ĐỘNG THỰC HÀNH TRẢI NGHIỆM: TẤM THIỆP VÀ PHÒNG HỌC CỦA EM (STEM)', ppct: 'Tiết 21', duration: '01 tiết (45 phút)', illustrations: [img('hinh-toan6-tam-thiep', 'hinh_toan6_hdtn_tam_thiep.png', 380, 225)] },
  { md: '07.12_Toan6/16_KHBD_Toan6_HDTN_VeHinhDonGianVoiGeoGebra_Tiet22.md', out: '16_KHBD_Toan6_HDTN_VeHinhDonGianVoiGeoGebra_Tiet22.docx', topic: 'HOẠT ĐỘNG THỰC HÀNH TRẢI NGHIỆM: VẼ HÌNH ĐƠN GIẢN VỚI PHẦN MỀM GEOGEBRA', ppct: 'Tiết 22', duration: '01 tiết (45 phút)', illustrations: [img('hinh-toan6-geogebra', 'hinh_toan6_hdtn_geogebra.png', 550, 180)] },
];

const toan9DaiSo = [
  { md: '07.12_Toan9/01_KHBD_Toan9_Bai10_CanBacBaVaCanThucBacBa_Tiet33-34.md', out: '01_KHBD_Toan9_Bai10_CanBacBaVaCanThucBacBa_Tiet33-34.docx', topic: 'BÀI 10: CĂN BẬC BA VÀ CĂN THỨC BẬC BA', ppct: 'Tiết 33, 34', duration: '02 tiết (90 phút)', illustrations: [] },
  { md: '07.12_Toan9/02_KHBD_Toan9_LuyenTapChung_Chuong3_Tiet35.md', out: '02_KHBD_Toan9_LuyenTapChung_Chuong3_Tiet35.docx', topic: 'LUYỆN TẬP CHUNG (CHƯƠNG III)', ppct: 'Tiết 35', duration: '01 tiết (45 phút)', illustrations: [img('hinh-so-do-tu-duy', 'mm_toan9_chuong3.png', 580, 290)] },
  { md: '07.12_Toan9/03_KHBD_Toan9_BaiTapCuoiChuong3_Tiet36-37.md', out: '03_KHBD_Toan9_BaiTapCuoiChuong3_Tiet36-37.docx', topic: 'BÀI TẬP CUỐI CHƯƠNG III', ppct: 'Tiết 36, 37', duration: '02 tiết (90 phút)', illustrations: [img('hinh-so-do-tu-duy', 'mm_toan9_chuong3.png', 580, 290)] },
  { md: '07.12_Toan9/04_KHBD_Toan9_OnTapCuoiHK1_DaiSo_Tiet38-39.md', out: '04_KHBD_Toan9_OnTapCuoiHK1_DaiSo_Tiet38-39.docx', topic: 'ÔN TẬP CUỐI HỌC KÌ I (ĐẠI SỐ)', ppct: 'Tiết 38, 39', duration: '02 tiết (90 phút)', illustrations: [img('hinh-so-do-tu-duy', 'mm_toan9_ontap_daiso.png', 580, 290)] },
  { md: '07.12_Toan9/05_KHBD_Toan9_KiemTraCuoiHK1_DaiSo_Tiet40.md', out: '05_KHBD_Toan9_KiemTraCuoiHK1_DaiSo_Tiet40.docx', topic: 'KIỂM TRA ĐÁNH GIÁ CUỐI HỌC KÌ I (ĐẠI SỐ)', ppct: 'Tiết 40', duration: '01 tiết (45 phút)', illustrations: [] },
  { md: '07.12_Toan9/06_KHBD_Toan9_HDTN_PhaCheDungDich_Tiet41-42.md', out: '06_KHBD_Toan9_HDTN_PhaCheDungDich_Tiet41-42.docx', topic: 'HOẠT ĐỘNG THỰC HÀNH VÀ TRẢI NGHIỆM: PHA CHẾ DUNG DỊCH THEO NỒNG ĐỘ YÊU CẦU', ppct: 'Tiết 41, 42', duration: '02 tiết (90 phút)', illustrations: [] },
];

const toan9HinhHoc = [
  { md: '07.12_Toan9/07_KHBD_Toan9_Bai17_ViTriTuongDoiCuaHaiDuongTron_Tiet21-22.md', out: '07_KHBD_Toan9_Bai17_ViTriTuongDoiCuaHaiDuongTron_Tiet21-22.docx', topic: 'BÀI 17: VỊ TRÍ TƯƠNG ĐỐI CỦA HAI ĐƯỜNG TRÒN', ppct: 'Tiết 21, 22', duration: '02 tiết (90 phút)', illustrations: [img('hinh-toan9-hai-duong-tron', 'hinh_toan9_bai17_hai_duong_tron.png', 560, 175)] },
  { md: '07.12_Toan9/08_KHBD_Toan9_LuyenTapChung_Chuong5_Tiet23.md', out: '08_KHBD_Toan9_LuyenTapChung_Chuong5_Tiet23.docx', topic: 'LUYỆN TẬP CHUNG (CHƯƠNG V)', ppct: 'Tiết 23', duration: '01 tiết (45 phút)', illustrations: [img('hinh-so-do-tu-duy', 'mm_toan9_chuong5.png', 580, 290), img('hinh-toan9-tiep-tuyen', 'hinh_toan9_hai_tiep_tuyen.png', 360, 235)] },
  { md: '07.12_Toan9/09_KHBD_Toan9_BaiTapCuoiChuong5_Tiet24-25.md', out: '09_KHBD_Toan9_BaiTapCuoiChuong5_Tiet24-25.docx', topic: 'BÀI TẬP CUỐI CHƯƠNG V', ppct: 'Tiết 24, 25', duration: '02 tiết (90 phút)', illustrations: [img('hinh-so-do-tu-duy', 'mm_toan9_chuong5.png', 580, 290), img('hinh-toan9-tam-giac-vuong', 'hinh_toan9_btcc5_tam_giac_vuong.png', 300, 250)] },
  { md: '07.12_Toan9/10_KHBD_Toan9_OnTapCuoiHK1_HinhHoc_Tiet26-27.md', out: '10_KHBD_Toan9_OnTapCuoiHK1_HinhHoc_Tiet26-27.docx', topic: 'ÔN TẬP CUỐI HỌC KÌ I (HÌNH HỌC)', ppct: 'Tiết 26, 27', duration: '02 tiết (90 phút)', illustrations: [img('hinh-so-do-tu-duy', 'mm_toan9_ontap_hinhhoc.png', 580, 290), img('hinh-toan9-ontap-tonghop', 'hinh_toan9_ontap_hinhhoc_tonghop.png', 520, 210)] },
  { md: '07.12_Toan9/11_KHBD_Toan9_KiemTraCuoiHK1_HinhHoc_Tiet28.md', out: '11_KHBD_Toan9_KiemTraCuoiHK1_HinhHoc_Tiet28.docx', topic: 'KIỂM TRA ĐÁNH GIÁ CUỐI HỌC KÌ I (HÌNH HỌC)', ppct: 'Tiết 28', duration: '01 tiết (45 phút)', illustrations: [img('hinh-toan9-tiep-tuyen', 'hinh_toan9_hai_tiep_tuyen.png', 360, 235)] },
  { md: '07.12_Toan9/12_KHBD_Toan9_HDTN_TinhChieuCaoVaKhoangCach_STEM_Tiet29-30.md', out: '12_KHBD_Toan9_HDTN_TinhChieuCaoVaKhoangCach_STEM_Tiet29-30.docx', topic: 'HOẠT ĐỘNG THỰC HÀNH VÀ TRẢI NGHIỆM: TÍNH CHIỀU CAO VÀ XÁC ĐỊNH KHOẢNG CÁCH (STEM)', ppct: 'Tiết 29, 30', duration: '02 tiết (90 phút)', illustrations: [img('hinh-toan9-do-chieu-cao', 'hinh_toan9_hdtn_do_chieu_cao.png', 400, 250)] },
];

async function exportGroup(list, subFolder, subject, grade, branch, mergedName, docTitle) {
  const dir = path.join(outRoot, subFolder);
  fs.mkdirSync(dir, { recursive: true });
  const mergedItems = [];

  for (const item of list) {
    const mdFilePath = path.join(tempRoot, item.md);
    const outPath = path.join(dir, item.out);
    const lessonInfo = {
      topic: item.topic,
      ppct: item.ppct,
      lessonScope: item.ppct,
      duration: item.duration,
      subject,
      grade,
      branch
    };
    await createKhbdDocx({ mdFilePath, outputDocxPath: outPath, lessonInfo, illustrations: item.illustrations || [] });
    mergedItems.push({ mdFilePath, lessonInfo, branch, grade, subject, illustrations: item.illustrations || [] });
  }

  const mergedPath = path.join(dir, mergedName);
  const res = await createMergedKhbdDocx({ lessons: mergedItems, outputDocxPath: mergedPath, docTitle });
  fs.copyFileSync(mergedPath, path.join(outRoot, mergedName));
  console.log(`✓ ${mergedName} (${list.length} bài, ${(res.size / 1024).toFixed(1)} KB)`);
}

(async () => {
  fs.mkdirSync(outRoot, { recursive: true });
  await exportGroup(tin6Lessons, 'TIN6', 'Tin học', '6', '', 'KHBD_Tin6_Ghep_Tuan13-18.docx', 'KẾ HOẠCH BÀI DẠY TIN HỌC 6 (TUẦN 13 - 18)');
  await exportGroup(toan6SoHoc, 'TOAN6', 'Toán', '6', 'SoHoc', 'KHBD_Toan6_Ghep_SoHoc_Tuan13-18.docx', 'KẾ HOẠCH BÀI DẠY TOÁN 6 - SỐ HỌC (TUẦN 13 - 18)');
  await exportGroup(toan6HinhHoc, 'TOAN6', 'Toán', '6', 'HinhHoc', 'KHBD_Toan6_Ghep_HinhHoc_Tuan13-18.docx', 'KẾ HOẠCH BÀI DẠY TOÁN 6 - HÌNH HỌC (TUẦN 13 - 18)');
  await exportGroup(toan9DaiSo, 'TOAN9', 'Toán', '9', 'DaiSo', 'KHBD_Toan9_Ghep_DaiSo_Tuan13-18.docx', 'KẾ HOẠCH BÀI DẠY TOÁN 9 - ĐẠI SỐ (TUẦN 13 - 18)');
  await exportGroup(toan9HinhHoc, 'TOAN9', 'Toán', '9', 'HinhHoc', 'KHBD_Toan9_Ghep_HinhHoc_Tuan13-18.docx', 'KẾ HOẠCH BÀI DẠY TOÁN 9 - HÌNH HỌC (TUẦN 13 - 18)');
  console.log('=== HOÀN TẤT XUẤT BẢN ĐẦY ĐỦ HÌNH VẼ & MINDMAP CHO 32 BÀI & 5 TỆP GHÉP ===');
})();
