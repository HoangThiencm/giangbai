const fs = require('fs');
const path = require('path');
const { createKhbdDocx } = require('../../engine/export_khbd_engine.js');

const outDir = path.resolve(__dirname, '../../1_SOAN_KHBD/Ket_qua/19.12');
fs.mkdirSync(outDir, { recursive: true });

const mdFilePath = path.resolve(__dirname, 'khbd_san_pham_1.md');
const mindmapPath = path.resolve(__dirname, 'mindmap_san_pham_1.png');
const outputDocxPath = path.join(outDir, 'HDTN6_KiemTraCuoiKiI_SanPham1_PhongChongThienTai.docx');

const mdText = fs.readFileSync(mdFilePath, 'utf8');
console.log('Markdown length (chars):', mdText.length);

const mindmapBase64 = fs.readFileSync(mindmapPath).toString('base64');

const lessonInfo = {
  topic: 'KIỂM TRA CUỐI KÌ I – TRÌNH BÀY SẢN PHẨM 1: CHỦ ĐỘNG PHÒNG, CHỐNG THIÊN TAI',
  duration: '01 tiết (45 phút)',
  subject: 'Hoạt động trải nghiệm, hướng nghiệp',
  grade: '6',
  subjectLine: 'Môn: HĐTN, HN 6',
  school: 'Trường THCS Trần Phú',
  teacher: 'Hoàng Tấn Thiên',
  academicYear: 'Năm học: 2026-2027'
};

const illustrations = [
  {
    id: 'hinh-so-do-tu-duy',
    title: 'Sơ đồ tư duy Sản phẩm 1: Chủ động phòng, chống thiên tai',
    dataUrl: 'data:image/png;base64,' + mindmapBase64
  }
];

createKhbdDocx({
  mdFilePath,
  outputDocxPath,
  lessonInfo,
  illustrations
}).then(res => {
  console.log('Export result:', JSON.stringify(res));
}).catch(err => {
  console.error('Export error:', err);
  process.exit(1);
});
